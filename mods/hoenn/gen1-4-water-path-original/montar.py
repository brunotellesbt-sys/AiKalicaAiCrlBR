"""Retira a extensão de Six Island e a ponte do #317. Preserva os traços do Atlas até o #324."""
from pathlib import Path
from runpy import run_path
import shutil
from struct import pack, unpack_from
from tempfile import TemporaryDirectory
import sys

HERE = Path(__file__).resolve().parent
ports = run_path(str(HERE.parent / "gen1-4-acabamento-portos/montar.py"))
island = run_path(str(HERE.parent / "gen1-4-ilha5/montar.py"))
common = ports["common"]
PORT, PATH = ports["PORT"], ports["PATH"]
SITE, CODE, PREVIOUS = 0x46E036, 0x47AA00, 0x47B900


def parent(data, edition):
    return common["transform"](data, edition, True, HERE)


def install(data, edition):
    return common["transform"](data, edition, False, HERE)


def baseline(data, edition):
    # Recuperar a referência pré-317 apenas para os dados restaurados.
    for layer in ("surf-ilha2", "agua-ilha5", "porto-ilha"):
        data = common["transform"](data, edition, True, HERE.parent / ("gen1-4-" + layer))
    return ports["parent"](island["parent"](data, edition), edition)


def prepare(raw, original, code):
    from campanha import Campaign
    from mapa import pointer

    game = Campaign(raw)
    rom = bytearray(raw)

    def restore(offset, length):
        rom[offset:offset+length] = original[offset:offset+length]

    # A grade de 24 x 30 ainda existe no endereço original. Religar o layout.
    layout = game.layouts[game.lids[PORT]]
    grid = pointer(original, layout + 12)
    if raw[grid:grid+1440] != original[grid:grid+1440] or pointer(raw, layout + 12) != ports["GRID"]:
        raise ValueError("A grade de Six Island diverge da base")
    restore(layout, 16)
    restore(ports["GRID"], 24*40*2)
    # Devolver os três metatiles da ponte e os atributos do banco de Water Path.
    bank = pointer(raw, game.layouts[game.lids[PATH]] + 20)
    for offset, size in ((12, 16), (16, 4)):
        restore(pointer(raw, bank + offset) + (0x370 - 640)*size, 3*size)
    # Desfazer somente as três projeções introduzidas pela ampliação.
    shore = island["coast"]
    start, end = shore["TABLE"], 0x47A400
    points = shore["bands"](game)
    updated = shore["bands"](Campaign(bytes(rom)))

    def table(rows):
        data = pack("<I", len(rows)) + b"".join(
            pack("<4B", y + 7, x + 7, n, g) for (g, n), x, y in sorted(rows)
        )
        return data.ljust(end - start, b"\0")

    extra = {((94, 24), 7, y) for y in range(12, 15)}
    # Desde o #322 há projeções do cais da Ilha 5 além das faixas automáticas.
    # Conservar a ordem e os bytes de todas as entradas que não são da extensão.
    count = unpack_from("<I", raw, start)[0]
    if start + 4 * (count + 1) > end:
        raise ValueError("Tabela de projeções fora do limite")
    stored = set()
    for i in range(count):
        y, x, n, g = unpack_from("<4B", raw, start + 4 * (i + 1))
        stored.add(((g, n), x - 7, y - 7))
    if raw[start:end] != table(stored) or points != updated | extra or updated & extra or not extra <= stored:
        raise ValueError("Projeções inesperadas na divisa")
    rom[start:end] = table(stored - extra)

    call = common["call"]
    if raw[SITE:SITE+4] != call(PREVIOUS, SITE) or any(rom[CODE:0x47AC00]) or len(code) > 512:
        raise ValueError("Continue incompatível")
    rom[CODE:CODE+len(code)] = code
    rom[SITE:SITE+4] = call(CODE, SITE)
    return bytes(rom)


def rows(current, original):
    from campanha import Campaign
    w, h, new = ports["grid"](Campaign(current), PATH)
    ow, oh, old = ports["grid"](Campaign(original), PATH)
    changes = [(i % w, i // w, a, b) for i, (a, b) in enumerate(zip(new, old)) if a != b]
    if (w, h) != (ow, oh) or len(changes) != 59:
        raise ValueError("Water Path não corresponde ao #317")
    return changes


def build(base, output):
    from campanha import Campaign
    from aplicar_edicoes import patch
    import migrar

    source = migrar.pair(base)
    original = {ed: baseline(raw, ed) for ed, raw in source.items()}
    hooks = run_path(str(HERE.parent / "gen1-4-praias/hooks.py"))
    code = hooks["compile_hook"](0, PREVIOUS, HERE / "continuar.c")
    prepared = {ed: prepare(raw, original[ed], code) for ed, raw in source.items()}
    edits = rows(prepared["Normal"], original["Normal"])
    if edits != rows(prepared["Hard"], original["Hard"]):
        raise ValueError("As edições divergem em Water Path")
    with TemporaryDirectory() as tmp:
        base324, before, editor, after = [Path(tmp) / part for part in ("324", "base", "editor", "final")]
        migrar.export(base324, source)
        migrar.export(before, prepared)
        shutil.copytree(before, editor)
        game = Campaign(prepared["Normal"])
        common["edit"](editor, game.lids[PATH], game.names[PATH], edits)
        paths = migrar.differences(before, editor)
        if paths != {"data/layouts/J654/map.bin"}:
            raise ValueError(paths)
        final = {ed: patch(raw, editor, paths) for ed, raw in prepared.items()}
        for ed, raw in final.items():
            now, then = Campaign(raw), Campaign(original[ed])
            for key in (PORT, PATH):
                if ports["grid"](now, key) != ports["grid"](then, key):
                    raise ValueError((ed, key))
        migrar.export(after, final)
        if diff := migrar.differences(after, editor):
            raise ValueError(diff)
        migrar.save_pair(output, source, final, migrar.differences(base324, after), after)


if __name__ == "__main__":
    build(*map(Path, sys.argv[1:]))
