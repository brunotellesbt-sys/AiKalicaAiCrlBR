"""Build the two private integrated campaign cartridges from the public #161 downloads."""
import argparse
import json
import struct
import subprocess
import tempfile
from pathlib import Path

from lavender_campanha import ROOT, build
from build_gen1_4_third_rival import compose
from build_gen1_4_good_rod import apply, coast_candidate, sha

PACKS = ROOT / 'mods/hoenn'


def checked_patch(source, folder, filename, patch_hash, result_hash):
    patch = (folder / filename).read_bytes()
    if sha(patch) != patch_hash:
        raise ValueError(f'BPS inesperado em {filename}')
    result = apply(patch, source)
    if sha(result) != result_hash:
        raise ValueError(f'Saída inesperada em {filename}')
    return result


def separate_circuit_save(rom):
    # Keep #174 field script pointers, trainer entries and existing saves valid.
    bank = 0x4e9800
    with tempfile.TemporaryDirectory() as directory:
        obj = Path(directory) / 'save.o'
        binary = obj.with_suffix('.bin')
        subprocess.run(['arm-none-eabi-as', '-o', obj, Path(__file__).with_name('circuito-save.s')], check=True)
        subprocess.run(['arm-none-eabi-objcopy', '-O', 'binary', '-j', '.text', obj, binary], check=True)
        code = binary.read_bytes()
    result = bytearray(rom)
    assert len(code) <= 0x800 and rom[bank:bank + len(code)] == bytes(len(code))
    result[bank:bank + len(code)] = code
    for location, routine in ((0x4e810c, 0), (0x4e822c, 0), (0x4e83dc, 0), (0x4e8130, 0x10)):
        expected = 0x0811e535 if routine else 0x0811e4a1
        assert struct.unpack_from('<I', rom, location)[0] == expected
        struct.pack_into('<I', result, location, 0x08000001 + bank + routine)
    # Replace the single call to JourneyRestoreAvatarOnContinue with a wrapper
    # that first calls the original function, then migrates the #174 save tag.
    call = 0x1a7fde
    assert rom[call:call + 4] == bytes.fromhex('caf789fa')
    delta = bank + 0x24 - (call + 4)
    assert 0 <= delta < 0x400000 and delta % 2 == 0
    struct.pack_into('<HH', result, call, 0xf000 | (delta >> 12), 0xf800 | ((delta >> 1) & 0x7ff))
    return result


def assemble(public, edition):
    coast = coast_candidate(public, edition)
    folder = PACKS / 'gen1-4-dewford-training'
    shop = json.loads((folder / 'validation.json').read_bytes())[edition]
    if sha(public) != shop['parent_sha256'] or sha(coast) != shop['coast_169']['parent_sha256']:
        raise ValueError('Edição ou base divergente')
    counter = checked_patch(public, folder, edition + '.bps', shop['patch_sha256'], shop['rom_sha256'])
    coastal_shop = compose(public, coast, counter)
    lavender, report = build(coastal_shop, edition)
    folder = PACKS / 'gen1-4-third-rival'
    circuit = json.loads((folder / 'validation.json').read_bytes())['editions'][edition]
    assert sha(coast) == circuit['input_sha256']
    field_events = checked_patch(coast, folder, circuit['patch'], circuit['patch_sha256'], circuit['output_sha256'])
    folder = PACKS / 'gen1-4-four-island'
    island = json.loads((folder / 'validation.json').read_bytes())[edition]
    assert sha(coast) == island['parent_sha256']
    harbor = checked_patch(coast, folder, edition + '.bps', island['patch_sha256'], island['rom_sha256'])
    common = compose(coast, field_events, lavender)
    combined = separate_circuit_save(compose(coast, common, harbor))
    report.update(publico=sha(public), costa=sha(coast), dewford=sha(coastal_shop), lavender=sha(lavender),
                  vara_e_rival=sha(field_events), four_island=sha(harbor), rom_sha256=sha(combined))
    return combined, report


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('edition', choices=['Normal', 'Hard'])
    parser.add_argument('public', type=Path)
    parser.add_argument('rom', type=Path)
    parser.add_argument('--rebuild', action='store_true', help='Recompilar a candidata com GNU Arm')
    parser.add_argument('--report', type=Path)
    args = parser.parse_args()
    pack = PACKS / 'gen1-4-lavender-campaign'
    manifest = json.loads((pack / 'validation.json').read_bytes())[args.edition]
    public = args.public.read_bytes()
    if sha(public) != manifest['parent_sha256']:
        parser.error('Edição ou versão pública incorreta')
    if args.rebuild:
        rom, report = assemble(public, args.edition)
        if sha(rom) != manifest['rom_sha256']:
            parser.error('A montagem diverge do manifesto')
    else:
        rom = checked_patch(public, pack, manifest['patch'], manifest['patch_sha256'], manifest['rom_sha256'])
        report = manifest
    with args.rom.open('xb') as stream:
        stream.write(rom)
    if args.report:
        args.report.write_text(json.dumps(report, indent=2) + '\n')
    print(sha(rom), args.rom)
