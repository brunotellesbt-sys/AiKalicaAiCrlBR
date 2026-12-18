"""Aplicar a faixa costeira e o Atlas depois do guia de insígnias."""

import argparse
import json
import subprocess
import sys
from functools import lru_cache
from pathlib import Path
from runpy import run_path
from struct import pack, pack_into, unpack_from
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT / "tools/hoenn"), str(ROOT / "tools/porymap")]
from build_gen1_4_good_rod import apply, bps, map_header, pointer, sha
from atlas_surf_runtime import _chunks, _tables
from atlas_journey import chart

ART = run_path(str(HERE / "desenho.py"))
redraw, relocate = ART["redraw"], ART["relocate"]

BASE = 0x46E000
PARENT = json.loads((HERE.parent / "gen1-4-guia-insignias/manifest.json").read_bytes())
call = run_path(str(HERE.parent / "gen1-4-foz/hooks.py"))["call"]


@lru_cache(maxsize=1)
def compile_hooks():
    with TemporaryDirectory() as folder:

        def arm(*args):
            return subprocess.check_output(["arm-none-eabi-" + args[0], *args[1:]], cwd=folder)

        arm("as", HERE / "entrada.s", "-o", "entry.o")
        arm(
            "gcc",
            "-Os",
            "-mthumb",
            "-mcpu=arm7tdmi",
            "-ffreestanding",
            "-fno-jump-tables",
            "-c",
            HERE / "oeste.c",
            "-o",
            "code.o",
        )
        arm("ld", "-e", "gps", f"-Ttext={hex(0x8000000+BASE)}", "-o", "west.elf", "entry.o", "code.o")
        arm("objcopy", "-O", "binary", "west.elf", "west.bin")
        symbols = {
            s.split()[-1]: int(s.split()[0], 16) - 0x8000000
            for s in arm("nm", "west.elf").decode().splitlines()
            if len(s.split()) == 3
        }
        return (Path(folder) / "west.bin").read_bytes(), symbols


def mid(k):
    return k[0] * 256 + k[1]


def spatial(rom, bridge):
    # Os três leitores compartilham a grade da campanha lunar. Recriar
    # também os índices das faixas de 32 casas usados nos limites de câmera.
    start = pointer(rom, 0x17B174)
    assert start == pointer(rom, 0x150060) == pointer(rom, 0x1A594C)
    records, lookup = [], {}
    for i in range(533):
        p = start + i * 8
        k, x, y, w, h = unpack_from("<HhhBB", rom, p)
        key = divmod(k, 256)
        if key in bridge:
            x, y, w, h = bridge[key]
            pack_into("<hhBB", rom, p + 2, x, y, w, h)
        lookup[key] = (x, y, w, h)
        records.append(dict(group=k >> 8, number=k & 255, origin=[x, y], width=w, height=h))
    for key, (x, y, w, h) in bridge.items():
        for k, (u, v, a, b) in lookup.items():
            assert k == key or x + w <= u or u + a <= x or y + h <= v or v + b <= y, (k, key)
    info = _tables(_chunks(dict(scale=8, chunks=records)))
    assert info["row_base"] == 7 and len(info["row_ranges"]) == 22
    for site, check, data, size in [
        (0x150140, 0x1A5960, b"".join(pack("<HHHxx", *r) for r in info["row_ranges"]), 176),
        (0x150148, 0x1A5964, pack(f'<{len(info["row_chunks"])}H', *info["row_chunks"]), 1294),
    ]:
        off = pointer(rom, site)
        assert pointer(rom, check) == off and len(data) <= size
        rom[off : off + size] = data.ljust(size, b"\0")
    return lookup


def patch(source, edition):
    if not __debug__ or sha(source) != PARENT[edition]["rom_sha256"]:
        raise ValueError("Use o par do guia de insígnias")
    rom = bytearray(source)
    end = BASE

    def store(data):
        nonlocal end
        start = (end + 3) & ~3
        end = start + len(data)
        assert end <= 0x470000 and not any(source[start:end])
        rom[start:end] = data
        return start

    code, symbols = compile_hooks()
    assert store(code) == BASE
    for site, old, name in [(0x151292, 0x4F3900, "resume"), (0x17AF96, 0x4F3B00, "gps")]:
        assert rom[site : site + 4] == call(old, site)
        rom[site : site + 4] = call(symbols[name], site)
    # O editor só participa da reconstrução. As provas de outras versões
    # importam seu próprio terreno.py ao desfazer as camadas por BPS.
    field = run_path(str(HERE / "terreno.py"))
    ROOMS, BRIDGE = field["ROOMS"], field["BRIDGE"]
    geo = spatial(rom, BRIDGE)
    headers = {k: map_header(rom, mid(k)) for k in ROOMS}
    links = {}
    for k, header in headers.items():
        layout = pointer(rom, header)
        w, h = unpack_from("<II", rom, layout)
        p = pointer(rom, layout + 12)
        data = (HERE / "grades" / ("%d-%d.bin" % k)).read_bytes()
        new_w, new_h = geo[k][2:]
        assert len(data) == new_w * new_h * 2
        if (w, h) != (new_w, new_h):
            assert k in BRIDGE and len(data) <= w * h * 2
            pack_into("<II", rom, layout, new_w, new_h)
        rom[p : p + len(data)] = data
        pos = pointer(rom, header + 12)
        links[k] = [
            unpack_from("<iiBB", rom, pointer(rom, pos + 4) + 12 * j)
            for j in range(unpack_from("<I", rom, pos)[0])
        ]
    # Manter os mapas e seus encontros. Girar a antiga coluna em direção a oeste.
    chain = [(94, 2), (95, 85), (93, 60), (95, 91), (93, 93)]
    changes = set(chain + [(93, 9), (94, 28), (94, 73), (94, 79), (95, 98)])
    for k in changes:
        links[k] = [r for r in links[k] if r[2:] not in BRIDGE and k not in BRIDGE]

    def join(a, b, direction):
        x, y, w, h = geo[a]
        u, v, _, _ = geo[b]
        assert (direction == 4 and x + w == u) or (direction == 1 and y + h == v)
        off = v - y if direction == 4 else u - x
        links[a].append((direction, off, *b))
        links[b].append((3 if direction == 4 else 2, -off, *a))

    for a, b in zip(chain, chain[1:]):
        join(a, b, 4)
    join((94, 28), (94, 73), 1)
    join((94, 73), (94, 79), 1)
    for k in sorted(changes):
        rows = links[k]
        table = store(b"".join(pack("<iiBBxx", *row) for row in rows))
        record = store(pack("<II", len(rows), 0x8000000 + table))
        pack_into("<I", rom, headers[k] + 12, 0x8000000 + record)
    npc = pointer(rom, pointer(rom, headers[93, 60] + 4) + 4)
    assert unpack_from("<hh", rom, npc + 4) == (4, 7)
    pack_into("<h", rom, npc + 6, 5)
    name = store(bytes(187 + ord(ch) - 65 if ch != " " else 0 for ch in "PETALBURG COAST") + b"\xff")
    origin = pointer(rom, 0x17AA0C)
    for i in range(1221):
        p = origin + 12 * i
        k = divmod(unpack_from("<H", rom, p)[0], 256)
        if k in BRIDGE or k in ((93, 93), (94, 16), (94, 30), (94, 28), (0, 13)):
            x, y, w, h = geo.get(k, (0, 0, 0, 0))
            pos = {
                (0, 13): (32, 67),
                (93, 93): (18, 94),
                (94, 16): (19, 96),
                (94, 28): (19, 99),
                (94, 73): (19, 100),
            }.get(k, ((x + w // 2) // 8, (y + h // 2) // 8))
            pack_into("<BB", rom, p + 4, *pos)
            if k in chain[1:] or k in ((94, 16), (94, 30)):
                pack_into("<I", rom, p + 8, 0x8000000 + name)
    relocate(rom)
    redraw(rom)
    return bytes(rom), end


def checked(source, ed, reverse):
    row = json.loads((HERE / "manifest.json").read_bytes())[ed]
    before, after = ("rom_sha256", "parent_sha256") if reverse else ("parent_sha256", "rom_sha256")
    name = ed + ("-volta" if reverse else "")
    code = (HERE / (name + ".bps")).read_bytes()
    if sha(source) != row[before] or sha(code) != row[name + "_sha256"]:
        raise ValueError("Base ou patch incorreto")
    out = apply(code, source)
    if sha(out) != row[after] or len(out) != len(source):
        raise ValueError("Montagem divergente")
    return out


def install(source, ed):
    return checked(source, ed, False)


def parent(source, ed):
    return checked(source, ed, True)


def build(base, out):
    out.mkdir(exist_ok=True, parents=True)
    manifest = {}
    for ed in ("Normal", "Hard"):
        name = f"Pokemon-Journey-Gen1-4-{ed}.gba"
        source = (base / name).read_bytes()
        target, end = patch(source, ed)
        entry = {"parent_sha256": sha(source), "rom_sha256": sha(target)}
        for a, b, k in [(source, target, ed), (target, source, ed + "-volta")]:
            delta = bps(a, b)
            assert apply(delta, a) == b
            entry[k + "_sha256"] = sha(delta)
            (out / (k + ".bps")).write_bytes(delta)
        entry["reserve"] = [BASE, end]
        preview = chart(target)
        if ed == "Normal":
            (out / "mapa.png").write_bytes(preview)
        assert preview == (out / "mapa.png").read_bytes()
        entry["atlas_sha256"] = sha(preview)
        manifest[ed] = entry
        (out / name).write_bytes(target)
        print(ed, sha(target), flush=True)
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", type=Path)
    parser.add_argument("out", type=Path)
    opts = parser.parse_args()
    if not __debug__ or opts.base.resolve() == opts.out.resolve():
        raise ValueError("Use pastas diferentes e Python sem -O")
    build(opts.base, opts.out)
