"""Require continuous Surf from a #253 river battery. A controller check, not a release seal."""
import ctypes
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from costa import Coast, REVERSE, RIVER, ROUTES, routes
from travessias import Campaign, FIELD, HERE, Voyage, badges, bridge, digest

ARCHIVE = 'c9235edca4fbeefafb6696fc510e32b619cb06c4d572ffac8ecf88a775c1d95f'


def verify(core, rom, seed, out):
    out.mkdir(parents=True)
    data = rom.read_bytes()
    with TemporaryDirectory() as tmp:
        file = Path(tmp)/'rio.sav'
        file.write_bytes(seed)
        try:
            game = Voyage(core, rom, file, Path(tmp), FIELD)
            game.table, game.coast = Campaign(rom).symbols(), Coast(data)
            game.out, game.track, game.buttons, game.steps = out, [], [], []
            game.files, game.saves, game.atlas = {}, {}, {}
            game.version = game.var(0x40DC)
            assert game.version >= 13
            game.observe(RIVER)
            assert badges(game) == [0, 0, 0]
            game.snap('inicio')
            try:
                plan = routes(game.coast)
            except ValueError:
                game.press(32, 60, 42)
                game.snap('oeste')
                raise
            for name, path in plan.items():
                game.travel(path)
                game.observe(ROUTES[name][1])
                game.chart(name)
                game.resume(name)
                game.travel(''.join(REVERSE[k] for k in reversed(path)))
                game.observe(RIVER)
                game.chart('volta-' + name)
                game.resume('volta-' + name)
                assert badges(game) == [0, 0, 0]
            report = dict(rom=digest(data), seed=digest(seed), routes=plan, files=game.files,
                          steps=game.steps, track=game.track, buttons=game.buttons,
                          saves=game.saves, atlas=game.atlas)
            (out/'ligacao.json').write_text(json.dumps(report, indent=1)+'\n')
        finally:
            core.stop()


def main(library, roms, output):
    if not __debug__:
        raise RuntimeError('Execute sem -O')
    core = bridge(Path(library))
    core.read32.restype = ctypes.c_uint32
    archive = HERE/'provas.zip'
    assert digest(archive.read_bytes()) == ARCHIVE
    errors = []
    with ZipFile(archive) as z:
        for ed in ('Normal', 'Hard'):
            rom = Path(roms).resolve()/f'Pokemon-Journey-Gen1-4-{ed}.gba'
            for case in ('sem', 'com'):
                try:
                    verify(core, rom, z.read(f'{ed}/{case}/rio.sav'), Path(output)/ed/case)
                except (ValueError, AssertionError) as exc:
                    errors.append(f'{ed}/{case} – {exc!r}')
    if errors:
        raise SystemExit('\n'.join(errors))


if __name__ == '__main__':
    main(*sys.argv[1:])
