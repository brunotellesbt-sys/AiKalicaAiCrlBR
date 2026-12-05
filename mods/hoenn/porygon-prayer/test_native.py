"""Exercise the quest using A, B, direction buttons and battery saves in mGBA."""
import argparse
import ctypes
import hashlib
import json
import os
from pathlib import Path

from build import CENTER, HALL

# Thumb entry of the field callback shared by both supported source revisions.
FIELD_ENTRY = bytes.fromhex('084bdb7b00b57f2b03d8fff7a7ff01bc')
CONTEXT = 0x030017d0
BUTTONS = {'up': 64, 'down': 128, 'left': 32, 'right': 16}
SAVE1 = 0x030052cc
OBJECTS = 0x02001590


class Run:
    def __init__(self, core, rom, save, folder):
        self.c, self.rom, self.folder = core, rom, folder
        image = rom.read_bytes()
        if image.count(FIELD_ENTRY) != 1:
            raise ValueError('Could not uniquely locate the field callback')
        self.field = 0x08000001 + image.index(FIELD_ENTRY)
        self.boot(save)

    def boot(self, save):
        copy = self.folder / 'loaded.sav'
        copy.write_bytes(save.read_bytes())
        assert self.c.start(os.fsencode(self.rom)) and self.c.load_save(os.fsencode(copy))
        for n, k in [(480,0), (1,8), (40,0), (1,8), (200,0), (1,8), (140,0),
                     (1,1), (170,0), (1,1), (270,0)]:
            self.c.frames(n, k)
        assert self.c.read32(0x030067d8) == self.field

    def var(self, n):
        return self.c.read16(self.c.read32(SAVE1) + 0x2198 + 2*(n-0x4000))

    def flag(self, n):
        return bool(self.c.read8(self.c.read32(SAVE1) + 0x1e30 + n//8) & (1 << (n%8)))

    def location(self):
        save = self.c.read32(SAVE1)
        return self.c.read8(save+4), self.c.read8(save+5)

    def position(self):
        return self.c.read16(OBJECTS+16)-7, self.c.read16(OBJECTS+18)-7

    def press(self, key, hold=2, wait=42):
        self.c.frames(hold, key)
        self.c.frames(wait, 0)

    def unlocked(self):
        return self.c.read32(0x030067d8) == self.field and self.c.read8(CONTEXT-3) == 2

    def warp(self, location, x, y):
        # Only the starting position for each test leg is prepared. The quest
        # dispatches through the actual map events and writes its own state.
        import struct
        assert self.unlocked()
        payload = bytes([0x39, *location, 255]) + struct.pack('<HH', x, y) + bytes([0x27, 2])
        self.c.write32(CONTEXT, 0x100)
        for i, value in enumerate(payload):
            self.c.write8(CONTEXT+16+i, value)
        self.c.write32(CONTEXT+8, CONTEXT+16)
        self.c.write8(CONTEXT-4, 1)
        self.c.write8(CONTEXT-3, 0)
        self.c.frames(210, 0)
        assert self.location() == location and self.position() == (x,y) and self.unlocked()

    def interact(self, face, expected, key=1):
        self.press(BUTTONS[face], 2, 16)
        self.press(1, 2, 75)
        for _ in range(65):
            if self.unlocked():
                break
            self.press(key, 2, 52)
        assert self.var(0x4083) == expected and self.unlocked(), (self.position(), self.location(), self.var(0x4083), expected)

    def resume_walk(self):
        # Campaign batteries can receive a Match Call or encounter a wild mon.
        # Close field dialogue or choose RUN in the native battle menu.
        for _ in range(100):
            if self.unlocked():
                return
            if self.c.read32(0x030067d8) == 0x080853fd:
                self.press(2)
                self.press(16, wait=12)
                self.press(128, wait=12)
                self.press(1, wait=110)
            else:
                self.press(2, wait=80)
        raise AssertionError(('Field controls did not return', self.location(), self.position()))

    def walk(self, direction, count):
        key = BUTTONS[direction]
        for _ in range(count):
            start = self.position()
            for _ in range(6):
                self.c.frames(4, key)
                if self.position() != start:
                    break
            self.c.frames(18, 0)
            self.resume_walk()
            assert self.position() != start and self.unlocked(), (direction, start, self.position(), self.visible(), self.c.read8(CONTEXT-4))

    def visible(self):
        ids = set()
        for i in range(16):
            obj = OBJECTS + 36*i
            if self.c.read8(obj) & 1:
                ids.add(self.c.read8(obj+8))
        return ids

    def save_continue(self, path):
        # The PokéNav adds a row on some batteries. Identify the rendered SAVE
        # label independently of the cursor and the trainer's name.
        from PIL import Image
        def menu():
            data = ctypes.string_at(self.c.image(), 240*160*4)
            return Image.frombytes('RGBA', (240,160), data).convert('RGB')
        def cursor(image):
            return next(i for i in range(8) if image.getpixel((177,24+16*i)) == (99,99,99))
        self.press(8, wait=90)
        image = menu()
        label = '801629261450c735795c34ebcd119153888ee8c58c75048a0d92b146e93e1774'
        target = next(i for i in range(8) if hashlib.sha256(
            image.crop((184,17+16*i,223,30+16*i)).tobytes()).hexdigest() == label)
        row = cursor(image)
        for _ in range(abs(target-row)):
            self.press(128 if row < target else 64, 1, 12)
        assert cursor(menu()) == target
        for wait in (120,150,700):
            self.press(1, wait=wait)
        assert self.c.export_save(os.fsencode(path))
        before = self.location(), self.position(), self.var(0x4083), self.var(0x405f)
        self.c.stop()
        self.boot(path)
        after = self.location(), self.position(), self.var(0x4083), self.var(0x405f)
        assert before == after, (before, after)
        return hashlib.sha256(path.read_bytes()).hexdigest()


def exercise(lib, rom, battery, folder, negative=False):
    run = Run(lib, rom, battery, folder)
    try:
        assert run.var(0x4083) == 0
        protagonist = run.var(0x405f)
        previously_caught = run.flag(0x1b32)
        run.warp(CENTER, 9, 4)
        if negative:
            assert run.var(0x40fe) < 7
            run.interact('up', 0)
            run.warp(HALL, 13, 17)
            assert 1 not in run.visible()
            return {'galactic': run.var(0x40fe), 'quest': run.var(0x4083)}
        assert run.var(0x40fe) == 7
        run.interact('up', 0, key=2)
        run.interact('up', 1)
        run.warp(HALL, 13, 17)
        assert 1 in run.visible()
        run.interact('up', 2)
        # Walk the hall to each memory and the audience. Avoid the four
        # chamber entrances and remain in the same physical map.
        run.walk('left', 7)
        run.walk('up', 4)
        run.interact('up', 3)
        mid = run.save_continue(folder/'memories.sav')
        run.walk('right', 9)
        run.walk('up', 6)
        assert 3 in run.visible()
        run.interact('up', 4)
        run.walk('down', 2)
        run.walk('left', 5)
        run.interact('up', 5)
        assert run.location() == CENTER and run.position() == (8,5)
        run.c.frames(160,0)
        assert {5,7} <= run.visible()
        # Try the wrong note and then solve middle-left-right. The console
        # keys sit at x=4,5,6 across the counter, accessible from y=4.
        run.walk('left', 4)
        run.walk('up', 1)
        run.interact('up', 5)
        run.walk('right', 1)
        run.interact('up', 6)
        notes = run.save_continue(folder/'notes.sav')
        run.walk('left', 1)
        run.interact('up', 7)
        run.walk('right', 2)
        run.interact('up', 8)
        assert {5,6} <= run.visible() and 7 not in run.visible()
        final = run.save_continue(folder/'ending.sav')
        assert run.flag(0x1b32) == previously_caught
        run.warp(HALL, 11, 9)
        assert 6 in run.visible()
        run.interact('up', 8)
        run.warp((97, 30), 14, 4)
        assert (1 in run.visible()) != previously_caught
        assert run.var(0x405f) == protagonist
        return dict(galactic=7, protagonist=protagonist, previous_arceus_capture=previously_caught, stages=list(range(9)),
                    rejected_first_note=True, saved_after_second_memory=mid,
                    saved_after_first_note=notes, ending_save=final, original_encounter_visible=1 in run.visible())
    finally:
        lib.stop()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('library', type=Path)
    parser.add_argument('rom', type=Path)
    parser.add_argument('save', type=Path)
    parser.add_argument('out', type=Path)
    parser.add_argument('--negative', action='store_true')
    args = parser.parse_args()
    args.out.mkdir(exist_ok=True, parents=True)
    core = ctypes.CDLL(str(args.library.resolve()))
    core.image.restype = ctypes.c_void_p
    result = exercise(core,args.rom.resolve(),args.save.resolve(),args.out.resolve(),args.negative)
    result.update(rom_sha256=hashlib.sha256(args.rom.read_bytes()).hexdigest(),
                  source_save_sha256=hashlib.sha256(args.save.read_bytes()).hexdigest())
    (args.out/'result.json').write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps(result))
