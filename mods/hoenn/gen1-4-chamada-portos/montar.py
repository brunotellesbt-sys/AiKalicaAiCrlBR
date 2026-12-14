"""Port encounters over the post-#240 Gen 1–4 pair."""
import argparse
import json
from pathlib import Path
import struct
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / 'tools/hoenn'))
from build_gen1_4_good_rod import EventScripts, RESULT, address, apply, bps, half, map_header, pointer, sha
from build_gen1_4_third_rival import SITES
from build_gen1_4_third_rival_gates import thumb_bl

START = 0x4eb600
HOOK = 0x4e8454
INFO = 0x4e813d
BATTLE = 0x4e828d
ACTIVE = 0x6dcb
DESKS = ('VERMILION', 'SLATEPORT', 'ONE ISLAND', 'LAVENDER')
PROMPTS = (0x4e8cf6, 0x4e8d14, 0x4e8d31, 0x4e8d45)


def assemble():
    with TemporaryDirectory() as folder:
        obj, raw = Path(folder)/'porto.o', Path(folder)/'porto.bin'
        subprocess.run(['arm-none-eabi-as', '-o', obj, HERE/'porto.s'], check=True)
        subprocess.run(['arm-none-eabi-objcopy', '-O', 'binary', '-j', '.text', obj, raw], check=True)
        return raw.read_bytes()


def change(s, local, value):
    # Reuse the same local slot while the field is locked. Never write a flag or a save variable.
    s.raw('53')
    s.raw(half(local))
    s.raw(b'\x16' + half(RESULT, value))
    s.raw(b'\x55' + half(local))
    s.raw(b'\x16' + half(RESULT, 0))
    s.raw('5a')


def script(start, local, name):
    s = EventScripts(start)
    s.raw('6a 5a')
    s.jump('23', INFO)
    # CircuitInfo also fills STR_VAR_1. Only expose the guest name after a call.
    s.raw('11 ff a8 b4 03 02')  # setptr EOS, gStringVar1
    s.eq(RESULT, 4, 'won')
    s.eq(RESULT, 5, 'starter')
    s.message('desk')
    s.jump('0f 00', 'call')
    s.raw('09 05 68')
    s.eq(RESULT, 0, 'end')
    change(s, local, ACTIVE)
    s.jump('23', INFO)
    for i in range(3):
        s.eq(RESULT, i, f'line{i}')
    s.jump('05', 'line3')
    for i, p in enumerate(PROMPTS):
        s.label(f'line{i}')
        s.jump('0f 00', p)
        s.jump('05', 'ask')
    s.label('ask')
    s.raw('09 05 68')
    s.eq(RESULT, 0, 'decline')
    s.jump('23', BATTLE)
    s.eq(RESULT, 0, 'decline')
    s.raw('27')
    s.eq(RESULT, 4, 'complete')
    s.eq(RESULT, 5, 'retry')
    s.message('next')
    s.jump('05', 'end')
    s.label('decline')
    s.message('later')
    change(s, local, 0)
    s.jump('05', 'end')
    for key in ('complete','retry','won','starter'):
        s.label(key)
        s.message(key+'_text')
        s.jump('05', 'end')
    s.label('end')
    s.raw('11 ff a8 b4 03 02 6c 02')
    s.text('desk', name+' ferry desk.\nYour rival can sail here!')
    s.text('call', 'Call your rival here\nfor a port duel?')
    s.text('later', 'Back to the ferry, then!\nCall me when you are ready.')
    s.text('next', 'Win recorded. Try a ferry\ndesk at another port!')
    s.text('won_text', 'You won here already.\nOne win per port!')
    s.text('starter_text', 'Meet your first partner\nbefore calling a rival.')
    s.text('complete_text', 'Four ports, four wins!\nYour circuit is complete.')
    s.text('retry_text', 'Call again at any port\nwhere you still need a win.')
    return s.resolve()


def attach(source, code):
    if source[HOOK:HOOK+4] != bytes.fromhex('00f008f8') or not 0 < len(code) <= 128:
        raise ValueError('Unexpected graphics dispatch')
    target = bytearray(source)
    target[HOOK:HOOK+4] = thumb_bl(HOOK, START)
    data = bytearray(code)
    for i, (_, mid, tile, _, _) in enumerate(SITES):
        events = pointer(source, map_header(source, mid)+4)
        offset = pointer(source, events+4) + 24*(source[events]-1)
        local = source[offset]
        entry = pointer(source, offset+16)
        if (source[offset+1:offset+3] != half(0x3efd)
                or struct.unpack_from('<hh',source,offset+4) != tile
                or source[entry:entry+7] != b'\x6a\x5a\x23'+address(INFO)):
            raise ValueError(f'Unexpected actor at {mid:#x}')
        # Keep the pointer stored in old object templates. Redirect its first instruction.
        pos = START + len(data)
        target[entry:entry+5] = b'\x05' + address(pos)
        data.extend(script(pos, local, DESKS[i]))
    if len(data) > 0xe00 or any(source[START:START+len(data)]):
        raise ValueError(f'Occupied or short payload area ({len(data)})')
    target[START:START+len(data)] = data
    return bytes(target)


def install(source, ed):
    row = json.loads((HERE / "manifest.json").read_bytes())[ed]
    patch = (HERE / f"{ed}.bps").read_bytes()
    if sha(source) != row["parent_sha256"] or sha(patch) != row["bps_sha256"]:
        raise ValueError(f"Base ou BPS incorreto em {ed}")
    target = apply(patch, source)
    code = target[START : START + row["code_size"]]
    if (
        sha(code) != row["code_sha256"]
        or sha(target) != row["rom_sha256"]
        or attach(source, code) != target
    ):
        raise ValueError(f"Montagem divergente em {ed}")
    return target


def build(folder, out):
    out.mkdir(parents=True, exist_ok=True)
    if any(out.iterdir()):
        raise ValueError("Escolha uma pasta de saída vazia")
    ref = json.loads((HERE.parent / "gen1-4-npc-117" / "manifest.json").read_bytes())
    result = {}
    code = assemble()
    for ed in ("Normal", "Hard"):
        name = f"Pokemon-Journey-Gen1-4-{ed}.gba"
        source = (folder / name).read_bytes()
        if sha(source) != ref[ed]["rom_sha256"]:
            raise ValueError(f"Use o arquivo de {ed} do #240")
        target = attach(source, code)
        patch = bps(source, target)
        if apply(patch, source) != target:
            raise ValueError(f"BPS divergente em {ed}")
        result[ed] = dict(
            parent_sha256=sha(source),
            rom_sha256=sha(target),
            bps_sha256=sha(patch),
            code_size=len(code),
            code_sha256=sha(code),
        )
        (out / f"{ed}.bps").write_bytes(patch)
        (out / name).write_bytes(target)
    (out / "manifest.json").write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    build(args.folder, args.out)
