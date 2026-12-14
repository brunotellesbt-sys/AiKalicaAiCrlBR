"""Inspect native story actors after the port visit. No story flags are injected."""
from visitas import PORTS, FIELD, Path, TemporaryDirectory, ZipFile, Regional, digest, ctypes, argparse, json

# Name, map, viewpoint, story actor ID.
SCENES = (
    ('rustboro', (0, 3), (15, 50), 14),
    ('lavaridge', (0, 12), (11, 15), 8),
    ('route119', (0, 34), (24, 32), 16),
    ('cerulean', (37, 3), (21, 2), 8),
    ('tower', (35, 89), (15, 5), 1),
    ('route22', (37, 41), (24, 5), 1),
    ('silph', (35, 53), (3, 6), 1),
    ('pallet', (37, 0), (20, 24), 5),
    ('route107', (0, 22), (2, 5), 10),
    ('route19', (37, 37), (2, 16), 14),
    # On Four Island the rival can start a cutscene immediately. Inspect it last.
    ('four', (37, 15), (7, 25), 10),
)


def inspect_profile(c, ed, rom, out, profile, hero, data):
    out.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory() as temp:
        save = Path(temp)/'port.sav'
        save.write_bytes(data)
        g = Regional(c, rom, save, save.parent, FIELD)
        g.output, g.inputs, g.steps, g.meta = out, [], [], {}
        try:
            before = g.progress()
            result = dict(save=digest(save), rom=digest(rom), scenes={})
            for label, loc, xy, local in SCENES:
                try:
                    g.warp(loc, *xy)
                except AssertionError:
                    # Loading an interior can take longer than the bridge's 210 frames.
                    c.frames(400, 0)
                    if g.location() != loc or g.position() != xy or (label != 'four' and not g.unlocked()):
                        g.photo(label + '-blocked')
                        raise RuntimeError((label, g.location(), g.position(), g.unlocked()))
                c.frames(90, 0)
                objects = {c.read8(a+8): c.read16(a+4) for a in range(0x02001590, 0x02001590+36*16, 36)
                           if c.read8(a) & 1}
                assert g.location() == loc and g.position() == xy and (g.unlocked() or label == 'four')
                assert before == g.progress() and before['protagonista'] == hero
                assert 0x3efd not in objects.values() and not c.read16(c.read32(0x030052d0)+0x9a)
                row = g.photo(label)
                row.update(unlocked=g.unlocked(), local=local, objects=objects, present=local in objects,
                           sha256=digest(out/(label+'.png')))
                result['scenes'][label] = row
            (out/'scenes.json').write_text(json.dumps(result, separators=(',',':')))
            print(ed, profile, [key for key, row in result['scenes'].items() if row['present']], flush=True)
        finally:
            c.stop()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('bridge')
    parser.add_argument('roms', type=Path)
    parser.add_argument('out', type=Path)
    parser.add_argument('edition', choices=['Normal','Hard'])
    args = parser.parse_args()
    c = ctypes.CDLL(args.bridge)
    c.read32.restype = ctypes.c_uint32
    c.image.restype = ctypes.c_void_p
    ed = args.edition
    rom = (args.roms/f'Pokemon-Journey-Gen1-4-{ed}.gba').resolve()
    with ZipFile(Path(__file__).with_name('visitas-'+ed+'.zip')) as z:
        for home in ('02', '18'):
            for hero in (2,1,3,4):
                profile = f'{home}-{hero}'
                port = PORTS[(hero-2)%4][0]
                data = z.read(f'perfis/{profile}/{port}.sav')
                inspect_profile(c, ed, rom, args.out/ed/profile, profile, hero, data)
