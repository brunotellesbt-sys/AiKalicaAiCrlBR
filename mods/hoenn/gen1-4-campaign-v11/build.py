"""Rebuild the integrated Gen 1–4 campaign from #161 or install its BPS."""
import argparse
import csv
from pathlib import Path
from runpy import run_path
import struct
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / 'Aqui/integracao-ia1-pos-166'))
from lavender_campanha import BASE, Fields, LOADERS, MOVES, TRAINERS, WATER, pointer
from build_gen1_4_good_rod import sha
from build_gen1_4_wishstar_clue import correct
from build_gen1_4_rival_team_fix import apply_release, checked, manifest, prepare, repair_teams
from prepare_lavender_save_migration import PROOF, PROOF_SHA, SHORES_SHA

BANK = 0x1ffda50  # Atlas graphics retired by #178, after the 1,585 legacy rows.


def tables(rom):
    view = Fields(rom)
    spans = []
    for path, digest in [(PROOF, PROOF_SHA), (PROOF.with_name('enseadas.tsv'), SHORES_SHA)]:
        checked(path.read_bytes(), digest, path.name)
        with path.open() as stream:
            for row in csv.DictReader(stream, delimiter='\t'):
                spans.append((row['mapa'], int(row['y']), int(row['x_inicio']), int(row['x_fim_exclusivo']),
                              row['destino'], int(row['x_destino']), int(row['y_destino'])))
    maps = set()
    for origin, (_, name, x, y) in TRAINERS.items():
        maps.update((origin, name))
        events = pointer(rom, view.headers[name] + 4)
        actor = pointer(rom, events + 4)
        if rom[events] != 1 or struct.unpack_from('<hh', rom, actor + 4) != (x, y):
            raise ValueError(f'Nadador inesperado em {name}')
        facing = rom[0x55fb48 + rom[actor + 9]]
        tx, ty = (x - 1, y) if facing in (1, 2) else (x, y + 1)
        spans.append((name, y, x, x + 1, name, tx, ty))
    rows = bytearray()
    covered, targets = set(), set()
    for name, y, left, end, dest, tx, ty in spans:
        mid = view.identity[name]
        cells = {(mid, x, y) for x in range(left, end)}
        if not cells or cells & covered or view.word(dest, tx, ty) != WATER:
            raise ValueError(f'Intervalo ou destino inválido em {name}')
        covered.update(cells)
        targets.add((view.identity[dest], tx, ty))
        rows.extend(struct.pack('<HBBBxBBBB', mid, y, left, end, tx, ty, *divmod(view.identity[dest], 256)))
    historical = set(struct.iter_unpack('<4xHBB4x', rom[MOVES:MOVES + 1585 * 12]))
    if len(covered) != 2194 or len(maps) != 6 or covered & (targets | historical):
        raise ValueError('Cobertura incompleta ou resgates encadeados')
    return rows, b''.join(bytes(divmod(view.identity[n], 256)) for n in sorted(maps))


def migrate(campaign, edition):
    rooms = run_path(str(HERE.parent / 'gen1-4-fiery-victory/interiores.py'))
    area = run_path(str(HERE.parent / 'gen1-4-lavender-habitats/build.py'))
    decorated = rooms['build'](campaign, edition)
    habitats, _ = area['build'](edition, decorated)
    clues = manifest('gen1-4-wishstar-clue/interiores-area')[edition]
    checked(habitats, clues['input_sha256'], '#185')
    rom = checked(correct(habitats)[0], clues['output_sha256'], '#187')
    if any(pointer(rom, loader) != 0x915cb8 for loader in LOADERS) or struct.pack('<I', BASE + BANK) in rom:
        raise ValueError('Banco de gráficos ainda em uso')
    rows, maps = tables(rom)
    with TemporaryDirectory() as temp:
        folder = Path(temp)
        (folder / 'rows.bin').write_bytes(rows)
        (folder / 'maps.bin').write_bytes(maps)
        subprocess.run(['arm-none-eabi-as', '-o', 'rescue.o', HERE / 'lavender.s'], cwd=folder, check=True)
        subprocess.run(['arm-none-eabi-objcopy', '-O', 'binary', '-j', '.text', 'rescue.o', 'rescue.bin'],
                       cwd=folder, check=True)
        code = (folder / 'rescue.bin').read_bytes()
    if code[0x100:0x100 + len(rows)] != rows or len(code) > 0x2400:
        raise ValueError('Tabela compilada divergente')
    output = bytearray(rom)
    output[BANK:BANK + len(code)] = code
    for at, original, replacement in (
        (0x187f80, '0112ff09', struct.pack('<I', BASE + BANK + 1)),
        (0x188d38, '0928', b'\x0a\x28'),   # Continue, old version <= 10
        (0x18901a, '00d1', b'\xc0\x46'),   # dispatch every unmoved map to refresh
        (0x18947c, '8112ff09', struct.pack('<I', BASE + BANK + 0x81)),
        (0x189030, '0a21', b'\x0b\x21'),   # finish the migration once
        (0x1a2a64, '0821', b'\x0b\x21'),   # new games
    ):
        if rom[at:at + len(replacement)] != bytes.fromhex(original):
            raise ValueError(f'Instrução inesperada em {at:#x}')
        output[at:at + len(replacement)] = replacement
    return bytes(output)


def build(public, edition):
    _, campaign = prepare(public, edition)
    record = manifest('gen1-4-rival-team-fix')[edition]['campanha']
    checked(campaign, record['input_sha256'], '#183 input')
    return migrate(checked(repair_teams(campaign), record['output_sha256'], '#183'), edition)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('edition', choices=['Normal', 'Hard'])
    parser.add_argument('public', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--rebuild', action='store_true')
    args = parser.parse_args()
    ref = manifest(HERE.name)[args.edition]
    public = checked(args.public.read_bytes(), ref['parent_sha256'], '#161')
    if args.rebuild:
        result = checked(build(public, args.edition), ref['rom_sha256'], 'v11')
    else:
        result = apply_release(public, HERE.name, ref['patch'], ref['patch_sha256'], ref['rom_sha256'])
    with args.output.open('xb') as out:
        out.write(result)
    print(sha(result), args.output)
