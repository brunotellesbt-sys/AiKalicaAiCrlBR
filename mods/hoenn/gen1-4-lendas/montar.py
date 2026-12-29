"""Five optional chapters and the Mossdeep signal, over Normal and Hard #361."""

import json
from hashlib import sha256
from pathlib import Path
from runpy import run_path
from struct import pack, unpack_from
from subprocess import check_output, run
import sys
from tempfile import TemporaryDirectory
from textwrap import wrap

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(HERE), str(ROOT / 'tools/porymap'), str(ROOT / 'tools/hoenn')]
from aplicar_edicoes import patch_events
from campanha import Campaign, pointer
from build_gen1_4_good_rod import EventScripts, RESULT, half, address
from build_gen1_4_third_rival import GCC_FLAGS
from capitulos import chapters, ACTORS

transform = run_path(str(HERE.parent / 'gen1-4-sem-bases/montar.py'))['transform']
encode = run_path(str(HERE.parent / 'gen1-4-dialogos-ingles/montar.py'))['encode']
# Unused tail of retired sTrainerSlides, after the map bank. Keep checks from #352.
CODE, SCRIPTS, TABLES, LIMIT = 0x125C000, 0x125C400, 0x1264000, 0x1269000
BASE = HERE.parent / 'gen1-4-mata-lago/manifest.json'


def install(data, edition):
    return transform(data, edition, False, HERE)


def parent(data, edition):
    return transform(data, edition, True, HERE)


def compile_code():
    with TemporaryDirectory() as tmp:
        elf, raw = Path(tmp) / 'cenas.elf', Path(tmp) / 'cenas.bin'
        run(
            [
                'arm-none-eabi-gcc',
                *GCC_FLAGS,
                '-Os',
                '-Wall',
                '-Werror',
                '-Wl,--build-id=none',
                '-Wl,-e,enter',
                f'-Wl,-Ttext={0x08000000+CODE:#x}',
                HERE / 'cenas.c',
                '-o',
                elf,
            ],
            check=True,
        )
        run(
            ['arm-none-eabi-objcopy', '-O', 'binary', '-j', '.text', '-j', '.rodata', elf, raw],
            check=True,
        )
        symbols = {
            name: int(value, 16) - 0x08000000
            for value, kind, name in (
                s.split() for s in check_output(['arm-none-eabi-nm', elf], text=True).splitlines()
            )
            if kind == 'T'
        }
        return raw.read_bytes(), symbols


def dialogue(text):
    # @ expands into the partner's name. Reserve the full seven columns.
    pages = []
    for paragraph in text.split('/'):
        lines = wrap(
            paragraph.replace('@', 'RRRRRRR'),
            width=26,
            break_long_words=False,
            break_on_hyphens=False,
        )
        pages.extend('|'.join(lines[i : i + 2]) for i in range(0, len(lines), 2))
    value = '¶'.join(pages).replace('RRRRRRR', '{STR_VAR_1}')
    return encode(value) + b'\xff'


class Scene(EventScripts):
    def __init__(self, symbols):
        super().__init__(SCRIPTS)
        self.native = symbols
        self.lines = {}

    def label(self, name):
        if name in self.labels:
            raise ValueError(name)
        super().label(name)

    def begin(self, name, face=True):
        self.label(name)
        self.raw('6a 5a' if face else '6a')

    def go(self, name):
        self.jump('05', name)

    def text_id(self, text, name=None):
        return self.lines.setdefault(text, name or ('text', len(self.lines)))

    def say(self, text):
        self.message(self.text_id(text))

    def ask(self, text, no):
        self.jump('0f 00', self.text_id(text))
        self.raw('09 05 68')
        self.eq(RESULT, 0, no)

    def flag(self, number, target, yes=True):
        self.raw(b'\x2b' + half(number))
        self.jump('06 01' if yes else '06 00', target)

    def set(self, var, value):
        self.raw(b'\x16' + half(var, value))

    def sound(self, se, delay=28):
        self.raw(b'\x2f' + half(se) + b'\x28' + half(delay))

    def cry(self, dex):
        self.raw(b'\xa1' + half(dex, 0) + b'\xc5')

    def enter(self, gfx, x, y, direction=8, slot=1, alt=None):
        # 0,1,2 are chapter roles. Remaining values are native graphics IDs.
        ax, ay = alt or (x, y)
        for i, arg in enumerate((gfx, x + 256 * y, ax + 256 * ay, 0xE0 + slot + 256 * direction)):
            self.set(0x8004 + i, arg)
        self.jump('23', self.native['enter'] | 1)
        self.raw('28 0c 00')

    def leave(self):
        self.jump('23', self.native['leave'] | 1)

    def end(self, line=None):
        if line:
            self.say(line)
        self.go('exit')

    def finish(self):
        self.label('exit')
        self.leave()
        self.raw('6c 02')
        for text, key in self.lines.items():
            self.label(key)
            self.raw(dialogue(text))
        return self.resolve()


def prepare(data, ed, compiled):
    from gen1_4_stability import check_battles

    if sha256(data).hexdigest() != json.loads(BASE.read_bytes())[ed]['rom_sha256']:
        raise ValueError('Use the #361 ' + ed + ' ROM')
    check_battles(data)
    if any(data[CODE:LIMIT]):
        raise ValueError('Story space occupied')
    code, symbols = compiled
    s = Scene(symbols)
    chapters(s)
    scripts = s.finish()
    if CODE + len(code) > SCRIPTS or SCRIPTS + len(scripts) > TABLES:
        raise ValueError('Script bank overflow')
    out = bytearray(data)
    out[CODE : CODE + len(code)] = code
    out[SCRIPTS : SCRIPTS + len(scripts)] = scripts

    # Keep the scientist's original script, gates, puzzle and single ticket.
    old = data.index(
        dialogue('The same pulse came back! Take this to investigate.'), 0x4E9900, 0x4E9F80
    )
    ref = data.index(b'\x0f\x00' + address(old), 0x4E9900, old) + 2
    out[ref : ref + 4] = address(s.labels['pulse'])

    game = Campaign(data)
    # Record the first visit to Cerulean Cave after the rescue. Return to
    # the original transition (including the cave's normal entrance effect).
    p = pointer(data, game.headers[35, 72] + 8)
    if data[p : p + 6] != bytes.fromhex('03 89 45 33 08 00'):
        raise ValueError('Cerulean transition changed')
    out[p + 1 : p + 5] = address(s.labels['cave'])

    # Expand the object arrays, then apply their locations with the project API.
    cursor = TABLES
    by_map = {}
    for name, key, x, y, gfx, move in ACTORS:
        by_map.setdefault(key, []).append((name, x, y, gfx, move))
    for key, additions in by_map.items():
        oldmap = game.map(key)
        e = pointer(data, game.headers[key] + 4)
        objs = [data[p : p + 24] for p in game.offsets[key, 'object_events']]
        if any(o[0] >= 0xE1 for o in objs):
            raise ValueError('Reserved cast ID in use')
        free = iter(i for i in range(1, 65) if all(obj[0] != i for obj in objs))
        occupied = {
            (o['x'], o['y'])
            for name in ('object_events', 'warp_events', 'bg_events', 'coord_events')
            for o in oldmap[name]
        }
        info, grid, *_ = game.layout(game.lids[key])
        for name, x, y, gfx, move in additions:
            (cell,) = unpack_from('<H', grid, 2 * (y * info['width'] + x))
            if (x, y) in occupied or cell & 0xC00 or cell >> 12 == 1:
                raise ValueError((name, hex(cell)))
            occupied.add((x, y))
            objs.append(
                pack(
                    '<BHBhhBBBxHHIHxx',
                    next(free),
                    gfx,
                    0,
                    0,
                    0,
                    cell >> 12,
                    move,
                    0,
                    0,
                    0,
                    0x08000000 + s.labels[name],
                    0,
                )
            )
        if len(objs) > 64 or cursor + len(objs) * 24 > LIMIT:
            raise ValueError('Object bank overflow')
        out[e] = len(objs)
        out[e + 4 : e + 8] = address(cursor)
        out[cursor : cursor + 24 * len(objs)] = b''.join(objs)
        cursor += 24 * len(objs)
    project = Campaign(bytes(out))
    for key, additions in by_map.items():
        saved = project.map(key)
        for row, (_, x, y, _, _) in zip(
            saved['object_events'][-len(additions) :], additions, strict=True
        ):
            row.update(x=x, y=y)
        patch_events(out, project, key, saved)
    check_battles(out)
    return bytes(out)


def build(source, output):
    import migrar

    originals = migrar.pair(source)
    compiled = compile_code()
    final = {ed: prepare(data, ed, compiled) for ed, data in originals.items()}
    with TemporaryDirectory() as tmp:
        old, new = Path(tmp) / 'old', Path(tmp) / 'new'
        migrar.export(old, originals)
        migrar.export(new, final)
        changes = migrar.differences(old, new)
        game = Campaign(originals['Normal'])
        allowed = {
            f'data/maps/{game.names[k]}/{f}'
            for _, k, *_ in ACTORS
            for f in ('map.json', 'scripts.inc')
        }
        unexpected = changes - allowed - {'journey/origem.json'}
        if unexpected:
            raise ValueError(sorted(unexpected))
        migrar.save_pair(output, originals, final, changes, new)


if __name__ == '__main__':
    build(*map(Path, sys.argv[1:]))
