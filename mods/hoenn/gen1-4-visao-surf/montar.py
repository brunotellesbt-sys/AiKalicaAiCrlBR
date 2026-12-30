"""Editar somente a posição, direção fixa e visão dos nadadores pelo Porymap."""
import csv
from hashlib import sha256
from pathlib import Path
from runpy import run_path
from struct import unpack_from
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASE = HERE.parent / "gen1-4-reserva-mochila/manifest.json"
transform = run_path(str(HERE.parent / "gen1-4-sem-bases/montar.py"))["transform"]
FACING = dict(zip("NSOL", range(7, 11)))


def install(data, edition):
    return transform(data, edition, False, HERE)


def parent(data, edition):
    return transform(data, edition, True, HERE)


def patch(source):
    sys.path.insert(0, str(ROOT / "tools/porymap"))
    from campanha import Campaign
    from aplicar_edicoes import patch_events

    game = Campaign(source)
    keys = {name: k for k, name in game.names.items()}
    changes = {}
    seen = set()
    with (HERE / "guardas.tsv").open() as f:
        for row in csv.DictReader(f, delimiter="\t"):
            k = keys[row["map"]]
            if k not in changes:
                changes[k] = game.map(k)
            trainer = int(row["id"])
            if trainer in seen or not 90 <= k[0] <= 96:
                raise ValueError(row)
            seen.add(trainer)
            if int(row["route"]) != source[0x523280 + 128 * (k[0] - 90) + k[1]]:
                raise ValueError(row)
            for e in changes[k]["object_events"]:
                if e.get("trainer_type") != "TRAINER_TYPE_1":
                    continue
                s = int(e["script"].split("_")[-1], 16) - 0x8000000
                if source[s:s+3] == b"\x5c\x04\x00" and unpack_from("<H", source, s+3)[0] == trainer:
                    break
            else:
                raise ValueError(row)
            if ((e["x"], e["y"], e["movement_type"], e["trainer_sight_or_berry_tree_id"], e["elevation"])
                    != (int(row["old_x"]), int(row["old_y"]),
                        f'MOVEMENT_TYPE_{FACING[row["old_facing"]]}', row["old_range"], 1)):
                raise ValueError(row)
            e.update(x=int(row["x"]), y=int(row["y"]),
                     movement_type=f'MOVEMENT_TYPE_{FACING[row["facing"]]}',
                     trainer_sight_or_berry_tree_id=row["range"])
    data = bytearray(source)
    for k, saved in changes.items():
        patch_events(data, game, k, saved)
    return bytes(data)


if __name__ == "__main__":
    build = run_path(str(ROOT / "tools/hoenn/build_gen1_4_reversible.py"))["build_pair"]
    build(Path(sys.argv[1]), Path(sys.argv[2]), BASE, patch,
          {"guardas_sha256": sha256((HERE / "guardas.tsv").read_bytes()).hexdigest()})
