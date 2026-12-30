"""Projetar a encosta real de Ever Grande no fundo oeste da Sea412."""

import json
import sys
from hashlib import sha256
from itertools import groupby
from pathlib import Path
from runpy import run_path
from struct import pack, pack_into, unpack_from

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT / "tools" / name) for name in ("hoenn", "porymap")]
from campanha import Campaign, pointer

DIRECTORY = 0x46E960
# Após a rotina de Continue (0x46F400), antes dos registros de praia (0x46F800).
FREE, END = 0x46F600, 0x46F800
CITY, SEA = (0, 8), (94, 12)


def project(source):
    game = Campaign(source)
    city, sea = [game.layouts[game.lids[k]] for k in (CITY, SEA)]
    assert game.lids[CITY] == 9 and game.lids[SEA] == 1533
    assert source[city + 16 : city + 24] == source[sea + 16 : sea + 24]
    assert unpack_from("<II", source, city) == (40, 80)
    assert unpack_from("<II", source, sea) == (8, 8)
    raw = bytearray(source)
    pos = DIRECTORY
    refs = []
    while True:
        layout, off, size = unpack_from("<IHH", source, pos)
        if not layout:
            break
        assert layout != 0x8000000 + sea and size % 6 == 0
        refs.extend(range(DIRECTORY + off + 4, DIRECTORY + off + size, 6))
        pos += 8
    # O sentinela ocupa quatro bytes. Os oito seguintes são a próxima
    # estampa após a ampliação do #369. Movê-la intacta e redirecionar todas as suas referências.
    stamp = pos + 4
    assert stamp == 0x46EACC and not any(source[FREE:END])
    moved = [r for r in refs if unpack_from("<H", source, r)[0] == stamp - DIRECTORY]
    assert len(moved) == 3
    for r in moved:
        pack_into("<H", raw, r, FREE - DIRECTORY)
    raw[FREE : FREE + 8] = source[stamp : stamp + 8]

    # O deslocamento via Coast04 coloca (0,0) da Sea412 em (39,69).
    # Nunca sobrepor os mapas conectados nem alterar a colisão do jogador.
    grid = pointer(source, city + 12)
    body = bytearray()
    for y in range(-7, 2):
        row = unpack_from("<7H", source, grid + 2 * ((69 + y) * 40 + 32))
        x = 0
        for mid, items in groupby(v & 1023 for v in row):
            length = len(list(items))
            if mid != 0x170:
                body.extend(pack("<4BH", x, x + length - 1, y + 7, y + 7, 0x8000 | mid))
            x += length
    assert FREE + 8 + len(body) <= END
    raw[FREE + 8 : FREE + 8 + len(body)] = body
    pack_into("<IHHI", raw, pos, sea + 0x08000000, FREE + 8 - DIRECTORY, len(body), 0)
    return bytes(raw)


def build(base, migration, out):
    bps = run_path(str(ROOT / "tools/rom_hacks/remove_hm_walls.py"))["bps"]
    apply = run_path(str(ROOT / "tools/unova/bps.py"))["apply"]
    out.mkdir(exist_ok=True, parents=True)
    meta = json.loads((migration / "montagem/manifest.json").read_bytes())
    assert meta["arquivos"] == ["data/layouts/J1525/map.bin", "data/layouts/J9/map.bin"]
    for ed in ("Normal", "Hard"):
        name = f"Pokemon-Journey-Gen1-4-{ed}.gba"
        original = (base / name).read_bytes()
        middle = (migration / "roms" / name).read_bytes()
        info = meta[ed]
        assert sha256(original).hexdigest() == info["parent_sha256"]
        info["porymap_sha256"] = info["rom_sha256"]
        assert sha256(middle).hexdigest() == info["porymap_sha256"]
        result = project(middle)
        info["rom_sha256"] = sha256(result).hexdigest()
        (out / name).write_bytes(result)
        print(ed, info["rom_sha256"], flush=True)
        for suf, a, b in [("", original, result), ("-volta", result, original)]:
            blob = bps(a, b)
            assert apply(blob, a) == b
            (out / (ed + suf + ".bps")).write_bytes(blob)
            info[ed + suf + "_sha256"] = sha256(blob).hexdigest()
    (out / "manifest.json").write_text(json.dumps(meta, indent=2) + "\n")


if __name__ == "__main__":
    build(*map(Path, sys.argv[1:]))
