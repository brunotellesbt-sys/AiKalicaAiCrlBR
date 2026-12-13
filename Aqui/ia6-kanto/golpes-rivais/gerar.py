"""Inspect mGBA's actual party generator on copies of the first save in #222."""
import argparse
import ctypes
import gzip
import json
from hashlib import sha256
from pathlib import Path
import struct
import tempfile
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
BANK = 0x084DBC78
ENEMY = 0x02036824
CONTEXT = 0x030017D0
# Each record is an absolute bank index, not the number shown by the script.
KANTO = (*range(1080, 1089), *range(1180, 1195), 1474, 1475, 1476)
HOENN = (*range(520, 538), 592, 593, 599, 600, 768, 769, *range(661, 667))
OTHER = (519, 656, *range(657, 661), *range(1300, 1328), *range(1551, 1563))
BOSSES = (*range(2164, 2176), 2238, *range(3067, 3079), 3453)
INDICES = sorted({*(1903 + i for i in KANTO + HOENN + OTHER), *range(1300, 1328), *BOSSES})


def seed(core, value):
    # Same sfc32 initialization as IA 5's torneio/executar.py.
    a, b, x = 0, 0, value
    for i in range(1, 17):
        a, b, x = b ^ (b >> 9), (9*x) & 0xFFFFFFFF, (((x << 21) | (x >> 11)) + a + b + i) & 0xFFFFFFFF
    core.write8(0x02036FD5, 0)
    for j, v in enumerate((a, b, x, 17)):
        core.write32(0x03006C78 + 4*j, v)


def generate(c, idx):
    # Invoke CreateNPCTrainerPartyFromTrainer through the field script interpreter.
    # The test stub lives in transient RAM. No script or save is patched on disk.
    stub = 0x0203AFC0
    code = bytes.fromhex('00b5064806490022064b9c46082300f003f80549086000bd6047c046')
    code += struct.pack('<4I', ENEMY, BANK + idx*52, 0x080871BD, stub + 80)
    for i, v in enumerate(code):
        c.write8(stub+i, v)
    c.write32(stub+80, 0)
    c.write32(CONTEXT, 0x100)
    for i, v in enumerate(b'\x23' + struct.pack('<I', stub | 1) + b'\x02'):
        c.write8(CONTEXT+16+i, v)
    c.write32(CONTEXT+8, CONTEXT+16)
    c.write8(CONTEXT-4, 1)
    c.write8(CONTEXT-3, 0)
    for _ in range(64):
        c.frames(2, 0)
        if c.read8(CONTEXT-3) == 2:
            break
    count = c.read32(stub+80)
    assert c.read8(CONTEXT-3) == 2 and 1 <= count <= 6, (idx, count)
    return bytes(c.read8(ENEMY+i) for i in range(100*count)).hex()


def inspect(core, rom, ed, levels=(5, 40)):
    with tempfile.TemporaryDirectory() as tmp, ZipFile(HERE.parent / 'iniciais' / (ed+'.zip')) as z:
        save = Path(tmp) / 'seed.sav'
        save.write_bytes(z.read('22/1/inicio/jogo.sav'))
        assert core.start(bytes(rom)) and core.load_save(bytes(save))
        try:
            for frames, key in [(1200,0), (2,8), (298,0), (2,1), (198,0), (2,1), (198,0), (2,1), (548,0)]:
                core.frames(frames, key)
            assert core.read32(0x030067D8) == 0x081A7A31 and core.read8(CONTEXT-3) == 2
            assert core.read8(0x020365C4) == 1
            result = []
            # Isolate each call from previous trainer parties and scratch RAM.
            state = ctypes.create_string_buffer(core.state_size())
            assert core.get_state(state)
            for level in levels:
                for idx in INDICES:
                    assert core.put_state(state)
                    core.write8(0x020365CC + 84, level)
                    seed(core, 0x504 + idx)
                    result.append([level, idx, generate(core, idx)])
            return dict(rom=sha256(rom.read_bytes()).hexdigest(), cases=result)
        finally:
            core.stop()


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('bridge', type=Path)
    p.add_argument('folder', type=Path)
    p.add_argument('ed', choices=['Normal','Hard'])
    p.add_argument('output', type=Path)
    args = p.parse_args()
    rom = args.folder / f'Pokemon-Journey-Gen1-4-{args.ed}.gba'
    data = inspect(ctypes.CDLL(str(args.bridge.resolve())), rom.resolve(), args.ed)
    args.output.write_bytes(gzip.compress(json.dumps(data, separators=(',', ':')).encode(), mtime=0))
    print(args.ed, len(data['cases']), data['rom'])
