"""Preserve the rival's first visit when Surf lands on Four Island's west edge."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import struct

HERE = Path(__file__).resolve().parent
GBA = 0x08000000
FREE = 0x1FFFF00
GROUPS = 0x1516C90


def address(offset):
    return struct.pack("<I", GBA + offset)


def pointer(rom, offset):
    value = struct.unpack_from("<I", rom, offset)[0] - GBA
    if not 0 <= value < len(rom):
        raise ValueError("Ponteiro de script fora da ROM")
    return value


def build(parent):
    # Follow FourIsland_Frlg -> MAP_SCRIPT_ON_FRAME_TABLE -> first-visit scene.
    header = pointer(parent, pointer(parent, GROUPS + 37 * 4) + 15 * 4)
    scripts = pointer(parent, header + 8)
    if parent[scripts] != 3 or parent[scripts + 5] != 2:
        raise ValueError("Tabela de eventos de Four Island divergente")
    frame = pointer(parent, scripts + 6)
    if parent[frame : frame + 4] != bytes.fromhex("86410000"):
        raise ValueError("Condição da primeira visita divergente")
    scene = pointer(parent, frame + 4)
    apply_player = bytes.fromhex("4fff00")
    offset = parent.index(apply_player, scene, scene + 100)
    original = parent[offset : offset + 7]
    motion = pointer(parent, offset + 3)
    if parent[motion : motion + 3] != bytes.fromhex("0a28fe") or parent[
        offset + 7 : offset + 10
    ] != bytes.fromhex("4f0a00"):
        raise ValueError("Movimentos de saída do jogador e do rival divergentes")

    # getplayerxy VAR_0x8004, VAR_0x8005; compare VAR_0x8004, 0.
    # On the shore the player is already in the westmost column. Face the
    # rival in place. At every other x replay the original movement verbatim.
    get_xy = bytes.fromhex("42 0480 0580")
    compare_x_zero = bytes.fromhex("21 0480 0000")
    original_branch = original + b"\x03"  # return to the rival's movement
    edge_offset = FREE + len(get_xy) + len(compare_x_zero) + 6 + len(original_branch)
    branch_if_equal = bytes.fromhex("0601") + address(edge_offset)
    in_place = bytes.fromhex("27 28 fe")
    edge_branch = apply_player + address(edge_offset + 8) + b"\x03"
    hook = get_xy + compare_x_zero + branch_if_equal + original_branch + edge_branch + in_place
    if parent[FREE : FREE + len(hook)] != b"\xff" * len(hook):
        raise ValueError("O espaço reservado à cena de Four Island já está ocupado")
    target = bytearray(parent)
    target[FREE : FREE + len(hook)] = hook
    target[offset : offset + 7] = b"\x04" + address(FREE) + b"\x00\x00"  # call, nop, nop
    return bytes(target)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("edition", choices=["Normal", "Hard"])
    parser.add_argument("parent", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    raw = args.parent.read_bytes()
    parents = json.loads((HERE / "validation.json").read_text())[args.edition]
    supported = {
        entry["parent_sha256"]: entry["rom_sha256"]
        for entry in (parents, parents["loja"], parents["rivais"])
    }
    before = sha256(raw).hexdigest()
    if before not in supported:
        raise ValueError(
            "Use uma base autenticada da edição: costa #169, costa com loja #170 ou rivais #174"
        )
    target = build(raw)
    if sha256(target).hexdigest() != supported[before]:
        raise ValueError("Resultado diferente da candidata testada")
    with args.output.open("xb") as out:
        out.write(target)
    print(sha256(target).hexdigest())


if __name__ == "__main__":
    main()
