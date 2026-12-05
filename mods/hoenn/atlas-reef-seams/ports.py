"""Prévia das embarcações e requisito regional da viagem regular à Frontier."""
from collections import defaultdict
from pathlib import Path
import struct
import subprocess
import tempfile

BASE = 0x08000000
# Host (group, map), port (group, map), original object ID, host coordinates.
BOATS = (
    ((91, 82), (37, 8), 6, 7, -2),    # Cinnabar
    ((92, 20), (37, 15), 14, 13, 9),   # Four Island
    ((92, 90), (37, 16), 4, 16, 8),    # Five Island, navio
    ((92, 90), (37, 16), 5, 12, 9),    # Five Island, lancha
    ((95, 35), (37, 13), 11, 13, 9),   # Two Island
)


def install(parent, target, append, data_shift, script_shift):
    def pointer(at):
        return struct.unpack_from("<I", parent, at)[0] - BASE

    def header(key):
        group, number = key
        return pointer(pointer(0x1516b80 + data_shift + 4 * group) + 4 * number)

    clones = defaultdict(bytearray)
    for host, port, local_id, x, y in BOATS:
        events = pointer(header(port) + 4)
        template = pointer(events + 4) + 24 * (local_id - 1)
        original_id, graphics, kind = struct.unpack_from("<BHB", parent, template)
        if (original_id, kind, pointer(template + 16)) != (local_id, 0, 0x3e51f2 + script_shift):
            raise ValueError("Embarcação de origem divergente")
        index = len(clones[host]) // 24 + 1
        clones[host].extend(struct.pack("<BHBhhB3xHH8x", index, graphics, 255,
                                        x, y, local_id, port[1], port[0]))
    for key, objects in clones.items():
        record = header(key)
        events = pointer(record + 4)
        if parent[events:events + 20] != bytes(20):
            raise ValueError("Eventos ativos na passagem")
        connection = struct.pack("<B3xI12x", len(objects) // 24, append(objects))
        struct.pack_into("<I", target, record + 4, append(connection))

    # This one guard uses the raw Hoenn victory bit. The item, Scott and qualifier
    # checks remain in the original script. FlagGet resolves game-clear regionally.
    guard = 0x3e4a9f + script_shift
    locked = BASE + 0x3e4f46 + script_shift
    if parent[guard:guard + 9] != bytes.fromhex("2b 5a 0b 06 00") + struct.pack("<I", locked):
        raise ValueError("Condição original da Frontier divergente")
    with tempfile.TemporaryDirectory() as directory:
        obj = Path(directory) / "hoenn.o"
        binary = obj.with_suffix(".bin")
        subprocess.run(["arm-none-eabi-as", str(Path(__file__).with_name("hoenn.S")), "-o", str(obj)], check=True)
        subprocess.run(["arm-none-eabi-objcopy", "-O", "binary", "-j", ".text", str(obj), str(binary)], check=True)
        native = append(binary.read_bytes()) | 1
    # callnative; compare VAR_RESULT, 0; goto_if_eq locked; goto original Scott check
    script = b"\x23" + struct.pack("<I", native) + bytes.fromhex("21 0d 80 00 00 06 01")
    script += struct.pack("<I", locked) + b"\x05" + struct.pack("<I", BASE + guard + 9)
    target[guard:guard + 5] = b"\x05" + struct.pack("<I", append(script))
