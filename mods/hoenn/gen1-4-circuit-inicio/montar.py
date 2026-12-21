"""Circuit Town, contornos das ilhotas e pescadores sobre o #343."""

from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [
    str(HERE),
    str(HERE.parent / "gen1-4-ilhotas-surf"),
    str(ROOT / "tools/porymap"),
    str(ROOT / "tools/hoenn"),
]
common = run_path(str(HERE.parent / "gen1-4-sem-bases/montar.py"))


def install(data, edition):
    return common["transform"](data, edition, False, HERE)


def parent(data, edition):
    return common["transform"](data, edition, True, HERE)


def prepare(raw):
    import migrar, contornos, inicio, pescadores
    from terreno import grid
    from build_gen1_4_good_rod import address

    game, _ = migrar.common(raw)
    tables = run_path(str(HERE.parent / "gen1-4-mar-aberto/montar.py"))["tables"]
    prepared = {}
    for ed, src in raw.items():
        out = bytearray(src)
        inicio.install(game, out)
        pescadores.install(game, out)
        entries = contornos.prepare(game, out)
        for start, end, cut in [
            (0x11DA000, 0x11DB480, 640),
            (0x11DB480, 0x11DC000, 512),
        ]:
            rows = {
                k: v for k, v in entries.items() if game.limits[game.lids[k]][0] == cut
            }
            table = tables(rows, game)
            if len(table) > end - start or any(out[start:end]):
                raise ValueError("Reserva da vista")
            out[start : start + len(table)] = table
        code = inicio.assemble("vista.s")
        if (
            out[0x51EE28:0x51EE2C] != address(0x4EC3D9)
            or any(out[0x51AF80:0x51B000])
            or len(code) > 128
        ):
            raise ValueError("Retomada inesperada")
        out[0x51AF80 : 0x51AF80 + len(code)] = code
        out[0x51EE28:0x51EE2C] = address(0x51AF81)
        prepared[ed] = bytes(out)
    # Segunda porta interna no mesmo andar, à direita da sala.
    a = grid(game, (96, 104))
    entries[inicio.ROOM] = [
        (x + 11, y, a[x + 11, y], a[x, y])
        for y in range(2)
        for x in range(3)
        if a[x + 11, y] != a[x, y]
    ]
    return prepared, entries


def build(base, out, work):
    import migrar
    from aplicar_edicoes import patch

    raw = migrar.pair(base)
    ref = json.loads(
        (HERE.parent / "gen1-4-electirizer/manifest.json").read_bytes()
    )
    if any(sha256(b).hexdigest() != ref[ed]["rom_sha256"] for ed, b in raw.items()):
        raise ValueError("Usar o par do #343")
    before, editor, after = [work / s for s in ("antes", "editor", "final")]
    prepared, entries = prepare(raw)
    game, _ = migrar.common(prepared)
    migrar.export(before, raw)
    migrar.check_archive(before, base / migrar.ARCHIVE.name)
    migrar.export(editor, prepared)
    files = set()
    for k, rows in entries.items():
        name = f"data/layouts/J{game.lids[k]}/map.bin"
        files.add(name)
        common["edit"](editor, game.lids[k], game.names[k], rows)
    final = {ed: patch(rom, editor, files) for ed, rom in prepared.items()}
    migrar.export(after, final)
    old, new = migrar.files(before), migrar.files(after)
    delta = {
        k
        for k in old.keys() | new.keys()
        if k not in old or k not in new or old[k].read_bytes() != new[k].read_bytes()
    }
    if not files <= delta or any(
        (editor / f).read_bytes() != (after / f).read_bytes() for f in files
    ):
        raise ValueError("Grade divergente do Porymap")
    migrar.save_pair(out, raw, final, delta, after)


if __name__ == "__main__":
    with TemporaryDirectory() as tmp:
        build(Path(sys.argv[1]), Path(sys.argv[2]), Path(tmp))
