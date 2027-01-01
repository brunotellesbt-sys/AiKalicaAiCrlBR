"""Restaurar as travessias do aviso #403 nas duas edições."""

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
BASE = HERE.parent / "gen1-4-mansao/manifest.json"
R129, JUNCTION, ELBOW = (0, 44), (94, 25), (94, 62)
REEF, SEA = 0x15F9, 0x1170
ROM = 0x8000000
CODE = 0x4EFEE0


def install(data, edition):
    return common["transform"](data, edition, False, HERE)


def parent(data, edition):
    return common["transform"](data, edition, True, HERE)


def assemble():
    with TemporaryDirectory() as tmp:
        subprocess.run(
            ["arm-none-eabi-as", HERE / "passagens.s", "-o", "ret.o"],
            cwd=tmp,
            check=True,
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


CITY, SCENE, SOUTH = (37, 5), (94, 27), (94, 74)
GRID, LINKS = 0x126A000, 0x4EFE80


def chart(buf):
    for z in (1, 2):
        pixels = atlas.read(buf, z)
        for y in range(96 * z, 97 * z):
            start = 224 * z * y + 119 * z
            assert pixels[start : start + 9 * z] == bytes([1]) * (9 * z)
            pixels[start : start + 9 * z] = bytes([2]) * (9 * z)
        atlas.encode(buf, pixels, z)
    p = 0x4E24C8 + 12 * 44
    assert unpack_from("<HHBB", buf, p) == (44, 44, 128, 96)
    buf[p + 4] = 124


def spatial(buf):
    from atlas_surf_runtime import _tables
    from struct import pack

    # A 94.27 termina no recife da linha 20. Retirar quatro linhas de
    # fundo, integralmente fora dele, para acomodar o braço oeste da curva.
    tables = (0x6F8E10, 0x9ED8D4, 0xAA7DC4, 0x4DF478)

    def chunks():
        p = tables[0]
        return [
            dict(group=k >> 8, number=k & 255, index=i, x=x, y=y, width=w, height=h)
            for i, (k, x, y, w, h) in enumerate(
                iter_unpack("<HhhBB", buf[p : p + 532 * 8])
            )
        ]

    original = _tables(chunks())
    for p in tables:
        for idx, old, new in [
            (427, (0x5E1B, 995, 774, 28, 28), (0x5E1B, 995, 774, 28, 24)),
            (462, (0x5E3E, 1024, 798, 8, 8), (0x5E3E, 991, 798, 41, 8)),
        ]:
            off = p + 8 * idx
            assert unpack_from("<HhhBB", buf, off) == old
            pack_into("<HhhBB", buf, off, *new)
    new = chunks()
    for a in (new[427], new[462]):
        for b in new:
            if (
                a != b
                and max(a["x"], b["x"]) < min(a["x"] + a["width"], b["x"] + b["width"])
                and max(a["y"], b["y"])
                < min(a["y"] + a["height"], b["y"] + b["height"])
            ):
                raise ValueError((a, b))
    adjusted = _tables(new)

    def blob(t):
        ids = t["row_chunks"]
        return pack("<644H", *(ids + [0] * (644 - len(ids)))) + b"".join(
            pack("<HHHxx", *row) for row in t["row_ranges"]
        )

    for p in (0x6F83AC, 0xAA7360):
        assert buf[p : p + len(blob(original))] == blob(original)
        buf[p : p + len(blob(adjusted))] = blob(adjusted)


def links(buf, game):
    def change(key, replace, add=(), location=None):
        p = pointer(buf, game.headers[key] + 12)
        n = unpack_from("<I", buf, p)[0]
        q = pointer(buf, p + 4)
        rows = [unpack_from("<IiBBxx", buf, q + i * 12) for i in range(n)]
        for old, new in replace:
            rows[rows.index(old)] = new
        if location:
            q = location
        rows.extend(add)
        # Na borda norte, procurar as duas conexões em ordem de coluna.
        if key == ELBOW:
            rows[-2:] = rows[-2:][::-1]
        pack_into("<II", buf, p, len(rows), ROM + q)
        for i, row in enumerate(rows):
            pack_into("<IiBBxx", buf, q + 12 * i, *row)

    # Só a 129 tem duas vagas originais. As outras listas crescem na reserva.
    change(R129, [], [(1, 47, *ELBOW), (4, 24, *JUNCTION)])
    change(JUNCTION, [((1, 0, *ELBOW), (1, -33, *ELBOW))], [(3, -24, *R129)], LINKS)
    change(
        ELBOW,
        [((2, 0, *JUNCTION), (2, 33, *JUNCTION)), ((1, 0, *SOUTH), (1, 33, *SOUTH))],
        [(2, -47, *R129)],
        LINKS + 48,
    )
    change(SOUTH, [((2, 0, *ELBOW), (2, -33, *ELBOW))])


def prepare(src, compiled):
    game = Campaign(src)
    buf = bytearray(src)
    assert not any(src[LINKS:0x4F0000]) and not any(src[GRID : GRID + 656])
    code, names = compiled
    assert CODE + len(code) <= 0x4F0000
    buf[CODE : CODE + len(code)] = code
    site = 0x46E010
    assert buf[site : site + 4] == common["call"](0x4EBD00, site)
    buf[site : site + 4] = common["call"](names["gps"], site)
    assert unpack_from("<I", buf, 0x4EBF6C)[0] == 0x084EBD89
    pack_into("<I", buf, 0x4EBF6C, ROM + names["resume"] + 1)
    # A borda do #282 terminava em x=20. A parte de x=12 a 20
    # agora pertence à ligação com a Rota 6.
    assert buf[0x4E6D60:0x4E6D62] == bytes.fromhex("142b")
    buf[0x4E6D60] = 11
    # No fim da migração de Vermilion (#282), renovar a janela inteira
    # em 0x4E6D16. A cópia parcial restaurava as colisões do #308 no cais
    # e deixava faixas zeradas quando outra rotina já limpara a câmera.
    assert buf[0x4E6D54:0x4E6D56] == bytes.fromhex("6449")
    buf[0x4E6D54:0x4E6D56] = bytes.fromhex("dfe7")
    # No #308 a linha 33 tornara toda a água do cais inacessível.
    # Consultar a colisão real antes de retirar alguém dali no Continue.
    assert buf[0x51ED88:0x51ED8C] == bytes.fromhex("6288212a")
    buf[0x51ED88:0x51ED8C] = run_path(str(HERE.parent / "gen1-4-repel/montar.py"))[
        "call"
    ](0x51ED88, names["pier"])
    # O recife da vizinha leste acompanha a nova largura de Coast21.
    table = 0x479B00
    n = unpack_from("<I", buf, table)[0]
    points = set(unpack_from(f"<{n}I", buf, table + 4))
    for x in range(8, 15):
        key = (0x5E3E << 16) | ((x + 7) << 8) | 9
        points.remove(key)
        points.add(key + (33 << 8))
    assert len(points) == n
    pack_into(f"<{n}I", buf, table + 4, *sorted(points))
    chart(buf)
    spatial(buf)
    links(buf, game)
    scene = game.layouts[game.lids[SCENE]]
    assert game.layout(game.lids[SCENE])[1][24 * 56 :] == b"\x70\x11" * 112
    pack_into("<I", buf, scene + 4, 24)
    elbow = game.layouts[game.lids[ELBOW]]
    assert unpack_from("<II", buf, elbow) == (8, 8)
    pack_into("<I", buf, elbow, 41)
    pack_into("<I", buf, elbow + 12, ROM + GRID)
    for y, row in enumerate(iter_unpack("<8H", game.layout(game.lids[ELBOW])[1])):
        pack_into("<41H", buf, GRID + 82 * y, *([SEA] * 33), *row)
    return bytes(buf)


def plan(game, k):
    desc, raw, *_ = game.layout(game.lids[k])
    rows = []
    for i, (old,) in enumerate(iter_unpack("<H", raw)):
        y, x = divmod(i, desc["width"])
        new = old
        if k == CITY:
            if y == 0 and 12 <= x <= 20:
                new = 0x112C if x == 20 else 0x112B
            if y == 0 and x == 0:
                new = 0x1643
            if y >= 33 and (x < 20 or x > 26 or y >= 36):
                # A linha dobra ao sul sem fechar as duas entradas do porto.
                # Canto escalonado no contorno, com água limpa do lado externo.
                side = min(x, 47 - x)
                edge = {33: 0, 34: 0, 35: 1, 36: 1, 37: 2, 38: 2, 39: 3}[y]
                if side < edge:
                    new = 0x152B
                elif side == edge or y == 39:
                    new = 0x1643
                elif y == 36 and 22 <= x <= 24:
                    new = 0x5C8 + x - 22
                elif y == 33 and x in (19, 27):
                    new = 0x1643
                else:
                    new = 0x112B
        elif k == R129:
            if (x == 79 and 31 <= y <= 36) or (y == 39 and 48 <= x <= 78):
                assert old == REEF
                new = SEA
        elif k == JUNCTION:
            if x == 0 and 7 <= y <= 12:
                assert old == REEF
                new = SEA
        elif k == ELBOW and x <= 33:
            wall = x == 0 or (y == 7 and x < 33)
            new = REEF if wall else SEA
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
            raise ValueError("Base esperada: #402")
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
        for k in (CITY, R129, JUNCTION, ELBOW):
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
