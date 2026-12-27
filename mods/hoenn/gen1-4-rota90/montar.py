"""Alinhar o Surf e o Atlas entre a Rota 90 e a Artisan Cave."""

from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from struct import iter_unpack, pack_into, unpack_from
import subprocess, sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT / "tools" / name) for name in ("porymap", "hoenn")]
from campanha import Campaign, pointer
import atlas_journey as atlas

common = run_path(str(HERE.parent / "gen1-4-sem-bases/montar.py"))
BASE = HERE.parent / "gen1-4-sul-hoenn/manifest.json"
R129, JUNCTION, TEE, ELBOW = (0, 44), (94, 25), (94, 49), (94, 62)
REEF, SEA = 0x15F9, 0x1170
ROM = 0x8000000
CODE = 0x4EBD00


def install(data, edition):
    return common["transform"](data, edition, False, HERE)


def parent(data, edition):
    return common["transform"](data, edition, True, HERE)


def assemble():
    with TemporaryDirectory() as tmp:
        subprocess.run(
            ["arm-none-eabi-as", HERE / "rumo.s", "-o", "ret.o"], cwd=tmp, check=True
        )
        subprocess.run(
            [
                "arm-none-eabi-objcopy",
                "-O",
                "binary",
                "-j",
                ".text",
                "ret.o",
                "ret.bin",
            ],
            cwd=tmp,
            check=True,
        )
        sym = subprocess.check_output(
            ["arm-none-eabi-nm", "-g", "ret.o"], cwd=tmp, text=True
        )
        return (Path(tmp) / "ret.bin").read_bytes(), {
            k: CODE + int(v, 16)
            for v, t, k in (row.split() for row in sym.splitlines())
            if t == "T"
        }


def chart(buf):
    # Um destino de viagem na ilha oeste e uma única boca de caverna
    # ao final da 91. A marca da Frontier não encobre a linha de Surf.
    for z, art in [
        (
            1,
            [
                ".....+..",
                ".....+..",
                "mmm..+..",
                "mgm..+..",
                "mmmafff.",
                "aabffmff",
                ".aafmmmf",
            ],
        ),
        (
            2,
            [
                "..........++....",
                "..........++....",
                "..........++....",
                "..........++....",
                "mmmmmm....++....",
                "mmmmmm....++....",
                "mmggmm....++....",
                "mmggmm....++....",
                "mmmmmm..ffffff..",
                "mmmmmm.ffhhffff.",
                "aaaabbffffmmffff",
                "aabbbbfffmmmmfff",
                ".aabbaffmmmmmmff",
                "..aaaaffmmmmmmff",
            ],
        ),
    ]:
        pixels = atlas.read(buf, z)
        # A ligação física 130 -> 129 -> saída oeste superior já existe.
        for y in range(96 * z, 97 * z):
            start = 224 * z * y + 119 * z
            assert pixels[start : start + 9 * z] == bytes([1]) * (9 * z)
            pixels[start : start + 9 * z] = bytes([2]) * (9 * z)
        for y, line in enumerate(art, 101 * z):
            start = y * 224 * z + 114 * z
            assert len(line) == 8 * z
            pixels[start : start + 8 * z] = bytes(
                " .+abcdefghijklm".index(s) for s in line
            )
        atlas.encode(buf, pixels, z)
    # Corrigir a busca do cursor, além do desenho. Os dois mapas de
    # Artisan já compartilham o ponto (119,105).
    for i, key, old, new in [
        (44, 44, (128, 98), (124, 96)),
        (56, 0x1A04, (117, 104), (115, 104)),
        (1008, 0x5E19, (128, 97), (128, 98)),
        (1070, 0x5E58, (120, 105), (119, 104)),
    ]:
        p = 0x4E24C8 + 12 * i
        assert unpack_from("<H", buf, p)[0] == key and buf[p + 4 : p + 6] == bytes(old)
        buf[p + 4 : p + 6] = bytes(new)


def connections(buf, game):
    # A 129 perde a saída para o cotovelo, e a 90 ganha exatamente
    # uma conexão. Manter os cabeçalhos e atualizar os dois sentidos.
    def table(k):
        pos = pointer(buf, game.headers[k] + 12)
        n = unpack_from("<I", buf, pos)[0]
        rows = pointer(buf, pos + 4)
        return pos, rows, [unpack_from("<IiBB", buf, rows + 12 * i) for i in range(n)]

    p, a, large = table(R129)
    q, b, small = table(JUNCTION)
    assert len(large) == 5 and len(small) == 3 and b == q + 8 and a == p + 8
    large.remove((1, 47, *ELBOW))
    small.append((1, 0, *ELBOW))
    # Relocar somente a tabela da 90. A lista da 129 pode encolher no lugar.
    dest = 0x154CD00
    assert not any(buf[dest : dest + 48])
    for header, loc, links in [(p, a, large), (q, dest, small)]:
        pack_into("<II", buf, header, len(links), ROM + loc)
        for i, row in enumerate(links):
            pack_into("<IiBBxx", buf, loc + 12 * i, *row)
    for k, old, new in [
        (ELBOW, (2, -47, *R129), (2, 0, *JUNCTION)),
        (TEE, (3, 9, 94, 59), (3, 1, 94, 59)),
        ((94, 59), (4, -9, *TEE), (4, -1, *TEE)),
    ]:
        _, loc, rows = table(k)
        pack_into("<IiBBxx", buf, loc + 12 * rows.index(old), *new)


def camera(buf):
    # J1583 não recebe mais a orla da 129. Projetar os recifes da
    # saída inferior da 90 à esquerda e os da 93 à direita.
    pos = 0x479B00
    n = unpack_from("<I", buf, pos)[0]
    points = set(unpack_from(f"<{n}I", buf, pos + 4))
    # Mover a projeção da borda norte da 91 junto com o corredor.
    for x in range(7):
        key = (0x5E31 << 16) | (x << 8)
        points.remove(key + 15)
        points.add(key + 7)
    for x in (*range(-7, 0), *range(8, 15)):
        key = (0x5E3E << 16) | ((x + 7) << 8)
        points.remove(key + 7)
        if x >= 8:
            points.add(key + 9)
    assert len(points) == n - 7
    pack_into(f"<{n + 1}I", buf, pos, len(points), *sorted(points), *([0] * 7))


def prepare(src, compiled):
    game = Campaign(src)
    buf = bytearray(src)
    # A câmera física consulta uma grade global em faixas de 32 casas.
    # Terminar a junção em 797, imediatamente antes do cotovelo em 798.
    chunks = pointer(src, 0x150060)
    assert chunks == pointer(src, 0x1A594C) == pointer(src, 0x17B174)
    for i, old, new in [
        (425, (0x5E19, 1024, 769, 8, 23), (0x5E19, 1024, 769, 8, 29)),
        (459, (0x5E3B, 896, 793, 32, 7), (0x5E3B, 896, 785, 32, 7)),
    ]:
        off = chunks + 8 * i
        assert unpack_from("<HHHBB", src, off) == old
        assert (
            old[2] // 32 == new[2] // 32
            and (old[2] + old[4] - 1) // 32 == (new[2] + new[4] - 1) // 32
        )
        pack_into("<HHHBB", buf, off, *new)
    layout = game.layouts[game.lids[JUNCTION]]
    assert pointer(src, layout + 12) == 0x122BE00 and unpack_from(
        "<II", src, layout
    ) == (8, 23)
    assert not any(src[0x122BF70:0x122BFD0])
    pack_into("<I", buf, layout + 4, 29)
    # Estender o fundo com o recife existente. O editor abre as seis faixas.
    buf[0x122BF70:0x122BFD0] = src[0x122BF60:0x122BF70] * 6
    connections(buf, game)
    camera(buf)
    chart(buf)
    code, names = compiled
    assert CODE + len(code) <= 0x4EC180 and not any(buf[CODE : CODE + len(code)])
    buf[CODE : CODE + len(code)] = code
    for site, prev, key in [
        (0x1A6F50, 0x51FEA0, "graphics"),
        (0x46E010, 0x51FE50, "gps"),
        (0x1A7FE2, 0x51FD40, "resume"),
    ]:
        assert buf[site : site + 4] == common["call"](prev, site)
        buf[site : site + 4] = common["call"](names[key], site)
    return bytes(buf)


def plan(game, k):
    lid = game.lids[k]
    assert list(game.lids.values()).count(lid) == 1
    desc, raw, *_ = game.layout(lid)
    rows = []
    for i, (old,) in enumerate(iter_unpack("<H", raw)):
        y, x = divmod(i, desc["width"])
        new = old
        if k == R129 and y == 39 and 40 <= x <= 63:
            assert old == SEA
            new = REEF
        elif k == JUNCTION and y >= 22 and 1 <= x <= 6:
            assert old == REEF
            new = SEA
        elif k == TEE:
            assert old in (0x112B, 0x1643)
            wall = y == 0 or (y == 7 and not 25 <= x <= 30) or (y > 7 and x in (24, 31))
            new = 0x1643 if wall else 0x112B
        if old != new:
            rows.append((x, y, old, new))
    return rows


def build(base, out):
    import migrar
    from aplicar_edicoes import patch

    originals = migrar.pair(base)
    compiled = assemble()
    reference = json.loads(BASE.read_bytes())
    for edition, raw in originals.items():
        if sha256(raw).hexdigest() != reference[edition]["rom_sha256"]:
            raise ValueError("Base esperada: #356")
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
        for k in (R129, JUNCTION, TEE):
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
    (out / "grade.tsv").write_text("".join(report))
    preview = atlas.chart(final["Normal"])
    (out / "atlas.png").write_bytes(preview)
    manifest = out / "montagem/manifest.json"
    meta = json.loads(manifest.read_bytes())
    meta["atlas_sha256"] = sha256(preview).hexdigest()
    manifest.write_text(json.dumps(meta, indent=2) + "\n")


if __name__ == "__main__":
    build(*map(Path, sys.argv[1:]))
