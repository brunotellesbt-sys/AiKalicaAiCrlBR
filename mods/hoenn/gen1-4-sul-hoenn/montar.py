"""Conexões de Surf, recifes e projeções de câmera no sul de Hoenn."""

from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from struct import iter_unpack, pack, pack_into, unpack_from
import subprocess, sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT / "tools" / name) for name in ("porymap", "hoenn")]
from campanha import Campaign, pointer
import atlas_journey as atlas

common = run_path(str(HERE.parent / "gen1-4-sem-bases/montar.py"))
BASE = HERE.parent / "gen1-4-pesca/manifest.json"
R128, R130, R131, CITY, TURN = (0, 43), (0, 45), (0, 46), (0, 8), (94, 49)
LOWER = ((95, 96), (94, 56), (94, 57), (94, 58))
R126, R89, BEND = (0, 41), (93, 82), (94, 59)
REEF, SEA = 0x15F9, 0x1170
ROM = 0x8000000
CODE = 0x51FD40
ACTORS = 0x154C900


def install(data, edition):
    return common["transform"](data, edition, False, HERE)


def parent(data, edition):
    return common["transform"](data, edition, True, HERE)


def assemble():
    with TemporaryDirectory() as tmp:
        subprocess.run(
            ["arm-none-eabi-as", HERE / "retomar.s", "-o", "ret.o"], cwd=tmp, check=True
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


def remove_links(buf, game, key, others):
    src = game.data
    header = game.headers[key]
    table = pointer(src, header + 12)
    (size,) = unpack_from("<I", src, table)
    rows = pointer(src, table + 4)
    links = [src[p : p + 12] for p in range(rows, rows + 12 * size, 12)]
    dest = {tuple(link[8:10]) for link in links}
    assert others <= dest
    keep = [link for link in links if tuple(link[8:10]) not in others]
    if not keep:
        pack_into("<I", buf, header + 12, 0)
    else:
        pack_into("<I", buf, table, len(keep))
        buf[rows : rows + 12 * size] = b"".join(keep).ljust(size * 12, b"\0")


def connect_126(buf, game):
    # Manter a saída sul para 93.97 e toda a divisa leste com a 127.
    pos = 0x154CB00
    for src, dst, direction, offset in [(R126, R89, 1, 60), (R89, R126, 2, -60)]:
        table = pointer(buf, game.headers[src] + 12)
        (n,) = unpack_from("<I", buf, table)
        start = pointer(buf, table + 4)
        rows = buf[start : start + n * 12] + pack("<IiBBxx", direction, offset, *dst)
        assert pos + len(rows) <= 0x154CD00 and not any(buf[pos : pos + len(rows)])
        buf[pos : pos + len(rows)] = rows
        pack_into("<II", buf, table, n + 1, ROM + pos)
        pos += len(rows)


def move_swimmers(buf, game):
    # Mover o registro inteiro, inclusive a equipe e a flag de vitória
    # consultada pelo script original. Preservar os IDs dos demais objetos.
    pos = ACTORS
    for old, new, x, y in [((94, 56), R131, 39, 28), ((94, 58), R130, 17, 26)]:
        a, b = [pointer(buf, game.headers[k] + 4) for k in (old, new)]
        assert buf[a] == 1 and buf[b] < 15
        at = pointer(buf, a + 4)
        actor = bytearray(buf[at : at + 24])
        assert actor[0] == 1 and actor[8] == 1
        actor[0] = buf[b] + 1
        pack_into("<HH", actor, 4, x, y)
        start = pointer(buf, b + 4)
        rows = buf[start : start + buf[b] * 24] + actor
        assert pos + len(rows) <= 0x154CD00 and not any(buf[pos : pos + len(rows)])
        buf[pos : pos + len(rows)] = rows
        pack_into("<I", buf, b + 4, ROM + pos)
        buf[b] += 1
        buf[a] = 0
        pack_into("<I", buf, a + 4, 0)
        pos += len(rows)


def chart(buf):
    for z in (1, 2):
        pixels = atlas.read(buf, z)
        for left, right, y in [
            (96 * z, 118 * z, 99),
            (129 * z, 133 if z == 1 else 265, 96),
        ]:
            for j in range(y * z, (y + 1) * z):
                i = 224 * z * j
                assert pixels[i + left : i + right] == bytes([2]) * (right - left)
                pixels[i + left : i + right] = bytes([1]) * (right - left)
        # Preservar o caminho superior de Pacifidlog à 130. Passar
        # atrás do ícone do Sky Pillar. Completar somente as duas lacunas
        # no mar, na costa de Sootopolis e logo abaixo de Mirage Island.
        for x0, x1, y in [(117, 118, 89), (115, 117, 98)]:
            for j in range(y * z, (y + 1) * z):
                i = 224 * z * j + x0 * z
                width = (x1 - x0) * z
                assert pixels[i : i + width] == (
                    bytes([3] + [1] * (z - 1)) if y == 89 else bytes([1]) * width
                )
                pixels[i : i + width] = bytes([2]) * width
        for j in range(98 * z, 99 * z):
            for x in range(99 * z, 114 * z):
                i = j * 224 * z + x
                if pixels[i] == 1:
                    pixels[i] = 2
        atlas.encode(buf, pixels, z)
    # Os slots antigos ficam reservados para saves. Tirar a identificação
    # "Route 42" da seleção por proximidade e da faixa de entrada.
    points = 0x4E24C8
    chunks = pointer(buf, 0x150060)
    for i, k in enumerate(LOWER):
        pos = points + (1038 + i) * 12
        group, n = k
        assert unpack_from("<H", buf, pos)[0] == group * 256 + n
        donor = points + (46 if i < 3 else 45) * 12
        buf[pos + 2 : pos + 12] = buf[donor + 2 : donor + 12]
        idx = 0x523280 + 128 * (group - 90) + n
        assert buf[idx] == 42
        buf[idx] = 0
        chunk = chunks + (455 + i) * 8
        assert unpack_from("<H", buf, chunk)[0] == group * 256 + n
        buf[chunk + 6 : chunk + 8] = bytes(2)
    # A curva curta pertence à 91.
    pos = points + 1042 * 12
    assert unpack_from("<H", buf, pos)[0] == 0x5E3B
    buf[pos + 2 : pos + 12] = buf[points + 1032 * 12 + 2 : points + 1033 * 12]
    buf[pos + 4 : pos + 6] = bytes([115, 98])
    idx = 0x523280 + 128 * 4 + 59
    assert buf[idx] == 42
    buf[idx] = 91
    # O GPS do #332 usava x=129..132 no ramal leste.
    assert buf[0x51ABD2:0x51ABDA] == bytes.fromhex("c908054840187047")
    buf[0x51ABD2:0x51ABDA] = bytes.fromhex("6020000280307047")


def prepare(src, compiled):
    game = Campaign(src)
    buf = bytearray(src)
    for k, neighbours in [
        (R131, {LOWER[0]}),
        (BEND, {LOWER[-1]}),
        (R128, {CITY}),
        (CITY, {R128}),
    ]:
        remove_links(buf, game, k, neighbours)
    for k in LOWER:
        pack_into("<I", buf, game.headers[k] + 12, 0)
    move_swimmers(buf, game)
    connect_126(buf, game)
    # A conversão FRLG do corredor foi mantida em quatro projeções no #351.
    # Só preservar a borda de Kanto em 94.51, a oeste da sala larga.
    for a, old, end in [(0x1FEEF78, 57, 56), (0x1FEEF80, 59, 58), (0x1FEEFB8, 67, 65)]:
        assert unpack_from("<H", buf, a + 6)[0] == old
        pack_into("<H", buf, a + 6, end)
    # A nova borda fica dentro da grade. Não desenhar outra em y=40.
    s = 0x479B00
    (count,) = unpack_from("<I", src, s)
    old = set(unpack_from(f"<{count}I", src, s + 4))
    drop = {(45 << 16) | ((x + 7) << 8) | 47 for x in range(-7, 11)}
    assert drop <= old
    # A câmera da 91 perde o canto da 130, um mapa além de J1580.
    # Projetar os sete recifes de x=36..42, y=39 na margem.
    corner = {(0x5E31 << 16) | ((x + 7) << 8) | (8 + 7) for x in range(-7, 0)}
    new = sorted((old - drop) | corner)
    assert len(new) <= count
    pack_into(f"<{count + 1}I", buf, s, len(new), *new, *([0] * (count - len(new))))
    # O adaptador usa o layout, banco de origem e dimensão do banco de destino.
    for key, layout, bank, frlg in [
        (BEND, 0x14D73A0, 0x10B9050, 0),
        (TURN, 0x14D61F0, 0x10B8960, 1),
    ]:
        assert game.layouts[game.lids[key]] == layout
        assert pointer(buf, layout + 16) == bank and buf[layout + 24] == frlg
    code, names = compiled
    assert CODE + len(code) <= 0x51FF80 and not any(buf[CODE : CODE + len(code)])
    buf[CODE : CODE + len(code)] = code
    for site, prev, key in [
        (0x1A6F50, 0x51AAA0, "graphics"),
        (0x46E010, 0x51ABA8, "gps"),
        (0x1A7FE2, 0x4E6F64, "resume"),
        (0x151786, 0x47A400, "water"),
    ]:
        assert buf[site : site + 4] == common["call"](prev, site)
        buf[site : site + 4] = common["call"](names[key], site)
    chart(buf)
    return bytes(buf)


def plan(game, k):
    lid = game.lids[k]
    assert list(game.lids.values()).count(lid) == 1
    desc, raw, *_ = game.layout(lid)
    w, h = desc["width"], desc["height"]
    rows = []
    for i, (old,) in enumerate(iter_unpack("<H", raw)):
        y, x = divmod(i, w)
        new = old
        if k in LOWER:
            assert old in (SEA, REEF)
            new = SEA
        elif k == BEND:
            assert old in (SEA, REEF)
            new = REEF if x == 15 or (x > 15 and y == 6) else SEA
        elif k == R126 and 60 <= x <= 67 and y >= 78:
            assert old == (REEF if y == 78 else 0x1570)
            new = SEA if 61 <= x <= 66 else REEF
        elif k == R89 and x <= 6:
            if x == 0:
                new = REEF
            elif y == 0:
                new = SEA
        elif k in (R130, R131) and y == 39 and old == SEA:
            new = SEA if k == R130 and 27 <= x <= 32 else REEF
        elif (k == R128 and x == 119 or k == CITY and x == 0) and old == SEA:
            new = REEF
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
            raise ValueError("Base esperada: #355")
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
        for k in (R128, CITY, R131, R130, BEND, R126, R89, *LOWER):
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
