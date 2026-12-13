"""Observe real field, GPS, menus, waves, collisions and two Surf battle phases."""
import json
from pathlib import Path
import struct
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(HERE.parent / 'lua'))
from campanha import bridge, record, FIELD, AVATAR, MOON
from percurso import round_trip, ISLAND, CHANNEL, Run, digest
from encontros import probe

MODS = ROOT / 'mods/hoenn'


class Campaign:
    identities = {ISLAND: 0x6006, CHANNEL: 0x5A00, 'JourneyRoute12Shipyard': 0x4C11}

    def __init__(self, rom):
        self.data = rom.read_bytes()
        self.layouts = {}
        for name, key in self.identities.items():
            group, number = divmod(key, 256)
            bank = self.ptr(0x1516C90 + 4*group)
            head = self.ptr(bank + 4*number)
            self.layouts[name] = self.ptr(head)

    def ptr(self, offset):
        pointer, = struct.unpack_from('<I', self.data, offset)
        assert 0x08000000 <= pointer < 0x0A000000
        return pointer - 0x08000000

    def word(self, name, x, y):
        layout = self.layouts[name]
        width, height = struct.unpack_from('<II', self.data, layout)
        assert 0 <= x < width and 0 <= y < height
        return struct.unpack_from('<H', self.data, self.ptr(layout + 12) + 2*(width*y+x))[0]

    def symbols(self):
        # Addresses of the linked campaign. Do not borrow callbacks from the #220 ELF.
        values = dict(CB2_Overworld=FIELD & ~1, gPlayerAvatar=AVATAR, gMapHeader=0x02001AA0, gTotalCameraPixelOffsetY=0x030025F2,
                      gMain=0x030067D4, sNumStartMenuActions=0x0203AEAE, sCurrentStartMenuActions=0x0203AEA0,
                      sStartMenuItems=0x09091950, StartMenuWorldMapCallback=0x0821E0E8,
                      sStartMenuCursorPos=0x0203AE9C, CB2_JourneyWorldMap=0x0817AAC4,
                      sJourneyWorldMap=0x02009A78, gBattlersCount=0x020000CC, gBattleOutcome=0x02000148,
                      gBattleTypeFlags=0x020000C8, gActionSelectionCursor=0x02000360,
                      gBattlerControllerFuncs=0x030024FC, BattleMainCB2=0x080853FC)
        values.update({name + '_Layout': offset + 0x08000000 for name, offset in self.layouts.items()})
        return {**{k: (v, 0) for k, v in values.items()}, 'PlayerHandleChooseAction': (0x0805ECCC, 192),
                'gBattleMons': (0x020003D4, 560)}


def run(parent, rom, library, ed, output):
    out = output / ed
    meta = json.loads((MODS / 'gen1-4-lavender-lunar/manifest.json').read_bytes())[ed]
    assert digest(rom) == meta['rom_sha256'] and digest(parent) == meta['parent_sha256']
    record(parent, library, ed, out, MODS / 'gen1-4-golpes-iniciais/rivais/manifest.json')
    proof = json.loads((out / 'campanha.json').read_bytes())
    view = Campaign(rom)
    table = view.symbols()
    core = bridge(library)
    report = dict(edition=ed, rom=digest(rom), parent=proof['rom'], cases=[], bumps=[], cameras={})
    with TemporaryDirectory() as folder:
        tmp = Path(folder)
        round_trip(core, rom, tmp, table, view, proof, report, out)
        early = ROOT / 'Aqui/provas-ia2-gen1-4' / f'Route106-Luffy1-{ed}-atalho.sav'
        battles = []
        for species, seed in ((456, early), (457, out / 'curva.sav')):
            game = Run(core, rom, seed, tmp, FIELD)
            try:
                if species == 456:
                    game.warp(MOON, 34, 42)
                    core.frames(80, 0)
                case = probe(game, table, ed, out, species)
                battles.append(dict(case, seed=digest(seed), placed=species == 456))
                print(ed, species, len(case['steps']) - 1, case['end'], flush=True)
            finally:
                core.stop()
        (out / 'encontros.json').write_text(json.dumps(dict(rom=digest(rom), battles=battles)) + '\n')


if __name__ == '__main__':
    ed, parent, rom, library, output = sys.argv[1:]
    run(Path(parent), Path(rom), Path(library), ed, Path(output))
