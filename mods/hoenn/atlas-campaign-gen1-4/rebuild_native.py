"""Rebuild the ARM payload from the original gameplay and approved migration sources."""
import argparse
from pathlib import Path
import re
import shutil
import struct
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / 'tools/hoenn'))
from atlas_campaign_gen1_4 import BASE, BACKGROUND, CODE, DIRECTORY, DOWNLOADS, MOVES, PAYLOAD_SHA, checked, manifest
from atlas_surf_background import LOOKUP
from prepare_atlas_approved_routes import migration_source


def approved_moves():
    name = 'Pokemon-Journey-Gen1-4-Normal.gba'
    atlas = manifest(DIRECTORY / 'validation.json')
    rom = checked((DOWNLOADS / name).read_bytes(), atlas['editions'][name]['rom_sha256'], name)
    ref = atlas['builds']['4']['blocks']['sJourneyPrunedRouteMoves']
    data = checked(rom[ref['offset']:ref['offset'] + ref['size']], ref['sha256'], 'save moves')
    ids = manifest(HERE / 'layouts.json')
    names = {v: k for k, v in ids.items()}
    return [[names[m], x, y, names[d], tx, ty] for m, x, y, d, tx, ty, elevation
            in struct.iter_unpack('<HBBHBBB3x', data[877 * 12:])], ids


def assemble(source, work):
    def tool(name, *args, data=None):
        return subprocess.run(['arm-none-eabi-' + name, *args], input=data, cwd=work,
                              stdout=subprocess.PIPE, check=True).stdout

    # Preserve the historical inlined geometry migrations in the same routine.
    moves, ids = approved_moves()
    load_save = source / 'src/load_save.c'
    text = migration_source(load_save.read_text(), moves, ids)
    c = work / 'load_save.c'
    c.write_text(text)
    raw = tool('cpp', '-iquote', str(source / 'src'), '-iquote', str(source / 'include'),
               '-Wno-trigraphs', '-DMODERN=1', '-DTESTING=0', '-DEMERALD', '-std=gnu17', str(c))
    raw = subprocess.run([source / 'tools/preproc/preproc', '-i', c, source / 'charmap.txt'],
                         cwd=source, input=raw, stdout=subprocess.PIPE, check=True).stdout
    cc1 = tool('gcc', '-print-prog-name=cc1').decode().strip()
    assembly = subprocess.run([cc1, '-quiet', '-fno-section-anchors', '-mthumb', '-mthumb-interwork',
                               '-O2', '-mabi=apcs-gnu', '-mtune=arm7tdmi', '-march=armv4t', '-std=gnu17',
                               '-o', '-', '-'], input=raw, stdout=subprocess.PIPE, check=True).stdout.decode()
    functions = '.arch armv4t\n.syntax unified\n.thumb\n'
    for key in ('JourneyPrunedRouteMove', 'CopyPartyAndObjectsFromSave'):
        start = assembly.index('\n' + key + ':') + 1
        end = assembly.index('\n', assembly.index('\t.size\t' + key + ',', start))
        functions += f'.align 2\n.thumb_func\n.global {key}\n.type {key}, %function\n' + assembly[start:end+1]
    (work / 'save.s').write_text(functions)
    tool('as', 'save.s', '-o', 'save.o')

    blocks = manifest(DIRECTORY / 'validation.json')['builds']['4']['blocks']
    runs = blocks['sAtlasBackground']['size'] // 5
    (work / 'background.c').write_text(
        'typedef unsigned short u16; typedef unsigned char u8,bool8; typedef int s32; typedef unsigned int u32;\n'
        '#define ARRAY_COUNT(a) (sizeof(a)/sizeof((a)[0]))\n#define FALSE 0\n'
        'struct __attribute__((packed)) JourneyAtlasBackgroundRun { u16 map; u8 y,left,right; };\n'
        f'extern const struct JourneyAtlasBackgroundRun sAtlasBackground[{runs}];\n' +
        LOOKUP.replace('static bool8', 'bool8'))
    tool('gcc', '-c', '-mthumb', '-mcpu=arm7tdmi', '-Os', '-o', 'background.o', 'background.c')

    # ARM7TDMI requires BX to switch state on long calls. Keep all four
    # argument registers intact and resolve Thumb bits from the authentic ELF.
    symbols = tool('readelf', '-Ws', '--wide', str(source / 'pokeemerald.elf')).decode()
    externs = {line.split()[-1] for obj in ('save.o', 'background.o')
               for line in tool('nm', '-u', obj).decode().splitlines()}
    addresses = {'sJourneyPrunedRouteMoves': BASE + MOVES, 'sAtlasBackground': BASE + BACKGROUND}
    gates = ['.syntax unified', '.arch armv4t']
    for name in sorted(externs - addresses.keys()):
        value, kind = re.findall(r'^\s*\d+: (\w+)\s+\d+\s+(\w+)\s+\w+\s+\w+\s+\d+\s+'
                                 + re.escape(name) + r'$', symbols, re.M | re.ASCII)[0]
        if kind == 'FUNC':
            gates.extend(['.balign 4', '.thumb', '.thumb_func', '.global ' + name, name + ':',
                          'bx pc', 'nop', '.arm', 'ldr ip, [pc]', 'bx ip', '.word 0x' + value])
        else:
            addresses[name] = int(value, 16)
    (work / 'calls.s').write_text('\n'.join(gates) + '\n')
    tool('as', 'calls.s', '-o', 'calls.o')
    (work / 'native.ld').write_text(
        f'SECTIONS {{ . = {BASE + CODE:#x}; .text : {{ *(.text*) *(.rodata*) }} }}\n' +
        ''.join(f'{name} = {addr:#x};\n' for name, addr in addresses.items()))
    tool('ld', '-T', 'native.ld', 'save.o', 'background.o', 'calls.o', '-o', 'native.elf')
    tool('objcopy', '-O', 'binary', 'native.elf', 'migration.bin')
    return checked((work / 'migration.bin').read_bytes(), PAYLOAD_SHA, 'rebuilt ARM payload')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('source', type=Path, help='compiled persistent-avatar source with ELF from #150')
    p.add_argument('output', type=Path)
    args = p.parse_args()
    source = args.source.resolve()
    expected = manifest(HERE.parent / 'persistent-avatar/validation.json')['elf_sha256']
    checked((source / 'pokeemerald.elf').read_bytes(), expected, 'persistent-avatar ELF')
    with tempfile.TemporaryDirectory() as work:
        rebuilt = assemble(source, Path(work))
    with args.output.open('xb') as out:
        out.write(rebuilt)
