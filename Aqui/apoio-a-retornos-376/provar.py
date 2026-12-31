"""Ensaio de Continue em cópias de bateria e nos blocos navegáveis do #381."""

import ctypes
from hashlib import sha256
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools/stability"), str(ROOT / "tools/hoenn")]
from run import Session, frame, progress
from test_gen1_4_retornos_376 import CASES, verify_pair
from test_gen1_4_vistas_376 import BUILD, Campaign, META, grid, rom_at_layer, MOD

# Partir da bateria de #380, ir ao ponto a salvar, reabrir no #381 e testar
# um passo e a volta. No último caso, norte deve bater no recife novo.
PATHS = [
    ("Rota12", "LLLLLLL", (7, 0), (15, 0), "NS", (90, 40, 16, 9)),
    ("Birth", "LLLLLLL", (7, 0), (15, 0), "NS", (94, 95, 8, 25)),
    ("Cave06", "OOOOO", (0, 7), (8, 7), "SN", (95, 26, 25, 0)),
    ("Birth", "SSSSSSL", (1, 6), (1, 6), "LO", (95, 11, 2, 6)),
    ("Canal", "NOOO", (0, 1), (0, 1), "NLO", (90, 53, 1, 1)),
]


def travel(lib, roms, folder, edition):
    proofs = []
    with ZipFile(ROOT / f"Aqui/vistas-376/{edition}.zip") as z:
        for name, path, start, end, steps, adjacent in PATHS:
            here = folder / f"{name}-{start[0]}-{start[1]}"
            here.mkdir()
            seed = here / "origem.sav"
            seed.write_bytes(z.read("antes/" + name + ".sav"))
            origin = CASES[name][0]
            old, new = (*origin[:2], *start), (*origin[:2], *end)
            row = {"origem": name, "passos": []}
            for i, rom in enumerate(roms):
                action = ("antes", "depois")[i]
                with TemporaryDirectory() as tmp:
                    s = Session(lib, rom, seed, Path(tmp), here)
                    try:
                        def verify(expected, label):
                            sample = s.verify(list(expected))
                            row["passos"].append([label, *expected, sample["free"], sample["pending"]])

                        s.frames(100, 0)
                        verify(new if i else origin, action + "-Continue")
                        if not i:
                            for button in path:
                                s.move(button)
                            verify(old, path)
                            original = progress(s)
                        elif progress(s) != original:
                            raise ValueError("Progresso mudou na troca de versão")
                        seed = here / (action + ".sav")
                        row[action] = s.save(list(new if i else old), seed)
                        verify(new if i else old, action + "-SAVE-Continue")
                        if original != progress(s):
                            raise ValueError("Progresso mudou depois do SAVE")
                        frame(s.c).save(here / (action + ".png"))
                        if i:
                            for button, expected in zip(steps, ([new] if len(steps) == 3 else []) + [adjacent, new]):
                                s.move(button)
                                verify(expected, button)
                            frame(s.c).save(here / "retorno.png")
                    finally:
                        s.c.stop()
            verify_pair((here / "antes.sav").read_bytes(), seed.read_bytes(), old, new)
            proofs.append(row)
            print(edition, here.name, "OK", flush=True)
    return proofs


def inspect(lib, rom, old, new):
    """Exercitar apenas a rotina de migração, sem boot, movimento ou Flash."""
    c = ctypes.CDLL(str(lib.resolve()))
    if not c.start(os.fsencode(rom)):
        raise ValueError(rom)
    base, active = 0x02026000, 0x02001590
    c.write32(0x030052CC, base)
    call, entry, previous = [0x08000000 + BUILD[k] for k in ("CALL", "HOOK", "PREVIOUS")]

    def invoke(key, x, y, target):
        c.write16(base, x)
        c.write16(base + 2, y)
        c.write16(base + 4, key[0] | key[1] << 8)
        for off in range(0x34, 0x234, 4):
            c.write32(base + off, 0x112B112B)
        # Jogador no último slot e NPC sentinela no primeiro.
        for actors in (active, base + 0x15F0):
            for index, ident in [(0, 1), (15, 255)]:
                p = actors + 36 * index
                c.write8(p, 1)
                c.write8(p + 8, ident)
                for off in (12, 16, 20):
                    c.write32(p + off, x + 7 | (y + 7) << 16)
        if not c.invoke(call, entry, previous):
            raise ValueError("A rotina não encadeou o Continue anterior")
        if (c.read16(base), c.read16(base + 2)) != (target, y):
            raise ValueError((key, x, y, target, c.read16(base)))
        for actors in (active, base + 0x15F0):
            for index, expected in [(0, x), (15, target)]:
                for off in (12, 16, 20):
                    if c.read32(actors + 36 * index + off) != (expected + 7 | (y + 7) << 16):
                        raise ValueError("Ator deslocado", key, x, y, index)
        if any(c.read32(base + off) for off in range(0x34, 0x234, 4)):
            raise ValueError("Vista antiga persistiu")

    result = {}
    try:
        for key, lid in [((90, 53), 1171), ((95, 11), 1632)]:
            before, current = grid(old, lid), grid(new, lid)
            report = {"antigas": 0, "realocadas": [], "atuais": 0}
            for src, label in [(before, "antigas"), (current, "atuais")]:
                for y, row in enumerate(src):
                    for x, cell in enumerate(row):
                        if cell != BUILD["WATER"]:
                            continue
                        target = x
                        if current[y][x] != BUILD["WATER"]:
                            target += len(current[y]) - len(row)
                            if current[y][target] != cell:
                                raise ValueError("Destino fora da água")
                            report["realocadas"].append([x, y, target])
                        invoke(key, x, y, target)
                        report[label] += 1
            result[str(lid)] = report
    finally:
        c.stop()
    return result


def run(lib, out, ed):
    folder = out / ed
    folder.mkdir(parents=True)
    current = rom_at_layer(ROOT, ed, MOD.name)
    before = BUILD["parent"](current, ed)
    info = {"rom": sha256(current).hexdigest(), "base": sha256(before).hexdigest()}
    if (info["rom"], info["base"]) != (META[ed]["rom_sha256"], META[ed]["parent_sha256"]):
        raise ValueError("Camadas incorretas")
    with TemporaryDirectory() as tmp:
        roms = [Path(tmp) / name for name in ("380.gba", "381.gba")]
        for rom, data in zip(roms, (before, current)):
            rom.write_bytes(data)
        info["grade"] = inspect(lib, roms[1], Campaign(before), Campaign(current))
        print(ed, info["grade"], flush=True)
        info["campo"] = travel(lib, roms, folder, ed)
    (folder / "resultado.json").write_text(json.dumps(info, indent=2) + "\n")
    with ZipFile(folder.with_suffix(".zip"), "w", ZIP_DEFLATED) as z:
        for f in sorted(folder.rglob("*")):
            if f.is_file() and f.name != "origem.sav":
                z.write(f, f.relative_to(folder))


if __name__ == "__main__":
    run(Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3])
