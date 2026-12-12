"""Check #180 and #158 batteries against the complete campaign, including the second Continue."""
import argparse
import ctypes
from hashlib import sha256
import json
from pathlib import Path
import struct
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from campanha_nativa import FIELD, ROOT, Run
from test_lavender_save_migration import latest_save_block, HERE as PROOF
from verify_atlas_approved_routes import DIRECTORY, SAVES
sys.path.insert(0, str(ROOT / 'mods/hoenn/gen1-4-dewford-ivs'))
from test_services import Services

VERSION = 0x2198 + 2 * 0xdc


def check_case(core, rom, folder, name, raw, version, location, position, surf, target=11):
    before = latest_save_block(raw)
    assert struct.unpack_from('<H', before, VERSION)[0] == version
    seed = folder / 'input.sav'
    seed.write_bytes(raw)
    saved = folder / 'v11.sav'
    run = Run(core, rom, seed, folder, FIELD)
    try:
        def check_field():
            state = (list(run.location()), list(run.position()), run.var(0x40dc), bool(core.read8(0x02001560) & 8))
            assert state == (location, position, target, surf), (name, state)
            if surf:
                x, y = position
                cell = core.read32(0x03002618) + 2 * ((y + 7) * core.read32(0x03002610) + x + 7)
                assert core.read16(cell) == 0x112b, (name, hex(core.read16(cell)))

        check_field()
        # The v9 batteries require confirmation of the native overwrite prompt.
        digest = Services(run).save_and_continue(saved)
        check_field()
        after = latest_save_block(saved.read_bytes())
        assert struct.unpack_from('<H', after, VERSION)[0] == target
        assert list(struct.unpack_from('<hhBB', after)) == position + location
        assert before[0x1e30:0x2198] == after[0x1e30:0x2198], (name, 'flags')
        return dict(origem=version, antes=sha256(raw).hexdigest(), depois=digest, mapa=location,
                    xy=position, surf=surf, flags_preservadas=len(after[0x1e30:0x2198]))
    finally:
        core.stop()


def replay(edition, library, rom, target=11):
    ref = ROOT / 'mods/hoenn/gen1-4-campaign-v11/validation.json'
    digest = sha256(rom.read_bytes()).hexdigest()
    if target == 12:
        ref = ROOT / 'mods/hoenn/gen1-4-surf-v12/manifest.json'
    assert digest == json.loads(ref.read_bytes())[edition]['rom_sha256']
    core = ctypes.CDLL(str(library.resolve()))
    core.image.restype = ctypes.c_void_p
    expected = json.loads((PROOF / f'{edition}-v11.json').read_bytes())['cases']
    cases = {}
    with TemporaryDirectory() as temp, ZipFile(PROOF / 'baterias-v10.zip') as archive:
        folder = Path(temp)
        for name, row in expected.items():
            raw = archive.read(f'{edition}/{name}.sav')
            assert sha256(raw).hexdigest() == row['before_sha256']
            cases[name] = check_case(core, rom, folder, name, raw, 10, row['map'], row['xy'], row['surf'], target)
        for lane, (_, (location, xy)) in SAVES.items():
            raw = (DIRECTORY / ('v9.sav' if lane == 'E' else f'v9-{lane}.sav')).read_bytes()
            cases[lane] = check_case(core, rom, folder, lane, raw, 9, location, xy, True, target)
    assert len(cases) == 18
    return dict(rom_sha256=digest, casos=cases)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('edition', choices=['Normal', 'Hard'])
    for name in ('library', 'rom', 'output'):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    args.output.write_text(json.dumps(replay(args.edition, args.library, args.rom), indent=2) + '\n')
