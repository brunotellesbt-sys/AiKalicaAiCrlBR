"""Save at each idle #230 port, cold boot the new pair and walk both ways."""
from visitas import (AQUI, PORTS, A, B, FIELD, LEFT, RIGHT, UP, Regional, ZipFile, Path,
                     TemporaryDirectory, argparse, ctypes, digest, guest, json)

DOWN = 128
WALK = {LEFT: (UP, DOWN, 0, -1), RIGHT: (LEFT, RIGHT, -1, 0), UP: (RIGHT, LEFT, 1, 0)}


def old(core, old_rom, new_rom, out, ed, index):
    label, loc, xy, key = PORTS[index]
    row = dict(place=label, old=digest(old_rom), new=digest(new_rom))
    out.mkdir(exist_ok=True, parents=True)
    with TemporaryDirectory() as temp:
        save = Path(temp)/'leaf.sav'
        with ZipFile(AQUI / f'integracao-ia1-pos-210/provas/aberturas-{ed}.zip') as z:
            save.write_bytes(z.read('02/2.sav'))
        for first, rom in enumerate((old_rom, new_rom)):
            g = Regional(core, rom, save, Path(temp), FIELD)
            g.output, g.inputs, g.steps, g.meta = out, [], [], {}
            try:
                if first == 0:
                    g.fast_text()
                    g.warp(loc, *xy)
                    core.frames(140, 0)
                    save = out / f'{label}-230.sav'
                    row['input'] = g.save_continue(save)
                    row['state'] = g.progress()
                    g.photo(label+'-antes')
                    g.press(key, 1, 42)
                    g.press(A, 2, 90)
                    g.press(A, 2, 100)
                    assert guest(g) == 'BRENDAN' and not g.unlocked()
                    g.photo(label+'-duplicado')
                    row['commands_old'] = g.inputs
                else:
                    assert g.location() == loc and g.position() == xy and g.progress() == row['state']
                    g.photo(label+'-depois')
                    g.press(key, 12, 40)
                    assert g.position() == xy
                    g.press(A, 2, 90)
                    g.press(A, 2, 100)
                    assert guest(g) == '' and not g.unlocked()
                    g.photo(label+'-chamada')
                    g.press(A, 2, 100)
                    assert guest(g) == 'BRENDAN'
                    g.photo(label+'-visita')
                    g.press(B, 2, 90)
                    g.press(A, 2, 90)
                    assert g.unlocked() and guest(g) == ''
                    go, back, dx, dy = WALK[key]
                    g.press(go, 12, 44)
                    assert g.position() == (xy[0]+dx, xy[1]+dy), (label, g.position())
                    g.photo(label+'-saida')
                    g.press(back, 12, 44)
                    assert g.position() == xy and g.unlocked()
                    row['after'] = g.save_continue(out / f'{label}-novo.sav')
                    assert g.progress() == row['state'] and not g.c.read16(g.c.read32(0x030052d0)+0x9a)
                    g.photo(label+'-continue')
                    row['commands_new'] = g.inputs
            finally:
                core.stop()
    print(ed, label, 'OK', flush=True)
    return row


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('bridge')
    p.add_argument('old', type=Path)
    p.add_argument('roms', type=Path)
    p.add_argument('out', type=Path)
    p.add_argument('edition', choices=['Normal','Hard'])
    args = p.parse_args()
    core = ctypes.CDLL(args.bridge)
    core.read32.restype = ctypes.c_uint32
    core.image.restype = ctypes.c_void_p
    name = f'Pokemon-Journey-Gen1-4-{args.edition}.gba'
    dest = args.out / args.edition
    rows = [old(core, (args.old/name).resolve(), (args.roms/name).resolve(), dest, args.edition, i)
            for i in range(4)]
    (dest/'old.json').write_text(json.dumps(rows))
