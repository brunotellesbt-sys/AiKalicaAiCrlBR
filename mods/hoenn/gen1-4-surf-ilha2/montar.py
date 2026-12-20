"""Edição localizada de Two Island e dos traços do Atlas Gen 1–4."""

import json
import sys
from hashlib import sha256
from pathlib import Path
from runpy import run_path
from struct import pack, unpack_from
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT / "tools/porymap"), str(ROOT / "tools/hoenn")]
common = run_path(str(HERE.parent / "gen1-4-sem-bases/montar.py"))
PREV = "gen1-4-agua-ilha5"
KEY = (37, 13)
LAYOUT = 633
# Apenas o bit de colisão da água. As duas alturas, a animação e os cantos permanecem.
BANK = (
    (12, 7, 0x1523),
    (13, 7, 0x1523),
    (14, 7, 0x1521),
    *((14, y, 0x1528) for y in range(8, 14)),
    (14, 14, 0x1530),
    (15, 14, 0x1524),
)
CELLS = [(x, y, t, t ^ 0x400) for x, y, t in BANK]


def install(data, edition):
    return common["transform"](data, edition, False, HERE)


def parent(data, edition):
    return common["transform"](data, edition, True, HERE)


def refresh(raw):
    # Câmera de 15 × 14 do Continue. Todas as casas estão a pelo menos sete
    # posições das divisas. Acrescentar ao registro da ilha, sem relocação.
    start, limit = 0x520000, 0x522000
    if unpack_from("<I", raw, 0x51EE24)[0] != 0x8000000 + start:
        raise ValueError("Leitor da janela mudou")
    (n,) = unpack_from("<H", raw, start)
    pairs = [unpack_from("<HH", raw, start + 2 + 4 * i) for i in range(n)]
    pos = start + 2 + 4 * n
    records = bytearray()
    found = 0
    while pos + 2 <= limit and raw[pos : pos + 2] != b"\xff\xff":
        g, m, size = unpack_from("<BBH", raw, pos)
        stream = bytearray(raw[pos + 4 : pos + 4 + size * 3])
        pos += 4 + size * 3 + size % 2
        if (g, m) == KEY:
            found += 1
            for x, y, a, b in CELLS:
                if (a, b) not in pairs:
                    pairs.append((a, b))
                stream.extend((x + 7, y + 7, pairs.index((a, b))))
        records += (
            pack("<BBH", g, m, len(stream) // 3) + stream + bytes(len(stream) % 2)
        )
    table = (
        pack("<H", len(pairs))
        + b"".join(pack("<HH", *p) for p in pairs)
        + records
        + b"\xff\xff"
    )
    if (
        found != 1
        or start + len(table) > limit
        or any(raw[pos + 2 : start + len(table)])
    ):
        raise ValueError("Tabela de câmera incompatível com a Ilha 2")
    return raw[:start] + table + raw[start + len(table) :]


def draw(raw):
    from atlas_journey import encode, read

    out = bytearray(raw)
    for scale in (1, 2):
        pixels = read(raw, scale)
        # A Rota 97 sai de (65,47) para (64,48). Completar a quina
        # pelo lado do oceano. Em Kindle, unir as praias sem cobrir terra.
        for x, y in ((64, 47), (138, 27), (138, 28), (138, 29)):
            for i in range(scale):
                for j in range(scale):
                    pos = (scale * y + j) * 224 * scale + scale * x + i
                    # No zoom a areia da praia de Mt. Ember ocupa a meia linha superior.
                    if scale == 2 and (x, y, j) == (138, 27, 0):
                        if pixels[pos] != 12:
                            raise ValueError("Praia de Mt. Ember divergente")
                        continue
                    if pixels[pos] != 1:
                        raise ValueError("A geometria do mar mudou")
                    pixels[pos] = 2
        encode(out, pixels, scale)
    return bytes(out)


def build(base, out):
    import migrar
    from aplicar_edicoes import patch
    from atlas_journey import export_atlas
    from projeto import write

    source = migrar.pair(base)
    ref = json.loads((HERE.parent / PREV / "manifest.json").read_bytes())
    if any(
        sha256(raw).hexdigest() != ref[ed]["rom_sha256"] for ed, raw in source.items()
    ):
        raise ValueError("Par de origem incorreto")
    game, _ = migrar.common(source)
    if game.lids[KEY] != LAYOUT:
        raise ValueError("Layout de Two Island diferente")
    with TemporaryDirectory() as tmp:
        editor, after = [Path(tmp) / p for p in ("editor", "depois")]
        migrar.export(editor, source)
        migrar.check_archive(editor, base / "Journey-Gen1-4.zip")
        common["edit"](editor, LAYOUT, game.names[KEY], CELLS)
        export_atlas(editor, {ed: draw(r) for ed, r in source.items()}, write)
        from atlas_journey import atlas_files

        paths = {"data/layouts/J633/map.bin"} | atlas_files(1) | atlas_files(2)
        final = {}
        for ed, raw in source.items():
            final[ed] = refresh(patch(raw, editor, paths))
        migrar.export(after, final)
        if diff := migrar.differences(after, editor):
            raise ValueError(f"Releitura divergente {diff}")
        from zipfile import ZipFile

        with ZipFile(base / "Journey-Gen1-4.zip") as z:
            changes = {
                p
                for p in z.namelist()
                if not migrar.equivalent(p, z.read(p), (after / p).read_bytes())
            }
        if changes != {
            "data/layouts/J633/map.bin",
            "graphics/journey/atlas1.png",
            "graphics/journey/atlas2.png",
        }:
            raise ValueError(changes)
        migrar.save_pair(out, source, final, changes, after)
        export_chart(out / "montagem", final)


def export_chart(folder, final):
    from atlas_journey import chart
    from projeto import write

    picture = chart(final["Normal"])
    if picture != chart(final["Hard"]):
        raise ValueError("Os Atlas não coincidem")
    manifest = json.loads((folder / "manifest.json").read_bytes())
    for ed, raw in final.items():
        if sha256(raw).hexdigest() != manifest[ed]["rom_sha256"]:
            raise ValueError("A edição não corresponde à montagem")
    manifest["atlas_sha256"] = sha256(picture).hexdigest()
    write(folder, "atlas.png", picture)
    write(folder, "manifest.json", manifest)


if __name__ == "__main__":
    build(*map(Path, sys.argv[1:]))
