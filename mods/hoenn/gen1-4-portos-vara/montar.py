"""Montagem sobre a Normal e a Hard do #292."""
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from struct import pack, pack_into, unpack_from
import zlib
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def transform(source, edition, inverse):
    info = json.loads((HERE / "manifest.json").read_bytes())[edition]
    name = edition + ("-volta" if inverse else "")
    patch = (HERE / (name + ".bps")).read_bytes()
    src, dst = ("rom", "parent") if inverse else ("parent", "rom")
    for data, key in [(source, src), (patch, name)]:
        if sha256(data).hexdigest() != info[key + "_sha256"]:
            raise ValueError(f"Origem divergente em {edition}, {key}")
    out = run_path(str(ROOT / "tools/unova/bps.py"))["apply"](patch, source)
    if sha256(out).hexdigest() != info[dst + "_sha256"]:
        raise ValueError(f"Resultado divergente em {edition}")
    return out


def install(data, edition):
    return transform(data, edition, False)


def parent(data, edition):
    return transform(data, edition, True)


def repel(rom):
    # IsWildLevelAllowedByRepel já separou iscas (bit 15) e contador zero.
    # No caso ativo, saltar direto para movs r0,#0, antes de ler a equipe.
    if rom[0x24bc06:0x24bc0e] != bytes.fromhex('40 04 0e d0 96 23 0e 4d'):
        raise ValueError("Rotina de repelente desconhecida")
    pack_into("<H", rom, 0x24bc0a, 0xe00b)
    for item, steps in enumerate((100, 200, 250), 114):
        row = 0x89379c + item*48
        desc = unpack_from("<I", rom, row+12)[0] - 0x08000000
        assert rom[row+29] == steps
        end = rom.index(255, desc)
        # “Repels weak wild” → “Repels all wild”. Preserva passos e quebras.
        old = bytes.fromhex("eb d9 d5 df")
        assert rom[desc+7:desc+11] == old
        rom[desc:end] = rom[desc:end].replace(old, bytes.fromhex("d5 e0 e0")) + b"\xff"


def adjacent(edits, folder):
    combined = {}
    index = json.loads((folder / "journey/origem.json").read_bytes())["mapas"]
    names = {row[3]: ".".join(row[:2]) for row in (line.split("\t") for line in
             (ROOT / "tools/porymap/mapas.tsv").read_text().splitlines()[1:])}
    sizes = {r["id"]: (r["width"], r["height"]) for r in
             json.loads((folder / "data/layouts/layouts.json").read_bytes())["layouts"]}

    def size(key):
        return sizes["LAYOUT_J" + str(index[key][1])]
    def add(key, x, y, old, new):
        g, n = map(int, key.split("."))
        # O vizinho Kindle Road alcança y=139. Reservar 0..6 para y=-7..-1.
        combined.setdefault((n << 8) | g, bytearray()).extend(pack("<bBHH", x, y+7, old, new))

    for key, changes in edits.items():
        w, h = size(key)
        src = folder / "data/maps" / index[key][0] / "map.json"
        edges = json.loads(src.read_bytes())["connections"] or []
        for x, y, a, b in changes:
            add(key, x, y, a, b)
            for edge in edges:
                other = names[edge["map"]]
                dw, dh = size(other)
                off = edge["offset"]
                dx, dy = {"left": (-dw, off), "right": (w, off),
                          "up": (off, -dh), "down": (off, h)}[edge["direction"]]
                i, j = x-dx, y-dy
                if (0 <= i < dw and -7 <= j < dh+7) or (0 <= j < dh and -7 <= i < dw+7):
                    add(other, i, j, a, b)
    return combined


def resume(rom, changes):
    # A tabela do porto usa y+7 para incluir os vizinhos da Kindle Road.
    start, limit = 0x464600, 0x465000
    groups = {}
    p = start
    while rom[p:p+2] != b"\xff\xff":
        k, n = unpack_from("<HH", rom, p)
        assert k not in groups and p < limit
        p += 4
        groups[k] = rom[p:p+6*n]
        p += 6*n
    assert not any(rom[p+2:limit])
    for k, rows in changes.items():
        groups.setdefault(k, bytearray()).extend(rows)
    table = b"".join(pack("<HH", k, len(v)//6) + v for k,v in groups.items()) + b"\xff\xff"
    assert len(table) <= limit-start
    rom[start:limit] = table.ljust(limit-start, b"\0")


def prepare(data, edition, project):
    hashes = json.loads((HERE.parent / "gen1-4-repel/manifest.json").read_bytes())
    if sha256(data).hexdigest() != hashes[edition]["rom_sha256"]:
        raise ValueError("Use a ROM de origem do #292")
    # Lote comum já testado em cima do #291, sem sobreposição com #292.
    # Registros (endereço u32, tamanho u16, bytes) da grade, bancos e eventos.
    delta = zlib.decompress((HERE / "porto.zlib").read_bytes())
    rom = bytearray(data)
    pos = 0
    while pos < len(delta):
        at, n = unpack_from("<IH", delta, pos)
        pos += 6
        rom[at:at+n] = delta[pos:pos+n]
        pos += n
    repel(rom)
    after = bytearray(run_path(str(HERE / "acabamento.py"))["apply"](rom))
    from build_gen1_4_good_rod import pointer, map_header
    edits = {}
    for b in (8, 12, 13, 15, 16, 17, 44, 46, 49, 59):
        layout = pointer(rom, map_header(rom, 0x2500 | b))
        grid = pointer(rom, layout + 12)
        w, h = unpack_from("<II", rom, layout)
        rows = []
        for i in range(w*h):
            a, z = (unpack_from("<H", src, grid+2*i)[0] for src in (rom, after))
            if a != z:
                assert a >> 10 == z >> 10 or (b, i%w, i//w, a, z) == (17, 17, 12, 0x3089, 0x047c)
                rows.append((i%w, i//w, a, z))
        if rows:
            edits[f"37.{b}"] = rows
    resume(after, adjacent(edits, project))
    return bytes(after)


if __name__ == "__main__":
    sys.path[:0] = [str(ROOT / "tools" / t) for t in ("porymap", "hoenn")]
    import migrar
    from tempfile import TemporaryDirectory
    original = migrar.pair(Path(sys.argv[1]))
    with TemporaryDirectory() as tmp:
        old, new = (Path(tmp) / s for s in ("base", "pronto"))
        migrar.export(old, original)
        final = {ed: prepare(data, ed, old) for ed, data in original.items()}
        migrar.export(new, final)
        changes = migrar.differences(old, new)
        run_path(str(HERE / "oficina.py"))["run"](old, new)
        migrar.save_pair(Path(sys.argv[2]), original, final, changes, new)
