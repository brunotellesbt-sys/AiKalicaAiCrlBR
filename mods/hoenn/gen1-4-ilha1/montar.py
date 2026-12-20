"""Revisão dos portos de Sevii nas duas edições Gen 1–4."""

from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from struct import pack, pack_into
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT / "tools/porymap"), str(ROOT / "tools/hoenn")]
common = run_path(str(HERE.parent / "gen1-4-sem-bases/montar.py"))
LINKS, CODE, SITE, LAST = 0x479400, 0x479500, 0x46E036, 0x516070


def install(data, edition):
    return common["transform"](data, edition, False, HERE)


def parent(data, edition):
    return common["transform"](data, edition, True, HERE)


def cells():
    rows = defaultdict(list)
    for line in (HERE / "grade.tsv").read_text().splitlines():
        k, x, y, a, b = line.split()
        rows[tuple(map(int, k.split(".")))].append(
            (int(x), int(y), int(a, 16), int(b, 16))
        )
    return rows


def prepare(raw, code):
    from campanha import Campaign, DIRECTIONS

    game = Campaign(raw)
    out = bytearray(raw)
    ids = {v: k for k, v in game.ids.items()}
    call = common["call"]
    if raw[SITE : SITE + 4] != call(LAST, SITE) or any(raw[LINKS : CODE + len(code)]):
        raise ValueError("Reserva ou rotina anterior divergente")
    # Kindle Road e Treasure Beach compartilham oito colunas. A linha
    # de recife em J640 impede atravessar esta conexão de câmera.
    cursor = LINKS
    for k, side, offset, j in [
        ((37, 46), "up", 32, (37, 45)),
        ((37, 45), "down", -32, (37, 46)),
    ]:
        edges = game.map(k)["connections"]
        if any(e["map"] == game.ids[j] for e in edges):
            raise ValueError("Conexão já presente")
        edges.append(dict(direction=side, offset=offset, map=game.ids[j]))
        block = pack("<II", len(edges), 0x08000008 + cursor)
        for e in edges:
            block += pack(
                "<IiBBxx", DIRECTIONS.index(e["direction"]), e["offset"], *ids[e["map"]]
            )
        pack_into("<I", out, game.headers[k] + 12, 0x08000000 + cursor)
        out[cursor : cursor + len(block)] = block
        cursor += len(block)
    if cursor > CODE or len(code) > 0x400:
        raise ValueError("Reserva insuficiente")
    out[SITE : SITE + 4] = call(CODE, SITE)
    out[CODE : CODE + len(code)] = code
    return bytes(out)


def draw(raw):
    from atlas_journey import read, encode

    out = bytearray(raw)
    for scale in (1, 2):
        pixels = read(raw, scale)
        # Só o ramal vertical que descia da rota até Icefall Cave.
        # A quina da caverna ocupa um dos doze pixels no zoom.
        count = 0
        for y in range(63 * scale, 66 * scale):
            for x in range(160 * scale, 161 * scale):
                i = y * 224 * scale + x
                if pixels[i] == 2:
                    pixels[i] = 1
                    count += 1
        if count != {1: 3, 2: 11}[scale]:
            raise ValueError("Atlas diferente em Icefall Cave")
        encode(out, pixels, scale)
    return bytes(out)


def build(base, out):
    import migrar
    from campanha import Campaign
    from aplicar_edicoes import patch
    from atlas_journey import atlas_files, export_atlas, chart
    from projeto import write

    source = migrar.pair(base)
    ref = json.loads((HERE.parent / "gen1-4-saidas-surf/manifest.json").read_bytes())
    if any(
        sha256(raw).hexdigest() != ref[ed]["rom_sha256"] for ed, raw in source.items()
    ):
        raise ValueError("Usar a dupla do PR 312")
    code = run_path(str(HERE.parent / "gen1-4-praias/hooks.py"))["compile_hook"](
        0, LAST, HERE / "continuar.c"
    )
    banks = {ed: prepare(raw, code) for ed, raw in source.items()}
    game = Campaign(banks["Normal"])
    with TemporaryDirectory() as tmp:
        before, editor, after = [Path(tmp) / k for k in ("antes", "editor", "depois")]
        migrar.export(before, source)
        migrar.export(editor, banks)
        paths = atlas_files(1) | atlas_files(2)
        export_atlas(editor, {ed: draw(raw) for ed, raw in banks.items()}, write)
        for k, rows in cells().items():
            lid = game.lids[k]
            common["edit"](editor, lid, game.names[k], rows)
            paths.add(f"data/layouts/J{lid}/map.bin")
        final = {ed: patch(raw, editor, paths) for ed, raw in banks.items()}
        migrar.export(after, final)
        if diff := migrar.differences(after, editor):
            raise ValueError(f"Releitura divergente {diff}")
        changes = migrar.differences(before, after)
        migrar.save_pair(out, source, final, changes, after)
        (out / "montagem/atlas.png").write_bytes(chart(final["Normal"]))


if __name__ == "__main__":
    build(*map(Path, sys.argv[1:]))
