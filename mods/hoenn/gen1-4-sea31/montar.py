"""Passagem do cais de Three Island para o canal de Surf ao sul."""

from hashlib import sha256
from pathlib import Path
from runpy import run_path
from struct import pack_into, unpack_from
from tempfile import TemporaryDirectory
import json
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT / "tools" / p) for p in ("porymap", "hoenn")]
common = run_path(str(HERE.parent / "gen1-4-sem-bases/montar.py"))
PORT, SEA = (37, 49), (90, 66)
CHANNEL = {PORT: ("down", 10, SEA), SEA: ("up", -10, PORT)}
CODE = 0x477F00
ROM = 0x08000000
WATER, REEF = 0x112B, 0x1643


def install(data, edition):
    return common["transform"](data, edition, False, HERE)


def parent(data, edition):
    return common["transform"](data, edition, True, HERE)


def cells():
    return {
        PORT: [(x, 26, REEF, WATER) for x in range(11, 16)],
        SEA: [(0, y, WATER, REEF) for y in range(17)]
        + [(6, y, WATER, REEF) for y in range(10)]
        + [(x, 17, REEF, WATER) for x in range(1, 6)],
    }


def prepare(raw, code):
    from campanha import Campaign, DIRECTIONS, pointer

    game = Campaign(raw)
    data = bytearray(raw)
    if len(code) > 0x100 or any(data[CODE : CODE + 0x180]):
        raise ValueError("Área ocupada no fim do código de Surf")
    data[CODE : CODE + len(code)] = code
    call = common["call"]
    layouts = [game.layouts[game.lids[k]] for k in CHANNEL]
    if layouts != [0x13C5304, 0x148BB88] or any(raw[l + 24] != 1 for l in layouts):
        raise ValueError("Layouts divergentes no cais e no canal")
    banks = [pointer(raw, l + 16) for l in layouts]
    if banks != [0x10B81E0, 0x10B8960] or len({raw[b : b + 12] for b in banks}) != 1:
        raise ValueError("Gráficos primários incompatíveis")
    if raw[0x1A6F50:0x1A6F54] != bytes.fromhex("abf792fc"):  # bl 0x08152878
        raise ValueError("Carregamento de tiles divergente")
    data[0x1A6F50:0x1A6F54] = call(CODE + 0xA0, 0x1A6F50)
    for addr, old, new in [(0x46E010, 0x4EAE00, CODE), (0x46E036, 0x4EAE20, CODE + 0x40)]:
        if raw[addr : addr + 4] != call(old, addr):
            raise ValueError("Desvio anterior divergente")
        data[addr : addr + 4] = call(new, addr)
    # Cada mapa tinha dois vizinhos. Copiar os registros originais na
    # mesma ordem e acrescentar os dois sentidos da passagem.
    for i, (key, (direction, delta, dest)) in enumerate(CHANNEL.items()):
        slot = CODE + 0x100 + 64 * i
        header = game.headers[key] + 12
        links = pointer(raw, header)
        first = pointer(raw, links + 4)
        if unpack_from("<I", raw, links)[0] != 2:
            raise ValueError("Conexões divergentes")
        pack_into("<I", data, header, ROM + slot)
        pack_into("<II", data, slot, 3, ROM + slot + 8)
        data[slot + 8 : slot + 32] = raw[first : first + 24]
        pack_into("<IiBBxx", data, slot + 32, DIRECTIONS.index(direction), delta, *dest)
    # O Atlas trata as primeiras 17 linhas como cenário. Retirar a faixa
    # navegável da máscara de fundo usada por Mergulho e pela câmera.
    count, _, addr = unpack_from("<III", raw, 0x1A47D8)
    seen = set()
    for i in range(count):
        pos = addr - ROM + i * 5
        mid, y, left, end = unpack_from("<HBBB", raw, pos)
        if mid == 0x5A42 and left == 0 and y < 17:
            if end < 6 or y in seen:
                raise ValueError("Máscara de mar divergente")
            if end > 6:
                data[pos + 3] = 6
            else:
                data[pos + 4] = 1
            seen.add(y)
    if len(seen) != 17:
        raise ValueError("Linhas de fundo ausentes")
    return bytes(data)


def build(base, out):
    import migrar
    from campanha import Campaign
    from aplicar_edicoes import patch

    source = migrar.pair(base)
    manifest = json.loads((HERE.parent / "gen1-4-mar-aberto/manifest.json").read_bytes())
    if any(sha256(r).hexdigest() != manifest[ed]["rom_sha256"] for ed, r in source.items()):
        raise ValueError("Usar as duas ROMs do PR 299")
    with TemporaryDirectory() as temp:
        root = Path(temp)
        before, editor, after = [root / k for k in ("antes", "editor", "depois")]
        import subprocess

        obj = root / "canal.o"
        binary = root / "canal.bin"
        subprocess.run(["arm-none-eabi-as", HERE / "canal.s", "-o", obj], check=True)
        subprocess.run(["arm-none-eabi-objcopy", "-O", "binary", "-j", ".text", obj, binary], check=True)
        banks = {ed: prepare(raw, binary.read_bytes()) for ed, raw in source.items()}
        migrar.export(before, source)
        migrar.export(editor, banks)
        game = Campaign(banks["Normal"])
        maps = {f"data/maps/{game.names[k]}/map.json" for k in CHANNEL} | {"journey/origem.json"}
        if migrar.differences(before, editor) != maps:
            raise ValueError("Conexões do editor")
        paths = set()
        for k, rows in cells().items():
            lid = game.lids[k]
            common["edit"](editor, lid, game.names[k], rows)
            paths.add(f"data/layouts/J{lid}/map.bin")
        if migrar.differences(before, editor) != maps | paths:
            raise ValueError("Grade do editor")
        final = {ed: patch(raw, editor, paths) for ed, raw in banks.items()}
        migrar.export(after, final)
        if migrar.differences(after, editor):
            raise ValueError("Releitura do projeto")
        migrar.save_pair(out, source, final, maps | paths, after)


if __name__ == "__main__":
    build(*map(Path, sys.argv[1:]))
