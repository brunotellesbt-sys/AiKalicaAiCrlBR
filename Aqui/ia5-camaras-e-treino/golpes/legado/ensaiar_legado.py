"""Reproduzir a campanha, a varredura e a galeria com as ROMs de distribuição."""

import argparse
import ctypes
import gzip
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from conferir_legado import PACK, MOD, EDITIONS, digest, seed_path, observations, review
from ensaiar import ENEMY, ROOT, campaign, context, sample
from batalha import Services
from testar_menus import menu, play
from testar import screen

sys.path.insert(0, str(ROOT / "tools/hoenn"))
from gen1_4_downloads import rom_at_layer


def capture(run, out):
    svc, c = Services(run), run.c
    context(svc, 40, 0, 1, 6)
    team = sample(svc, 2837, "AIDAN")
    assert team[3][:2] == [81, 1]
    # O menu de resumo lê a equipe do jogador. Usar o registro inteiro do rival.
    for k in range(100):
        c.write8(0x020365CC+k, c.read8(ENEMY+300+k))
    c.write8(0x020365C4, 1)
    menu(run, 1)
    for key in (1, 1, 16, 16):
        run.press(key, wait=110)
    screen(c).save(out)


def sweep(svc, report):
    ids = {idx for idx, *_ in observations(report)}
    assert len(ids) == 73
    trainers = [(i, name) for i, name, _ in report["cenarios"][0]["equipes"] if i in ids]
    teams = {}
    for n in range(1, 101):
        context(svc, 0x2513, 0, 1, n)
        teams[str(n)] = {str(i): sample(svc, i, name) for i, name in trainers}
    return teams


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("lib", type=Path)
    parser.add_argument("edition", choices=EDITIONS)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    ed, out = args.edition, args.out
    out.mkdir(parents=True, exist_ok=True)
    core = ctypes.CDLL(str(args.lib.resolve()))
    core.image.restype = ctypes.c_void_p
    final = rom_at_layer(ROOT, ed, MOD.name)
    seed = seed_path(ed)
    log = dict(save=digest(seed.read_bytes()), roms=[])
    for key, data in (("antes", PACK["parent"](final, ed)), ("depois", final)):
        log["roms"].append(digest(data))
        with TemporaryDirectory() as temp:
            folder = Path(temp)
            rom = folder / f"Pokemon-Journey-Gen1-4-{ed}.gba"
            rom.write_bytes(data)
            with play(core, rom, seed, folder) as run:
                log[key] = campaign(Services(run), data)
            with play(core, rom, seed, folder) as run:
                log["varredura_" + key] = sweep(Services(run), log["antes"])
            with play(core, rom, seed, folder) as run:
                capture(run, out / f"{key}-{ed}.png")
            print(ed, key, flush=True)
    decisions = review(log)
    if ed == "Normal":
        (out / "decisoes.tsv").write_text(decisions)
    payload = json.dumps(log, separators=(",", ":")).encode()
    (out / f"equipes-{ed}.json.gz").write_bytes(gzip.compress(payload, mtime=0))


if __name__ == "__main__":
    main()
