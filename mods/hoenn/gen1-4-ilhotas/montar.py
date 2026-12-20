"""Grama visível nas 13 ilhotas com encontro na areia do Atlas."""

from hashlib import sha256
from pathlib import Path
from runpy import run_path
from tempfile import TemporaryDirectory
from struct import pack, unpack
import json
import shutil
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "tools/porymap"))
common = run_path(str(HERE.parent / "gen1-4-sem-bases/montar.py"))
KEYS = ((90, 60), (90, 62), (90, 64), (90, 66), (92, 50), (94, 10), (94, 11))
CODE, TABLE, CALL = 0x478180, 0x478580, 0x46E036


def install(data, edition):
    return common["transform"](data, edition, False, HERE)


def parent(data, edition):
    return common["transform"](data, edition, True, HERE)


def cells(game, key):
    from campanha import EVENTS, terrain

    m = game.map(key)
    occupied = {(e["x"], e["y"]) for typ in EVENTS for e in m[typ]}
    w, h, data, *_ = terrain(game.data, game.layouts[game.lids[key]])
    return [
        (i % w, i // w, v, 0x300D)
        for i, v in enumerate(unpack(f"<{w*h}H", data))
        if v == 0x3115 and (i % w, i // w) not in occupied
    ]


def update(raw, code, table):
    call = common["call"]
    out = bytearray(raw)
    # JourneyAtlasLandEncounter conserva a seleção das sete áreas e a
    # elevação 3. Em vez de MB_SAND, exigir MB_TALL_GRASS.
    if raw[0x1710BC:0x1710BE] != pack("<H", 0x2921) or raw[CALL : CALL + 4] != call(0x478080, CALL):
        raise ValueError("Base de encontros ou Continue divergente")
    out[0x1710BC] = 2
    out[CALL : CALL + 4] = call(CODE, CALL)
    for start, end, body in [(CODE, TABLE, code), (TABLE, 0x478A00, table)]:
        if len(body) > end - start or any(raw[start : start + len(body)]):
            raise ValueError("Sem espaço para o Continue")
        out[start : start + len(body)] = body
    return bytes(out)


def build(base, out):
    import migrar
    from campanha import Campaign
    from aplicar_edicoes import patch

    source = migrar.pair(base)
    ref = json.loads((HERE.parent / "gen1-4-nadador/manifest.json").read_bytes())
    if any(sha256(raw).hexdigest() != ref[ed]["rom_sha256"] for ed, raw in source.items()):
        raise ValueError("Usar o par do #301")
    game = Campaign(source["Normal"])
    beach = HERE.parent / "gen1-4-praias"
    code = run_path(str(beach / "hooks.py"))["compile_hook"](TABLE, 0x478080)
    with TemporaryDirectory() as tmp:
        before, editor, after = [Path(tmp) / x for x in ("antes", "editor", "depois")]
        migrar.export(before, source)
        shutil.copytree(before, editor)
        changes = set()
        entries = {}
        for key in KEYS:
            lid = game.lids[key]
            rows = cells(game, key)
            entries["%d.%d" % key] = rows
            common["edit"](editor, lid, game.names[key], rows)
            changes.add(f"data/layouts/J{lid}/map.bin")
        if migrar.differences(before, editor) != changes or sum(map(len, entries.values())) != 130:
            raise ValueError("Grade inesperada")
        table = run_path(str(beach / "montar.py"))["tables"](entries, editor)
        final = {ed: update(patch(raw, editor, changes), code, table) for ed, raw in source.items()}
        migrar.export(after, final)
        if migrar.differences(after, editor):
            raise ValueError("Releitura divergente")
        migrar.save_pair(out, source, final, changes, after)


if __name__ == "__main__":
    build(*map(Path, sys.argv[1:]))
