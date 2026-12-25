"""Medir em mGBA quando A é aceito nas três varas, a partir do save da foz."""
from hashlib import sha256
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
FOZ = ROOT / "Aqui/provas-ia2-gen1-4/foz"
sys.path.insert(0, str(FOZ))
from pesca import (ACTION, DEX, FIELD, Run, Trip, bridge, enable_dex, fingerprint,
                   inventory, phase, stock_ball, throw)
from divisas_248 import BATTLE

START = (0x6007, 23, 15, 8)


def setup(lib, rom, out, edition, rod, tmp):
    with ZipFile(FOZ / "provas.zip") as z:
        [name] = [s for s in z.namelist() if s.startswith(f"{edition}/sem/028-")
                  and s.endswith("/local.sav")]
        seed = tmp / "inicio.sav"
        seed.write_bytes(z.read(name))
    c = bridge(lib)
    g = Run(c, rom, seed, tmp, FIELD)
    t = Trip(g, out)
    assert t.state() == START
    # Preparação descartável. A partir de SELECT, somente leitura e botões.
    text = c.read32(0x030052D0) + 30
    c.write8(text, (c.read8(text) & ~7) | 2)
    enable_dex(g)
    stock_ball(g)
    t.repel(0)
    phase(t, 12 if rod == 711 else 0)
    if inventory(g, rod) == (0, 0):
        assert t.svc.native(0x0816869C, rod, 1)
    c.write16(c.read32(0x030052CC) + 0x496, rod)
    return t


def task(c):
    return next((a for a in range(0x03006D3C, 0x03006D3C + 640, 40)
                 if c.read8(a + 4) and c.read32(a) == 0x08152A09), None)


def battle(t, capture):
    g, c = t.g, t.c
    for _ in range(70):
        if fingerprint(g, (154, 126, 233, 151)) == ACTION:
            break
        g.press(1, wait=45)
    else:
        raise AssertionError("Sem menu de batalha")
    dex = c.read16(0x02000460)
    assert 0 < dex < 1024, dex
    result = dict(especie=dex)
    if capture:
        t.shot("batalha")
        throw(g)
        c.frames(120, 0)
        assert g.unlocked() and t.state() == START and t.svc.native(DEX, dex, 1)
        t.shot("captura")
        result["save"] = t.svc.save_and_continue(t.dest / "captura.sav")
        assert g.unlocked() and t.state() == START and t.svc.native(DEX, dex, 1)
        t.shot("continue")
    return result


def cast(t, rod, delay):
    g, c = t.g, t.c
    for attempt in range(1, 41):
        g.press(4, wait=10)
        trace = []
        bite = None
        for f in range(1200):
            if c.read32(0x030067D8) == BATTLE:
                assert any(s == 11 for _, s in trace)
                result.update(battle(t, rod == 711 and delay == 60))
                return result
            a = task(c)
            state = c.read16(a + 8) if a else -1
            if not trace or trace[-1][1] != state:
                trace.append((f, state))
            if bite is None and state == 7:
                bite = f
                result = dict(tentativa=attempt, mordida=f, etapas=trace,
                              minimo=c.read16(a + 34))
            elapsed = None if bite is None else f - bite
            if rod == 711 and delay in (16, 60):
                if elapsed == 4:
                    t.shot("aviso")
                if delay == 60 and elapsed == delay:
                    t.shot("antes-do-toque")
                if elapsed == delay + 34 and delay == 16:
                    t.shot("resposta")
            if not a and f > 10 and g.unlocked() and not any(s == 11 for _, s in trace):
                if bite is not None:
                    assert t.state() == START
                    return result
                c.frames(18 + attempt % 31, 0)
                break
            # Pulso de um quadro. Nenhum segundo toque para fisgar.
            # Avançar texto só após o resultado ou quando não houve mordida.
            dismiss = bite is None and state in (13, 16, 17) and f % 12 == 0
            if state in (12, 17) and elapsed is not None and elapsed > delay + 35:
                dismiss = f % 12 == 0
            c.frames(1, int(elapsed == delay or dismiss))
        else:
            raise AssertionError((rod, delay, trace))
    raise AssertionError("Sem mordida")


def measure(lib, rom, out, edition, rod, delay, base):
    # No teste rápido de cada versão, selecionar uma tentativa que exige repetição.
    for _ in range(12):
        with TemporaryDirectory() as tmp:
            t = setup(lib, rom, out, edition, rod, Path(tmp))
            try:
                r = cast(t, rod, delay)
                if delay == 16 and r["minimo"] < 2:
                    continue
                states = [s for _, s in r["etapas"]]
                if base and delay == 16:
                    assert states.count(7) == 2 and 10 in states and 14 in states
                elif delay == 120 or base:
                    assert 11 not in states and 14 in states
                    limit = {709: 36, 710: 33, 711: 30}[rod] if base else 121
                    assert r["etapas"][states.index(14)][0] - r["mordida"] == limit
                else:
                    assert states.count(7) == 1 and 10 not in states and "especie" in r
                    assert r["etapas"][states.index(11)][0] == r["mordida"] + delay + 1
                return dict(r, imagens=t.frames)
            finally:
                t.c.stop()
    raise AssertionError("Não ocorreu uma pescaria com múltiplas rodadas")


def prove(lib, source, edition, output):
    info = json.loads((HERE / "manifest.json").read_bytes())[edition]
    report = {}
    output.mkdir(parents=True, exist_ok=False)
    for base, folder, key in [(True, source, "parent"), (False, ROOT / "roms", "rom")]:
        rom = folder / f"Pokemon-Journey-Gen1-4-{edition}.gba"
        digest = sha256(rom.read_bytes()).hexdigest()
        assert digest == info[key + "_sha256"]
        report[key] = dict(sha256=digest)
        for rod in (709, 710, 711):
            delays = [60] if base else [0, 1, 60, 119, 120]
            for delay in delays + ([16] if rod == 711 else []):
                name = f"{rod}-{delay}"
                out = output / key / name
                out.mkdir(parents=True, exist_ok=True)
                r = measure(lib, rom, out, edition, rod, delay, base)
                report[key][name] = r
                print(edition, key, name, r.get("especie", "escapou"), flush=True)
    (output / "medidas.json").write_text(json.dumps(report, indent=2) + "\n")
    with ZipFile(output.with_suffix(".zip"), "w", ZIP_DEFLATED) as z:
        for file in sorted(output.rglob("*")):
            if file.is_file():
                z.write(file, file.relative_to(output))


if __name__ == "__main__":
    prove(Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3], Path(sys.argv[4]) / sys.argv[3])
