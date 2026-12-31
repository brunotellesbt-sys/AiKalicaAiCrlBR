"""Comparar as ROMs de #399 com a camada de mordida. Usar cópias descartáveis."""
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
import sys
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/hoenn"))
from evolucoes_385 import TRADES, HELD

MOD = ROOT / "mods/hoenn/gen1-4-mordida"
P = run_path(str(MOD.parent / "gen1-4-pesca/provar.py"))
VAR = 0x404E
SAVE = 0x030052CC
PARTY = 0x020365CC
RODS = (709, 710, 711)
LABS = {"oak": (38, 3), "birch": (1, 4)}


def set_var(c, value):
    c.write16(c.read32(SAVE) + 0x2234, value)


def cast(t, label):
    """Mesma semente imediatamente antes de SELECT em ambas as builds."""
    c, g = t.c, t.g
    for i, word in enumerate((0x12345678 + 3 * 198715421, 0xA49F8935, 0x1367ABAB, 0xBEF50135)):
        c.write32(0x03006C78 + 4 * i, word)
    g.press(4, wait=10)
    for f in range(1200):
        a = P["task"](c)
        state = c.read16(a + 8) if a else -1
        if state == 7:
            c.frames(10, 0)
            t.shot(label)
            g.press(1, 1, 0)
            assert c.read16(a + 8) == 11
            for frame in range(600):
                if c.read32(0x030067D8) == P["BATTLE"]:
                    return dict(frame=f, var=g.var(VAR), **P["battle"](t, False))
                task = P["task"](c)
                stage = c.read16(task + 8) if task else -1
                c.frames(1, int(stage in (12, 17) and frame > 35 and frame % 12 == 0))
            raise AssertionError("Não iniciou a batalha")
        if state in (13, 16, 17):
            c.frames(55, 0)
            t.shot(label)
            for _ in range(15):
                if g.unlocked() and not P["task"](c):
                    c.frames(20, 0)
                    return dict(frame=f, var=g.var(VAR))
                g.press(1, wait=15)
            raise AssertionError("Não voltou ao campo")
        c.frames(1, 0)
    raise AssertionError("Pescaria sem resposta")


def fish(t, rods, new):
    mixed = len(set(rods)) > 1
    set_var(t.c, 3)  # simula Hisui em um save anterior
    label = "mista" if mixed else str(rods[0])
    trace = []
    for i, rod in enumerate(rods, 1):
        if mixed and i > 1:
            if P["inventory"](t.g, rod) == (0, 0):
                assert t.svc.native(0x0816869C, rod, 1)
            t.c.write16(t.c.read32(SAVE) + 0x496, rod)
        r = cast(t, f"{label}-{i}")
        assert ("especie" in r) == (new and i == 3), (label, i, r)
        assert r["var"] == ((0xF1, 0xF2, 0)[i - 1] if new else 3), r
        if mixed and i == 2:
            r["save"] = t.svc.save_and_continue(t.dest / "duas.sav")
            assert t.g.var(VAR) == 0xF2 and t.state() == P["START"]
        trace.append(r)
    return trace


def rate(t):
    # O chamador real conserva o sorteio em r6. O adaptador move r1 para
    # r6, chama 0x081795A0 e restaura r6. Só roda nesta cópia de teste.
    addr = 0x0203AEC0 + 384
    code = bytes.fromhex("40b50e00024b00f001f840bd18470000a1951708")
    for i, byte in enumerate(code):
        t.c.write8(addr + i, byte)
    set_var(t.c, 0)
    result = []
    for roll in (35, 34, 35, 35, 100, 35):
        result.append([roll, t.svc.native(addr, 25, roll), t.g.var(VAR)])
    assert result == [[35, 34, 241], [34, 34, 0], [35, 34, 241],
                      [35, 34, 242], [100, 100, 0], [35, 34, 241]], result
    return result


def evolution(t, source, level, held=0, stone=0, mimic=False):
    c, native = t.c, t.svc.native
    c.write8(PARTY - 8, 0)
    for i in range(600):
        c.write8(PARTY + i, 0)
    assert native(0x0820EAA0, source, level, held) == 0
    if mimic:
        native(0x081C66A4, PARTY, 102, 0)
    # Adaptador Thumb em gStringVar4 na cópia de teste. Argumentos 1–3
    # chegam por registradores. r3 = NULL, [sp] = &canStop, [sp+4] = CHECK_EVO.
    # Chama GetEvolutionTargetSpecies sem substituir sua implementação.
    addr = 0x0203AEC0 + 384
    code = bytes.fromhex("10b584b00023019302ac0094024c00f002f804b010bd2047f1911c08")
    for i, byte in enumerate(code):
        c.write8(addr + i, byte)
    return native(addr, PARTY, 2 if stone else 0, stone)


def targets(t, new):
    sel = {}
    for old in (0, 1, 2, 3, 0xF1, 0xF2):
        set_var(t.c, old)
        region = t.svc.native(0x0817959C)
        if new:
            assert region == 1
        elif old in (1, 2, 3):
            assert region == old + 6
        sel[old] = region
    dest = {}
    for old, source, level, stone, target in (
            (1, 25, 20, 213, 26), (1, 102, 20, 214, 103), (1, 104, 28, 0, 105),
            (2, 109, 35, 0, 110), (2, 439, 30, 0, 122), (3, 156, 36, 0, 157)):
        set_var(t.c, old)
        value = evolution(t, source, level, stone=stone, mimic=source == 439)
        dest[source] = value
        expected = target if new else {25: 958, 102: 972, 104: 973, 109: 980, 439: 981, 156: 997}[source]
        assert value == expected, (source, value)
    trades = {}
    if new:
        for k, (s, dst) in TRADES.items():
            trades[k] = [evolution(t, s, lv) for lv in (35, 36)]
            assert trades[k] == [0, dst], (k, trades[k])
        for k, (s, dst, item) in HELD.items():
            trades[k] = [evolution(t, s, 29, item), evolution(t, s, 30), evolution(t, s, 30, item)]
            assert trades[k] == [0, 0, dst], (k, trades[k])
    return dict(regiao=sel, destinos=dest, trocas=trades)


def tutor(t, lab, new):
    g = t.g
    set_var(t.c, 1)
    g.warp(LABS[lab], 3, 6)
    g.press(64, wait=14)
    g.press(1, wait=100)
    assert not g.unlocked()
    t.shot(lab)
    g.press(1, wait=90)
    t.shot(lab + "-2")
    if new:
        for _ in range(6):
            if g.unlocked():
                break
            g.press(2, wait=36)
        assert g.unlocked() and g.var(VAR) == 1


def prove(lib, base, out, edition):
    report = {}
    info = json.loads((MOD / "manifest.json").read_bytes())[edition]
    for new, folder, key in ((False, base, "parent"), (True, ROOT / "roms", "rom")):
        rom = folder / f"Pokemon-Journey-Gen1-4-{edition}.gba"
        digest = sha256(rom.read_bytes()).hexdigest()
        assert digest == info[key + "_sha256"]
        dest = out / edition / ("depois" if new else "antes")
        dest.mkdir(parents=True)
        row = report[dest.name] = dict(rom=digest)
        for case in [*RODS, *LABS, "destinos"] + (["mista"] if new else []):
            with TemporaryDirectory() as tmp:
                t = P["setup"](lib, rom, dest, edition, case if case in RODS else 709, Path(tmp))
                try:
                    if case in LABS:
                        tutor(t, case, new)
                    elif case == "destinos":
                        if new:
                            row["piso"] = rate(t)
                        row[case] = targets(t, new)
                    else:
                        rods = RODS if case == "mista" else [case] * 3
                        row[str(case)] = fish(t, rods, new)
                    row.setdefault("imagens", {}).update(t.frames)
                finally:
                    t.c.stop()
        print(edition, dest.name, row["destinos"]["destinos"], flush=True)
    with ZipFile(out / (edition + ".zip"), "w", ZIP_DEFLATED) as z:
        z.writestr("resumo.json", json.dumps(report, indent=2) + "\n")
        for f in sorted((out / edition).glob("*/*")):
            z.write(f, f.relative_to(out / edition))


if __name__ == "__main__":
    for ed in ("Normal", "Hard"):
        prove(*map(Path, sys.argv[1:]), ed)
