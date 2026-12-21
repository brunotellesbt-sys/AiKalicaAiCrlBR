"""Suavizar a curva de pedras a nordeste de Cinnabar."""

from hashlib import sha256
from pathlib import Path
from runpy import run_path
from shutil import copytree
from struct import pack_into, unpack_from
from subprocess import run
from tempfile import TemporaryDirectory
import json, sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT / "tools" / n) for n in ("porymap", "hoenn")]

common = run_path(str(HERE.parent / "gen1-4-sem-bases/montar.py"))
CODE, TABLE, END = 0x154BC00, 0x154BD00, 0x154C000
# Última pedra da vertical e primeira da horizontal. Conservar a diagonal.
EDITS = {
    (37, 40): [(22, 49, 0x1643, 0x112B)],
    (37, 38): [(0, 1, 0x16E6, 0x112A)],
}


def install(data, edition):
    return common["transform"](data, edition, False, HERE)


def parent(data, edition):
    return common["transform"](data, edition, True, HERE)


def hook(buf, table, code):
    if (
        unpack_from("<II", buf, 0x51EE24) != (0x08520000, 0x0954B801)
        or any(buf[CODE:END])
        or len(code) > TABLE - CODE
        or len(table) > END - TABLE
    ):
        raise ValueError("Reserva de Continue divergente")
    buf[CODE : CODE + len(code)] = code
    buf[TABLE : TABLE + len(table)] = table
    pack_into("<I", buf, 0x51EE28, 0x08000001 + CODE)


def assemble():
    with TemporaryDirectory() as tmp:
        run(
            ["arm-none-eabi-as", HERE / "retomar.s", "-o", "view.o"],
            cwd=tmp,
            check=True,
        )
        run(
            [
                "arm-none-eabi-objcopy",
                "-O",
                "binary",
                "-j",
                ".text",
                "view.o",
                "view.bin",
            ],
            cwd=tmp,
            check=True,
        )
        return (Path(tmp) / "view.bin").read_bytes()


def build(base, out):
    import migrar
    from aplicar_edicoes import patch

    raw = migrar.pair(base)
    manifest = json.loads(
        (HERE.parent / "gen1-4-praia-dewford/manifest.json").read_bytes()
    )
    if any(
        sha256(b).hexdigest() != manifest[ed]["rom_sha256"] for ed, b in raw.items()
    ):
        raise ValueError("Use as ROMs do #330")
    game, hard = migrar.common(raw)
    entries = EDITS
    tables = run_path(str(HERE.parent / "gen1-4-mar-aberto/montar.py"))["tables"]
    table = tables(entries, game)
    code = assemble()
    with TemporaryDirectory() as tmp:
        before, folder, after = [Path(tmp) / n for n in ("base", "editor", "final")]
        migrar.export(before, raw)
        migrar.check_archive(before, base / migrar.ARCHIVE.name)
        copytree(before, folder)
        for key, rows in entries.items():
            common["edit"](folder, game.lids[key], game.names[key], rows)
        files = migrar.differences(before, folder)
        if files != {f"data/layouts/J{game.lids[k]}/map.bin" for k in entries}:
            raise ValueError(files)
        final = {}
        for ed, rom in raw.items():
            data = bytearray(patch(rom, folder, files))
            hook(data, table, code)
            final[ed] = bytes(data)
        migrar.export(after, final)
        if diff := migrar.differences(after, folder):
            raise ValueError(diff)
        migrar.save_pair(out, raw, final, migrar.differences(before, after), after)


if __name__ == "__main__":
    build(*map(Path, sys.argv[1:]))
