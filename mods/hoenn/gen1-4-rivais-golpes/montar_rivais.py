"""Create the two Gen 1–4 BPS files from the #221 campaign."""
import argparse
import json
from pathlib import Path
import shutil
import struct
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / 'tools/hoenn'))
from build_gen1_4_good_rod import apply, bps, sha

HOOK = 0x873D8
AREA = 0x4E7000
JUMP = bytes.fromhex('004b1847') + struct.pack('<I', 0x08000001 + AREA)
ORIGINAL = bytes.fromhex('2000fff79bfe2000')
GUARDS = (
    (0x87114, 0x871BC, '12860d5a3db010a615000a831b336faf596b735aed6898cd648a3f37a01ad63a'),
    (0x871BC, 0x876DC, '0f7ff3bcd0e471b24dddd56479a81437b25adbe85e12d47f3c0ad0c133b1b796'),
    (0x8CAA84, 0x8CAA84 + 57*4, 'c991a76d73a05687dc5214646290ac5cf4cd145c6b361e4be3df7d239f7c50c9'),
)


def compile_code():
    gcc = Path(shutil.which('arm-none-eabi-gcc') or 'arm-none-eabi-gcc')
    with tempfile.TemporaryDirectory() as folder:
        elf, binary = Path(folder) / 'rival.elf', Path(folder) / 'rival.bin'
        subprocess.run([gcc, f'-B{gcc.parent}/', '-nostdlib', '-mcpu=arm7tdmi', '-mthumb',
                        '-ffreestanding', '-fno-builtin', '-Os', '-fno-unwind-tables',
                        '-Wall', '-Wextra', '-Werror', '-Wl,--build-id=none',
                        '-Wl,-T,' + str(HERE / 'rom.ld'), HERE / 'progressao.c', '-o', elf], check=True)
        subprocess.run(['arm-none-eabi-objcopy', '-j', '.text', '-O', 'binary', elf, binary], check=True)
        return binary.read_bytes()


def attach(source, code):
    if len(source) != 0x2000000 or source[HOOK:HOOK+8] != ORIGINAL:
        raise ValueError('Chamada incompatível ou ajuste já aplicado')
    for start, stop, expected in GUARDS:
        if sha(source[start:stop]) != expected:
            raise ValueError(f'Rotina ou tabela incompatível em {start:#x}')
    if not 0 < len(code) <= 0x800 or any(source[AREA:AREA+len(code)]):
        raise ValueError('Espaço dos rivais indisponível')
    buf = bytearray(source)
    buf[HOOK:HOOK+8] = JUMP
    buf[AREA:AREA+len(code)] = code
    return bytes(buf)


def install(source, edition):
    """Check the compiler-independent BPS and the exact two permitted ranges."""
    record = json.loads((HERE / 'manifest.json').read_bytes())[edition]
    delta = (HERE / f'{edition}.bps').read_bytes()
    if sha(source) != record['parent_sha256'] or sha(delta) != record['bps_sha256']:
        raise ValueError(f'Base ou patch incorreto para {edition}')
    result = apply(delta, source)
    code = result[AREA:AREA + record['code_size']]
    if (sha(result) != record['rom_sha256'] or sha(code) != record['code_sha256']
            or result != attach(source, code)):
        raise ValueError(f'Alteração inesperada na ROM {edition}')
    return result


def build(folder, out):
    out.mkdir(exist_ok=True, parents=True)
    if any(out.iterdir()):
        raise ValueError('Use uma pasta de saída vazia')
    manifest = json.loads((HERE.parent / 'gen1-4-escadas-ligas/manifest.json').read_bytes())
    code = compile_code()
    result = {}
    for ed in ('Normal', 'Hard'):
        name = f'Pokemon-Journey-Gen1-4-{ed}.gba'
        src = (folder / name).read_bytes()
        if sha(src) != manifest[ed]['rom_sha256']:
            raise ValueError(f'Base do #221 incorreta para {ed}')
        dst = attach(src, code)
        delta = bps(src, dst)
        if apply(delta, src) != dst:
            raise ValueError('BPS divergente')
        (out / name).write_bytes(dst)
        (out / (ed + '.bps')).write_bytes(delta)
        result[ed] = dict(parent_sha256=sha(src), rom_sha256=sha(dst), bps_sha256=sha(delta),
                          code_size=len(code), code_sha256=sha(code))
    (out / 'manifest.json').write_text(json.dumps(result, indent=2) + '\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base221', type=Path)
    parser.add_argument('out', type=Path)
    args = parser.parse_args()
    build(args.base221, args.out)
