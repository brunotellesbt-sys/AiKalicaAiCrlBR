"""B1 · Circuit Town em J516. Montagem reversível sobre o #337."""

from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from shutil import copytree
from struct import iter_unpack, pack, pack_into, unpack_from
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASE = HERE.parent / "gen1-4-nomes-sevii"
common = run_path(str(HERE.parent / "gen1-4-sem-bases/montar.py"))
plaza = run_path(str(HERE / "praca.py"))
KEY, LID = (37, 44), 516
BANK = 0x10B8900
GFX, BLOCKS, OLD_ATTR, ATTR = 0x1549000, 0x154A000, 0x154AB00, 0x154AC00
SIGN, END = 0x154AF00, 0x154B000
OLD_COUNT, CUT = 168, 640
FIRST = 0x347


def install(data, edition):
    return common["transform"](data, edition, False, HERE)


def parent(data, edition):
    return common["transform"](data, edition, True, HERE)


def prepare(game):
    from mapa import pointer, terrain, unpack_tiles
    from build_gen1_4_good_rod import EventScripts

    compress = run_path(str(HERE.parent / "gen1-4-porto-celadon/montar.py"))["lz77"]
    raw = game.data
    layout = game.layouts[LID]
    if (
        game.lids[KEY] != LID
        or game.limits[LID] != (CUT, CUT, OLD_COUNT)
        or pointer(raw, layout + 20) != BANK
        or [pointer(raw, BANK + n) for n in (4, 12, 16)] != [GFX, BLOCKS, OLD_ATTR]
    ):
        raise ValueError("O banco de Cerulean mudou")
    edits, blocks = plaza["draw"](game)
    for x, y, old, _ in edits:
        if not (43 <= x <= 60 and 1 <= y <= 11) or old >> 12 == 1:
            raise ValueError(f"Fora da área terrestre da praça em {(x, y)}")
    count = OLD_COUNT + len(blocks)
    if (
        BLOCKS + 16 * count > ATTR
        or ATTR + 4 * count > SIGN
        or any(raw[BLOCKS + 16 * OLD_COUNT : OLD_ATTR])
        or any(raw[OLD_ATTR + 4 * OLD_COUNT : END])
    ):
        raise ValueError("Reserva local indisponível")
    # O banco também atende Cerulean City e outras rotas. Nenhum bloco
    # existente pode usar os quadrantes que recebem a arte da praça.
    chips = list(plaza["graphics"]())
    for lid, address in game.layouts.items():
        if pointer(raw, address + 20) != BANK:
            continue
        _, _, grid, rim, *_ = terrain(raw, address)
        if any((w & 1023) >= CUT + OLD_COUNT for (w,) in iter_unpack("<H", grid + rim)):
            raise ValueError(f"Metatile ocupado em J{lid}")
        for k in (0, 1):
            existing = game.resources[game.banks[lid, k][9:]][1]
            if any(
                FIRST <= w & 1023 < FIRST + len(chips)
                for (w,) in iter_unpack("<H", existing)
            ):
                raise ValueError(f"Gráfico ocupado em J{lid}")
    art = bytearray(unpack_tiles(raw, GFX))
    start, stop = (FIRST - CUT) * 32, (FIRST - CUT + len(chips)) * 32
    if stop > len(art) or any(art[start:stop]):
        raise ValueError("Quadrantes indisponíveis")
    old = compress(art)
    if raw[GFX : GFX + len(old)] != old or any(raw[GFX + len(old) : BLOCKS]):
        raise ValueError("Origem gráfica divergente")
    art[start:stop] = b"".join(chips)
    packed = compress(art)
    if GFX + len(packed) > BLOCKS:
        raise ValueError("Arte não cabe no banco local")
    buf = bytearray(raw)
    buf[GFX:BLOCKS] = packed.ljust(BLOCKS - GFX, b"\0")
    if unpack_tiles(buf, GFX) != art:
        raise ValueError("Gráficos alterados após a compressão")
    buf[OLD_ATTR : OLD_ATTR + 4 * OLD_COUNT] = bytes(4 * OLD_COUNT)
    buf[ATTR : ATTR + 4 * OLD_COUNT] = raw[OLD_ATTR : OLD_ATTR + 4 * OLD_COUNT]
    pack_into("<I", buf, BANK + 16, 0x08000000 + ATTR)
    for i, (tile, flags) in enumerate(blocks, OLD_COUNT):
        buf[BLOCKS + 16 * i : BLOCKS + 16 * (i + 1)] = tile
        pack_into("<I", buf, ATTR + 4 * i, flags)
    # Uma placa já existente junto à porta de Bill. Preservar a mensagem
    # original na segunda página e manter o mesmo evento em (48,4).
    script = 0x34C3C5
    row = game.map(KEY)["bg_events"][0]
    if (
        (row["x"], row["y"], row["script"]) != (48, 4, "JourneyScript_0834C3C5")
        or raw.count(pack("<I", script + 0x08000000)) != 1
        or raw[script : script + 9] != bytes.fromhex("0f0063c83408090302")
    ):
        raise ValueError("Placa de Bill divergente")
    text = EventScripts(SIGN)
    text.text("town", "CIRCUIT TOWN\nPower from the sun, links by sea.")
    text.data[-1] = 0xFB
    source = pointer(raw, script + 2)
    text.data.extend(raw[source : raw.index(255, source) + 1])
    if SIGN + len(text.data) > END:
        raise ValueError("Texto longo")
    buf[SIGN : SIGN + len(text.data)] = text.data
    pack_into("<I", buf, script + 2, 0x08000000 + SIGN)
    # Porymap mede o banco realocado pelo último ID usado. Instalar uma
    # luminária de referência antes de abrir o projeto no editor.
    x, y, _, marker = next(e for e in edits if e[3] & 1023 == CUT + count - 1)
    pack_into("<H", buf, pointer(raw, layout + 12) + 2 * (72 * y + x), marker)
    sizes = dict(
        tiles=len(chips),
        metatiles=len(blocks),
        original=len(old),
        compressed=len(packed),
        text=len(text.data),
        cells=len(edits),
    )
    return bytes(buf), edits, sizes


def build(base, output):
    sys.path.insert(0, str(ROOT / "tools/porymap"))
    from aplicar_edicoes import patch
    import migrar

    source = migrar.pair(base)
    ref = json.loads((BASE / "manifest.json").read_bytes())
    prepared = {}
    edits = sizes = None
    for ed, game in zip(migrar.EDITS, migrar.common(source), strict=True):
        if sha256(source[ed]).hexdigest() != ref[ed]["rom_sha256"]:
            raise ValueError("Usar as duas ROMs do #337")
        data, cells, info = prepare(game)
        if prepared and (cells != edits or info != sizes):
            raise ValueError("Praças divergentes")
        edits, sizes = cells, info
        prepared[ed] = data
    with TemporaryDirectory() as tmp:
        before, art, editor, after = [
            Path(tmp) / s for s in ("antes", "arte", "editor", "final")
        ]
        migrar.export(before, source)
        migrar.export(art, prepared)
        copytree(art, editor)
        start = (art / "data/layouts/J516/map.bin").read_bytes()
        visible = [
            row
            for row in edits
            if unpack_from("<H", start, 2 * (72 * row[1] + row[0]))[0] != row[3]
        ]
        if len(visible) != len(edits) - 1:
            raise ValueError("A luminária de referência mudou")
        common["edit"](editor, LID, game.names[KEY], visible)
        changed = migrar.differences(art, editor)
        if changed != {"data/layouts/J516/map.bin"}:
            raise ValueError(changed)
        final = {ed: patch(data, editor, changed) for ed, data in prepared.items()}
        migrar.export(after, final)
        if diff := migrar.differences(after, editor):
            raise ValueError(diff)
        files = migrar.differences(before, after)
        bank = "data/tilesets/secondary/s10b8960x10b8900/"
        if files != changed | {
            bank + n for n in ("metatiles.bin", "metatile_attributes.bin", "tiles.png")
        }:
            raise ValueError(files)
        migrar.save_pair(output, source, final, files, after)
    (output / "grade.tsv").write_text(
        "x\ty\tantes\tdepois\n"
        + "".join(
            f"{x}\t{y}\t{old:04X}\t{new:04X}\n"
            for x, y, old, new in sorted(edits, key=lambda v: (v[1], v[0]))
        )
    )
    (output / "memoria.json").write_text(json.dumps(sizes, indent=2) + "\n")


if __name__ == "__main__":
    build(*map(Path, sys.argv[1:]))
