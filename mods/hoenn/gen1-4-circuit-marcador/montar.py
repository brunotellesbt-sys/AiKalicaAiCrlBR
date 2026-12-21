"""Retira apenas o símbolo do antigo porto de Cerulean no Atlas de Circuit Town."""
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASE = HERE.parent / "gen1-4-circuit-fly/manifest.json"
transform = run_path(str(HERE.parent / "gen1-4-sem-bases/montar.py"))["transform"]

# Recorte da costa antes de gen1-4-atlas-oeste, em gen1-4-porto-celadon.
# O zoom possui subpixels próprios. A vila termina em x=85.
COAST = {
    1: ("a31", "a31", "a33"),
    2: ("aa3331", "aa3331", "aa3311", "aa3311", "aa3333", "aa3333"),
}


def install(data, edition):
    return transform(data, edition, False, HERE)


def parent(data, edition):
    return transform(data, edition, True, HERE)


def prepare(data, edition):
    import atlas_journey as atlas

    if sha256(data).hexdigest() != json.loads(BASE.read_bytes())[edition]["rom_sha256"]:
        raise ValueError(f"Usar a base do #346 em {edition}")
    rom = bytearray(data)
    for scale, rows in COAST.items():
        pixels = atlas.read(rom, scale)
        for y, row in enumerate(rows):
            start = (5 * scale + y) * 224 * scale + 86 * scale
            marker = bytes(2 if y // scale == x // scale == 1 else 14 for x in range(3 * scale))
            if pixels[start:start + len(row)] != marker:
                raise ValueError("Marcador antigo ausente ou alterado")
            pixels[start:start + len(row)] = bytes(int(c, 16) for c in row)
        atlas.encode(rom, pixels, scale)
    return bytes(rom)


def build(source, output):
    sys.path[:0] = [str(ROOT / "tools" / d) for d in ("porymap", "hoenn")]
    import atlas_journey as atlas
    import migrar
    from zipfile import ZipFile

    original = migrar.pair(source)
    final = {ed: prepare(data, ed) for ed, data in original.items()}
    with TemporaryDirectory() as tmp:
        project = Path(tmp) / "editor"
        migrar.export(project, final)
        with ZipFile(source / migrar.ARCHIVE.name) as before:
            changes = {name for scale in COAST for name in atlas.atlas_files(scale)
                       if before.read(name) != (project / name).read_bytes()}
        migrar.save_pair(output, original, final, changes, project)
    preview = atlas.chart(final["Normal"])
    (output / "atlas.png").write_bytes(preview)
    manifest = output / "montagem/manifest.json"
    meta = json.loads(manifest.read_bytes())
    meta["atlas_sha256"] = sha256(preview).hexdigest()
    manifest.write_text(json.dumps(meta, indent=2) + "\n")


if __name__ == "__main__":
    build(*map(Path, sys.argv[1:]))
