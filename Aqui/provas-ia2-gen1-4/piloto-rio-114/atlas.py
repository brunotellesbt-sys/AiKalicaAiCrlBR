"""Confronte os 3 × 64 centros do marcador no mGBA com a arte e a malha de 95.67."""

import argparse
import json
import struct
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile

from ensaio import BASE_SHA, HERE, PILOT, ROOT, digest

# ensaio inclui os módulos da campanha e do Atlas no caminho de importação.
# isort: split
from atlas_surf_geometry import rasterize
from atlas_surf_runtime import _chunks, _tables
from atlas_surf_truth import ROUTE_INDEX, decode_atlas, reference_blue_pixels
from build_gen1_4_good_rod import pointer
from PIL import Image


def read(rom):
    # Endereços e tamanhos da arte da campanha lunar, idêntica no piloto.
    fields = [
        ("sWorldTiles", 0x915CB8, 9344, "B"),
        ("sWorldTilemap", 0x9EA918, 2048, "H"),
        ("sWorldPalette", 0x9048B4, 32, "H"),
        ("sWorldDetailPixels", 0x9098B4, 50176, "B"),
    ]
    header = []
    raw = {}
    for k, p, size, fmt in fields:
        raw[k] = rom[p : p + size]
        values = ",".join(str(n) for (n,) in struct.iter_unpack("<" + fmt, raw[k]))
        header.append(k + "[] = {" + values + "}")
    truth = decode_atlas("\n".join(header))
    public = ROOT / "mods/hoenn/gen1-4-lavender-lunar/mapa.png"
    assert truth.blue_pixels == reference_blue_pixels(public)
    return truth, raw["sWorldDetailPixels"]


def spatial(rom):
    # Sem escrita na ROM. Compara os valores compilados e calcula em memória
    # quais campos mudariam se o retângulo tivesse a largura usada no piloto.
    at = pointer(rom, 0x17B174)
    assert at == pointer(rom, 0x150060) == pointer(rom, 0x1A594C)
    src = [
        {"group": k >> 8, "number": k & 255, "origin": [x, y], "width": w, "height": h}
        for k, x, y, w, h in struct.iter_unpack("<HhhBB", rom[at : at + 533 * 8])
    ]
    (entry,) = [i for i, c in enumerate(src) if (c["group"], c["number"]) == (95, 67)]
    item = src[entry]
    assert item["origin"] == [104, 544]
    assert (item["width"], item["height"]) == (8, 32)
    old = _tables(_chunks({"scale": 8, "chunks": src}))
    rowat = pointer(rom, 0x150140)
    assert rowat == pointer(rom, 0x1A5960)
    assert all(
        struct.unpack_from("<HHH", rom, rowat + 8 * i) == row
        for i, row in enumerate(old["row_ranges"])
    )
    item["width"] = 71
    sim = _tables(_chunks({"scale": 8, "chunks": src}))
    assert [k for k in old if old[k] != sim[k]] == ["row_ranges"]
    delta = [
        (i, x, y)
        for i, (x, y) in enumerate(zip(old["row_ranges"], sim["row_ranges"]))
        if x != y
    ]
    assert delta == [(10, (258, 27, 40), (258, 27, 71))]
    assert (at + entry * 8 + 6, rowat + 8 * 10 + 4) == (0x4DFB16, 0x4E0F44)
    return item["origin"]


def inspect_banks(ed, archive):
    # Em (64,19), as colunas novas 60..70 cobrem x=48..223 da tela.
    # Comparar só as bandas acima e abaixo da água, longe do avatar.
    with Image.open(BytesIO(archive.read(f"{ed}/19/64-campo.png"))) as pic:
        assert pic.size == (240, 160)
        pixels = pic.convert("RGB").load()
        for name, first, stop in (("encosta", 0, 40), ("vegetação", 96, 144)):
            diff = [
                sum(
                    pixels[x, y] != pixels[x + offset, y]
                    for y in range(first, stop)
                    for x in range(48, 224 - offset)
                )
                for offset in (16, 32)
            ]
            print(ed, name, "pixels diferentes com deslocamento de 16 e 32 px", *diff)
            # Verificação da evidência do defeito nesta versão congelada.
            assert diff[0] > 0 and diff[1] == 0


def audit(ed, rom, archive, source):
    assert digest(rom) == BASE_SHA[ed]
    truth, zoom = read(rom)
    surf = rasterize(truth.blue_pixels)
    ox, oy = spatial(rom)
    rows = []
    for y in (17, 18, 19):
        path = f"{ed}/{y}/"
        rec = json.loads(archive.read(path + "faixa.json"))
        before = "corrigido" if y == 17 else f"linha{y}"
        assert rec["seed"] == digest(source.read(f"{before}/{ed}/mar/save-1.sav"))
        assert rec["rom"] == PILOT[ed] and len(rec["atlas"]) == 128
        assert len(rec["steps"]) == 63
        assert rec["track"][0][:4] == [95, 67, 7, y]
        assert rec["track"][-1][:4] == [95, 67, 70, y]
        assert all(
            g == 95
            and n == 67
            and 7 <= x <= 70
            and row == y
            and m == 8
            and tile >> 12 == 1
            for g, n, x, row, m, tile, _ in rec["track"]
        )
        assert [(k, rec["track"][j][2]) for k, j in rec["steps"]] == [
            ("R", x) for x in range(8, 71)
        ]
        for name, h in rec["files"].items():
            assert digest(archive.read(path + name)) == h
        for x in range(7, 71):
            assert f"{x:02d}-campo.png" in rec["files"]
            points = []
            for z in (1, 2):
                key = f"{x:02d}-atlas-{z}x"
                assert key + ".png" in rec["files"]
                group, no, a, b, u, v, scale, left, top = rec["atlas"][key]
                assert (group, no, a, b, scale) == (95, 67, x, y, z - 1)
                # O cursor cobre o fundo. Localizar primeiro o jogador na captura,
                # depois ler a cor no desenho sem a sobreposição do marcador.
                sx, sy = 8 + z * (u - left), 24 + z * (v - top)
                assert 11 <= sx < 232 and 24 <= sy < 136
                with Image.open(BytesIO(archive.read(path + key + ".png"))) as pic:
                    assert pic.size == (240, 160)
                    rgb = pic.convert("RGB")
                    assert rgb.getpixel((sx, sy)) == (0, 255, 255)
                    assert rgb.getpixel((sx - 3, sy)) == (255, 33, 33)
                points.append((u, v))
            assert points[0] == points[1]
            a, b = points[0]
            assert 0 <= a < truth.width and 0 <= b < truth.height
            ink = truth.pixel((a, b))
            # Centro do marcador a 2×. O deslocamento da janela não muda a coordenada global.
            detail = zoom[(2 * b) * truth.width + a] & 15
            rows.append(
                (x, y, a, b, ink, detail, int((x + ox, y + oy) in surf), int(x < 8))
            )
    inspect_banks(ed, archive)
    return rows


def main():
    if not __debug__:
        raise RuntimeError("Usar Python sem -O")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("roms", type=Path, nargs="?", default=ROOT / "roms")
    parser.add_argument("--provas", type=Path, default=HERE / "faixa.zip")
    parser.add_argument("--gerar", action="store_true", help="Gerar a tabela do ensaio")
    parser.add_argument(
        "--exigir-alinhamento",
        action="store_true",
        help="Reprovar se o centro sair da linha azul, da malha ou do índice",
    )
    args = parser.parse_args()
    root = args.roms
    with ZipFile(args.provas) as archive, ZipFile(HERE / "provas.zip") as source:
        assert archive.testzip() is None
        one, two = [
            audit(
                ed,
                (root / f"Pokemon-Journey-Gen1-4-{ed}.gba").read_bytes(),
                archive,
                source,
            )
            for ed in PILOT
        ]
    assert one == two and len(one) == 192
    for y in (17, 18, 19):
        subset = [row for row in one if row[1] == y]
        print(
            y,
            "fora da linha 1x e 2x",
            sum(row[4] != ROUTE_INDEX for row in subset),
            sum(row[5] != ROUTE_INDEX for row in subset),
            "fora da malha",
            sum(not row[6] for row in subset),
        )
    result = (
        "x\ty\tgps_x\tgps_y\tcor_1x\tcor_centro_2x\tna_malha\tno_indice_95_67\n"
        + "".join("\t".join(map(str, row)) + "\n" for row in one)
    )
    file = HERE / "faixa.tsv"
    if args.gerar:
        file.write_text(result)
    else:
        assert result == file.read_text()
    outside = sum(r[4] != ROUTE_INDEX or r[5] != ROUTE_INDEX for r in one)
    missing = sum(not r[6] for r in one)
    unindexed = sum(not r[7] for r in one)
    if outside or missing or unindexed:
        reason = (
            f"Reprovado em Normal e Hard. Por edição, de {len(one)} casas, "
            f"{outside} fora da linha em pelo menos um zoom, {missing} fora da malha, "
            f"{unindexed} fora do índice de 95.67."
        )
        if args.exigir_alinhamento:
            raise SystemExit(reason)
        print(reason)


if __name__ == "__main__":
    main()
