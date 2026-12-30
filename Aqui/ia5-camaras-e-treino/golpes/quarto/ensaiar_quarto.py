"""Gera as equipes da nova versão e compara os resumos no mGBA."""

import argparse
import ctypes
import gzip
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "legado"))
from ensaiar_legado import (EDITIONS, ENEMY, ROOT, Services, context, digest, menu, play,
                            rom_at_layer, sample, screen, seed_path, sweep)

LAYER = "gen1-4-quarto-golpe"
# jogador, registro, nome, posição na equipe, espécie e nível do adversário
SHOTS = {
    "magnemite": (22, 2837, "AIDAN", 4, 81, 17),
    "voltorb": (2, 2837, "AIDAN", 1, 100, 4),
    "shellder": (24, 3052, "PAUL", 2, 90, 25),
    "meditite": (6, 2215, "VICKY", 1, 307, 6),
}


def capture(run, case, target):
    svc, c = Services(run), run.c
    n, idx, name, pos, sid, at = case
    context(svc, 0x2513, 0, 1, n)
    mon = sample(svc, idx, name)[pos-1]
    assert mon[:2] == [sid, at], mon
    # Só a cópia de exibição passa à equipe do jogador no save descartável.
    for k in range(100):
        c.write8(0x020365CC + k, c.read8(ENEMY + (pos-1)*100 + k))
    c.write8(0x020365C4, 1)
    menu(run, 1)
    for key in (1, 1, 16, 16):
        run.press(key, wait=110)
    screen(c).save(target)
    return mon


def limits(run, before):
    """Os níveis 1 a 100 do jogador nem sempre sorteiam o limite exato do adversário."""
    from conferir_legado import RULES

    svc = Services(run)
    names = {idx: name for idx, name, _ in before["depois"]["cenarios"][0]["equipes"]}
    tests = {}
    for idx, pos in ((2837, 1), (2837, 3), (2837, 4), (2866, 1), (2866, 2),
                     (2998, 1), (3001, 1), (3052, 2), (2215, 1)):
        sid = before["varredura_depois"]["1"][str(idx)][pos-1][0]
        level, = [n for (trainer, species, _), (n, _) in RULES.items() if (trainer, species) == (idx, sid)]
        for at in (level - 1, level):
            context(svc, 0x2513, 0, 1, at)
            for seed in range(64):
                mon = sample(svc, idx, names[idx], seed)[pos-1]
                if mon[:2] == [sid, at]:
                    tests[f"{idx}/{pos}/{at}"] = [seed, mon]
                    break
            else:
                raise AssertionError((idx, pos, at))
    return tests


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("lib", type=Path)
    parser.add_argument("edition", choices=EDITIONS)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    ed = args.edition
    core = ctypes.CDLL(str(args.lib.resolve()))
    core.image.restype = ctypes.c_void_p
    seed = seed_path(ed)
    before = json.loads(gzip.decompress((HERE.parent / "legado" / f"equipes-{ed}.json.gz").read_bytes()))
    folder = args.out / ed
    folder.mkdir(parents=True, exist_ok=True)
    log = dict(save=digest(seed.read_bytes()), roms=[], resumos={}, limites={})
    for tag, layer in (("antes", "gen1-4-niveis-legado"), ("depois", LAYER)):
        data = rom_at_layer(ROOT, ed, layer)
        log["roms"].append(digest(data))
        with TemporaryDirectory() as tmp:
            rom = Path(tmp) / f"Pokemon-Journey-Gen1-4-{ed}.gba"
            rom.write_bytes(data)
            log["resumos"][tag] = {}
            for name, case in SHOTS.items():
                with play(core, rom, seed, Path(tmp)) as run:
                    mon = capture(run, case, folder / f"{name}-{tag}.png")
                    log["resumos"][tag][name] = mon
                    print(ed, tag, name, mon, flush=True)
            with play(core, rom, seed, Path(tmp)) as run:
                log["limites"][tag] = limits(run, before)
            if tag == "depois":
                with play(core, rom, seed, Path(tmp)) as run:
                    log["equipes"] = sweep(Services(run), before["antes"])
    raw = json.dumps(log, separators=(",", ":")).encode()
    (args.out / f"equipes-{ed}.json.gz").write_bytes(gzip.compress(raw, mtime=0))


if __name__ == "__main__":
    main()
