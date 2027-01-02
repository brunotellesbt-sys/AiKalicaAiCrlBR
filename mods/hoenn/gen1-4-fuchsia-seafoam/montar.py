"""Ligar o canal da 34 ao porto de Fuchsia e à praia de Seafoam."""

from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from struct import iter_unpack, pack_into, unpack_from
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT / "tools" / name) for name in ("porymap", "hoenn")]
from campanha import Campaign, pointer

common = run_path(str(HERE.parent / "gen1-4-sem-bases/montar.py"))
BASE = HERE.parent / "gen1-4-costa-36/manifest.json"
R19, R20, NORTH, ISLAND = (37, 37), (37, 38), (91, 12), (91, 53)
SEA, REEF = 0x112B, 0x1643
# Espaço de grade devolvido pelo #405. 14 conexões seguidas pelo GPS.
LINKS, GPS, END = 0x126A000, 0x126A0A8, 0x126A290
ROM, PREVIOUS = 0x08000000, 0x4EBD68


def install(data, edition):
    return common["transform"](data, edition, False, HERE)


def parent(data, edition):
    return common["transform"](data, edition, True, HERE)


def assemble():
    with TemporaryDirectory() as tmp:
        subprocess.run(["arm-none-eabi-as", HERE / "gps.s", "-o", "gps.o"],
                       cwd=tmp, check=True)
        subprocess.run(["arm-none-eabi-objcopy", "-O", "binary", "-j", ".text",
                        "gps.o", "gps.bin"], cwd=tmp, check=True)
        return (Path(tmp) / "gps.bin").read_bytes()


def prepare(src, compiled):
    game = Campaign(src)
    buf = bytearray(src)
    if any(src[LINKS:END]) or GPS + len(compiled) > END:
        raise ValueError("Rever a reserva devolvida pelo #405")
    if unpack_from("<I", src, PREVIOUS)[0] != 0x0851FE51:
        raise ValueError("Cadeia anterior do GPS divergente")
    buf[GPS:GPS + len(compiled)] = compiled
    pack_into("<I", buf, PREVIOUS, ROM + GPS + 1)
    cursor = LINKS
    for land, channel, offset in ((R19, NORTH, 8), (R20, ISLAND, 41)):
        for key, direction, dx, dest in (
            (land, 1, offset, channel), (channel, 2, -offset, land)
        ):
            # Preservar todas as conexões antigas na ordem de busca do motor.
            p = pointer(src, game.headers[key] + 12)
            n = unpack_from("<I", src, p)[0]
            q = pointer(src, p + 4)
            rows = src[q:q + n * 12]
            if any(d == direction for (d,) in iter_unpack("<I8x", rows)):
                raise ValueError(f"Borda ocupada em {key}")
            pack_into("<II", buf, p, n + 1, ROM + cursor)
            buf[cursor:cursor + len(rows)] = rows
            cursor += len(rows)
            pack_into("<IiBBxx", buf, cursor, direction, dx, *dest)
            cursor += 12
    assert cursor == GPS
    return bytes(buf)


def plan(game, k):
    # Conservar os dois maciços 2×2 da Rota 20 como ombreiras.
    # Na 19, retirar inteira a pedra que invadia a passagem.
    changes = {
        R19: {(x, y): SEA for x in range(9, 15) for y in (57, 58, 59)},
        NORTH: {(x, 0): SEA for x in range(1, 7)},
        R20: {(x, y): SEA for x in range(58, 64) for y in (18, 19)},
        ISLAND: {(x, 0): SEA for x in range(17, 23)},
    }
    for x in (0, 7):
        changes[NORTH][x, 0] = REEF
        changes[R19][8 + x, 59] = REEF
    changes[ISLAND][16, 0] = REEF
    # Fileira contínua na altura da base do rochedo 2×2 que fica a oeste.
    for x in (3, 6, 7):
        changes[R19][x, 57] = SEA
        changes[R19][x, 58] = REEF
    desc, raw, *_ = game.layout(game.lids[k])
    result = []
    for (x, y), new in sorted(changes[k].items()):
        old = unpack_from("<H", raw, 2 * (x + y * desc["width"]))[0]
        if old != new:
            result.append((x, y, old, new))
    return result


def build(base, out):
    import migrar
    from aplicar_edicoes import patch

    originals = migrar.pair(base)
    compiled = assemble()
    reference = json.loads(BASE.read_bytes())
    for edition, raw in originals.items():
        if sha256(raw).hexdigest() != reference[edition]["rom_sha256"]:
            raise ValueError("Base esperada: #407")
    prepared = {ed: prepare(data, compiled) for ed, data in originals.items()}
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        before, folder, after = [root / name for name in ("before", "editor", "after")]
        migrar.export(before, originals)
        migrar.check_archive(before, base / migrar.ARCHIVE.name)
        migrar.export(folder, prepared)
        maps = [Campaign(data) for data in prepared.values()]
        names = set()
        report = ["mapa\tx\ty\tantes\tdepois\n"]
        for k in (R19, R20, NORTH, ISLAND):
            lid = maps[0].lids[k]
            rows = plan(maps[0], k)
            assert rows and rows == plan(maps[1], k)
            common["edit"](folder, lid, maps[0].names[k], rows)
            names.add(f"data/layouts/J{lid}/map.bin")
            report.extend(
                f"{k[0]}.{k[1]}\t{x}\t{y}\t{v:04X}\t{z:04X}\n" for x, y, v, z in rows
            )
        final = {ed: patch(data, folder, names) for ed, data in prepared.items()}
        migrar.export(after, final)
        if diff := migrar.differences(after, folder):
            raise ValueError(diff)
        migrar.save_pair(
            out, originals, final, migrar.differences(before, after), after
        )
    (out / "montagem/grade.tsv").write_text("".join(report))


if __name__ == "__main__":
    build(*map(Path, sys.argv[1:]))
