"""Rebuild compatible coastal reef graphics on the authenticated Gen 1–4 candidates."""
import argparse
from collections import defaultdict
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
COAST = HERE.parent / "coastal-camera"
BASE = 0x08000000
START = 0x1feb000
DRAW = 0x135a44


def sha(data):
    return hashlib.sha256(data).hexdigest()


def offset(data, index):
    return struct.unpack_from("<I", data, index)[0] - BASE


def compress_tiles(raw):
    """Encode BIOS LZ77, using distances of at least two bytes for VRAM copies."""
    output = bytearray((len(raw) << 8 | 0x10).to_bytes(4, "little"))
    pos = 0
    while pos < len(raw):
        flag_pos = len(output)
        output.append(0)
        for bit in range(7, -1, -1):
            if pos == len(raw):
                break
            for length in range(min(18, len(raw) - pos), 2, -1):
                match = raw.rfind(raw[pos:pos + length], max(0, pos - 4096), pos + length - 2)
                if match >= 0:
                    output[flag_pos] |= 1 << bit
                    output.extend(struct.pack(">H", (length - 3) << 12 | (pos - match - 1)))
                    pos += length
                    break
            else:
                output.append(raw[pos])
                pos += 1
    return output


def load_builder(path):
    spec = importlib.util.spec_from_file_location(path.parent.name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def repair_campaign_atlas(rom):
    # The #161 campaign's native buffers held 280 tiles, but #158 supplies 284.
    # Share the expanded chart between the Start menu and Pokédex AREA.
    original_size = 280 * 32
    destination = 0x1ffda50
    approved = json.loads((HERE.parent / "atlas-approved-routes/validation.json").read_bytes())
    block = approved["builds"]["4"]["blocks"]["sWorldTiles"]
    size = block["size"]
    tiles = bytes(rom[0x9164b8:0x9164b8 + size])
    neighbors = (HERE / "atlas-neighbors.bin").read_bytes()
    if size != 284 * 32 or sha(tiles) != block["sha256"]:
        raise ValueError("Dados inesperados do Atlas")
    if sha(neighbors) != "52f4c65c811ad816fb88743f71d8178bb5a201d05eb435d477a2cf584a336e12":
        raise ValueError("Dados vizinhos do Atlas divergentes da campanha #155")
    if rom[destination:destination + size] != b"\xff" * size:
        raise ValueError("Destino dos tiles do Atlas ocupado")
    rom[destination:destination + size] = tiles
    for index, (old, loaders, lengths) in enumerate((
            (0x9164b8, (0x17a0b4, 0x17a48c), (0x179fc4, 0x17a2ec)),
            (0x9eb118, (0x17aa40, 0x17ae10), (0x17a75e, 0x17abfa)))):
        if rom[old:old + size] != tiles:
            raise ValueError(f"Tiles inesperados em {old:#x}")
        for loader, length in zip(loaders, lengths, strict=True):
            if offset(rom, loader) != old or rom[length:length + 2] != b"\x8c\x22":
                raise ValueError(f"Carregador inesperado em {loader:#x}")
            struct.pack_into("<I", rom, loader, BASE + destination)
            rom[length] = size // 64  # movs r2, #142 followed by lsls r2, r2, #6
        rom[old + original_size:old + size] = neighbors[index * 128:(index + 1) * 128]


def rebuild(parent, data_shift=0, profile=None):
    coastal = load_builder(COAST / "build.py")
    private_shift = 0
    script_shift = data_shift
    if profile == "atlas-v10":
        # The public Atlas uses different data and script link addresses. Its
        # save migration occupies the beginning of the former graphics area.
        private_shift = 0x2000
        script_shift = -0x80
        parent = coastal.rebuild(parent, 0x58 + data_shift, private_shift)
        parent = load_builder(HERE.parent / "harbor-light/build.py").rebuild(parent)
    recipe = json.loads((HERE / "faces.json").read_bytes())
    for bank in recipe["banks"]:
        for field in ("primary", "secondary", "donor_palette"):
            address = bank[field]
            if address >= 0x1fd8000:
                bank[field] += private_shift
            elif profile == "atlas-v10" and field == "donor_palette" and address < 0x1000000:
                bank[field] -= 0x108
            else:
                bank[field] += data_shift
        if "existing_definition" in bank:
            bank["existing_definition"] += private_shift
    for face in recipe["faces"]:
        face["host_layout"] += data_shift
        face["neighbor_layout"] += data_shift
    target = bytearray(parent)
    cursor = 0x1ff1080 if profile == "gen1-4-joint" else START
    # In the public campaign, the v10 migration and Matt occupy the joint
    # profile's graphics bank. Keep the chapter and both save hooks intact.
    public_profile = profile == "gen1-4-atlas-campaign"
    if public_profile:
        cursor = 0x1fe3800
    saved = {}

    def append(blob):
        nonlocal cursor
        key = bytes(blob)
        if key in saved:
            return saved[key]
        pos = (cursor + 3) & ~3
        if public_profile:
            for start, end in ((0x1fe3800, 0x1fe8000), (0x1fe8060, 0x1ff0000)):
                pos = max(pos, start)
                if pos + len(blob) <= end:
                    break
            else:
                raise ValueError("Espaço insuficiente para a costa na campanha pública")
        cursor = pos + len(blob)
        if parent[pos:cursor] != b"\xff" * len(blob):
            raise ValueError(f"Área ocupada em {pos:#x}")
        target[pos:cursor] = blob
        saved[key] = pos + BASE
        return saved[key]

    banks = {}
    for b in recipe["banks"]:
        secondary = b["secondary"]
        if "existing_definition" in b:
            banks[b["id"]] = (secondary + BASE, b["existing_definition"] + BASE)
            continue
        graphics = coastal.unpack_tiles(parent, offset(parent, secondary + 4))
        palette = offset(parent, secondary + 8)
        palettes = bytearray(parent[palette:palette + 512])
        source = (COAST / "source" / (b["art"] + ".4bpp")).read_bytes()
        colors = sorted({n for value in source for n in (value >> 4, value & 15)} - {0})
        remap = dict(zip(colors, b["colors"], strict=True))
        remap[0] = 0
        references = set()
        for bank, count in ((b["primary"], b["cut"]), (secondary, 1024 - b["cut"])):
            definitions = offset(parent, bank + 12)
            references.update(v & 1023 for (v,) in struct.iter_unpack("<H", parent[definitions:definitions + 16 * count]))
        for color in colors:
            old = b["donor_palette"] + color * 2
            new = b["palette"] * 32 + remap[color] * 2
            palettes[new:new + 2] = parent[old:old + 2]
        for part, slot in enumerate(b["slots"]):
            index = 32 * (slot - b["cut"])
            if slot in references or graphics[index:index + 32] != bytes(32):
                raise ValueError(f"Tile em uso: {slot}")
            graphics[index:index + 32] = bytes(remap[v & 15] | remap[v >> 4] << 4
                                               for v in source[part * 32:(part + 1) * 32])
        header = bytearray(parent[secondary:secondary + 24])
        header[0] = 1
        struct.pack_into("<II", header, 4, append(compress_tiles(graphics)), append(palettes))
        top = [b["palette"] << 12 | slot for slot in b["slots"]]
        banks[b["id"]] = append(header), append(struct.pack("<8H", 0x41c6, 0x41c7, 0x41c7, 0x41c6, *top))

    groups = defaultdict(list)
    for face in recipe["faces"]:
        bank = recipe["banks"][face["bank"]]
        host = face["host_layout"]
        if (offset(parent, host + 16), offset(parent, host + 20)) != (bank["primary"], bank["secondary"]):
            raise ValueError(face["host"])
        tileset, graphics = banks[face["bank"]]
        struct.pack_into("<I", target, host + 20, tileset)
        groups[host].append(struct.pack("<IIhhHH", BASE + face["neighbor_layout"], graphics,
                                        *face["origin"], face["reef"], 0))
    edges = bytearray()
    hosts = bytearray()
    for host, items in sorted(groups.items()):
        first = len(edges) // 16
        edges.extend(b"".join(items))
        hosts.extend(struct.pack("<IHH", BASE + host, first, first + len(items)))
    group_addr, edge_addr = append(hosts), append(edges)
    previous = offset(parent, DRAW + 12) + BASE
    with tempfile.TemporaryDirectory() as directory:
        tmp = Path(directory)
        (tmp / "atlas_addresses.h").write_text(
            f"#define GROUPS_ADDRESS {group_addr:#x}\n#define EDGES_ADDRESS {edge_addr:#x}\n"
            f"#define GROUP_COUNT {len(groups)}\n#define PREVIOUS_RENDERER {previous:#x}\n")
        entry = BASE + ((cursor + 3) & ~3)
        subprocess.run(["arm-none-eabi-gcc", "-mcpu=arm7tdmi", "-mthumb", "-Os", "-ffreestanding",
                        "-fno-builtin", "-nostdlib", "-Wl,--build-id=none", f"-Wl,-Ttext={entry:#x}",
                        "-Wl,-e,render", "-I", str(tmp), str(HERE / "render.c"), "-o", str(tmp / "render.elf")], check=True)
        subprocess.run(["arm-none-eabi-objcopy", "-O", "binary", "-j", ".text", str(tmp / "render.elf"),
                        str(tmp / "render.bin")], check=True)
        if append((tmp / "render.bin").read_bytes()) != entry:
            raise ValueError("Endereço do renderizador")
    struct.pack_into("<I", target, DRAW + 12, entry | 1)
    ports_spec = importlib.util.spec_from_file_location("atlas_ports", HERE / "ports.py")
    ports = importlib.util.module_from_spec(ports_spec)
    ports_spec.loader.exec_module(ports)
    ports.install(parent, target, append, data_shift, script_shift)
    if public_profile:
        repair_campaign_atlas(target)
    return target


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("entrada", type=Path)
    parser.add_argument("saida", type=Path)
    parser.add_argument("--rebuild", action="store_true", help="recompilar com GNU ARM")
    args = parser.parse_args()
    manifest = json.loads((HERE / "validation.json").read_bytes())
    source = args.entrada.read_bytes()
    source_hash = sha(source)
    record = next((entry for family in manifest.values() for entry in family.values()
                   if entry["parent"] == source_hash), None)
    if record is None:
        parser.error("SHA-256 da ROM de entrada desconhecido")
    if args.rebuild:
        result = rebuild(source, record.get("data_shift", 0), record.get("profile"))
    else:
        import sys
        sys.path.insert(0, str(HERE.parents[2] / "tools/unova"))
        from bps import apply
        patch = (HERE / record["patch"]).read_bytes()
        if sha(patch) != record["patch_sha256"]:
            parser.error("SHA-256 do patch divergente")
        result = apply(patch, source)
    if sha(result) != record["sha256"]:
        parser.error("SHA-256 da saída divergente")
    with args.saida.open("xb") as output:
        output.write(result)
    print(sha(result), args.saida)
