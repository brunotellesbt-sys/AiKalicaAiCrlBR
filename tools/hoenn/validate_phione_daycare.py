"""Play a Gen 1–4 Day Care case in mGBA, with cold boots from native flash saves."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import sys
import time

from validate_atlas_candidate_batteries_native import save_menu
from validate_atlas_final_source import constants

ROOT = Path(__file__).resolve().parents[2]
PAIRS = {'forward': (490, 132), 'reverse': (132, 490), 'negative': (489, 132)}


def start_fixture(source, library, output):
    # Use the project's native call/warp fixture only to prepare the initial battery.
    script = ROOT / 'tools/hoenn/validate_crossing.py'
    ns = {'__file__': str(script), '__name__': 'daycare_fixture'}
    argv = sys.argv
    try:
        sys.argv = [str(script), '--source', str(source), '--library', str(library),
                    '--output', str(output)]
        exec(compile(script.read_text().split('\nstep(900)\n')[0], str(script), 'exec'), ns)
    finally:
        sys.argv = argv
    return ns


class DaycareRun:
    def __init__(self, source, library, rom, output):
        self.rom, self.output = rom, output
        ns = self.ns = start_fixture(source, library, output)
        self.lib, self.symbols = ns['lib'], ns['s']
        self.frames, self.position, self.picture = ns['step'], ns['position'], ns['picture']
        self.read8 = self.lib.read8
        self.read32 = self.lib.read32
        self.callbacks = {v: k for k, v in self.symbols.items()}
        fields = ['sizeof(struct Pokemon)', 'sizeof(struct DaycareMon)', 'sizeof(union PokemonSubstruct)',
                  '__builtin_offsetof(struct BoxPokemon,secure)', '__builtin_offsetof(struct SaveBlock1,daycare)',
                  '__builtin_offsetof(struct DayCare,offspringPersonality)', '__builtin_offsetof(struct DaycareMon,steps)',
                  'FLAG_RECEIVED_RUNNING_SHOES']
        values, _ = constants(source, fields)
        (self.mon_size, self.slot_size, self.sub_size, self.secure, self.daycare_offset,
         self.pending_offset, self.steps_offset, self.run_flag) = (values[k] for k in fields)
        ns['press'] = self.press

    def press(self, key=1):
        self.frames(2, key)
        self.frames(26)

    def callback(self):
        return self.callbacks.get(self.read32(self.symbols['gMain'] + 4) & ~1)

    def cold(self, battery):
        self.lib.stop()
        target = self.ns['emulator_rom']
        shutil.copyfile(self.rom, target)
        flash = target.with_suffix('.flash')
        shutil.copyfile(battery, flash)
        assert self.lib.start(str(target).encode()) and self.lib.load_save(str(flash).encode())
        self.frames(1200)
        self.press(8)
        self.frames(300)
        for _ in range(20):
            self.press()
            if self.callback() == 'CB2_MainMenu':
                break
        self.frames(240)
        assert self.callback() == 'CB2_MainMenu'
        self.press()
        self.frames(900)
        assert self.callback() == 'CB2_Overworld'

    def mon(self, address):
        flags = self.read8(address + 19)
        if not flags & 2:
            return None
        pid, ot = self.read32(address), self.read32(address + 4)
        # Substructure 0 contains the species. Read the ROM's own permutation table.
        index = self.read8(self.symbols['sSubstructOffsets'] + pid % 24)
        encrypted = self.read32(address + self.secure + self.sub_size * index)
        return (encrypted ^ pid ^ ot) & 2047, bool(flags & 4), pid

    def party(self):
        return [self.mon(self.symbols['gParties'] + self.mon_size * i)
                for i in range(self.read8(self.symbols['gPartiesCount']))]

    def daycare(self):
        return self.ns['save']() + self.daycare_offset

    def parents(self):
        return [self.mon(self.daycare() + self.slot_size * i) for i in range(2)]

    def steps(self):
        return self.read32(self.daycare() + self.slot_size + self.steps_offset)

    def pending(self):
        return self.read32(self.daycare() + self.pending_offset)

    def unlocked(self):
        return self.callback() == 'CB2_Overworld' and not self.read8(self.symbols['sLockFieldControls'])

    def save(self, name):
        path = self.output / name
        save_menu(self.ns, path)
        return path

    def select_fast_text(self):
        self.press(8)
        self.frames(90)
        symbols = self.symbols
        actions = [self.read8(symbols['sCurrentStartMenuActions'] + i)
                   for i in range(self.read8(symbols['sNumStartMenuActions']))]
        options = next(i for i, action in enumerate(actions)
                       if (self.read32(symbols['sStartMenuItems'] + 8 * action + 4) & ~1)
                       == symbols['StartMenuOptionCallback'])
        for _ in actions:
            if self.read8(symbols['sStartMenuCursorPos']) == options:
                break
            self.press(128)
        self.press()
        self.frames(100)
        task = next(addr for addr in range(symbols['gTasks'], symbols['gTasks'] + 640, 40)
                    if self.read8(addr + 4) and
                    (self.read32(addr) & ~1) == symbols['Task_OptionMenuProcessInput'])
        # tTextSpeed is data[1] in the live options task.
        for _ in range(4):
            if self.lib.read16(task + 10) == 2:
                break
            self.press(16)
        assert self.lib.read16(task + 10) == 2
        self.picture('opcao-fast')
        self.press(2)
        self.frames(120)
        self.press(2)
        self.frames(90)
        assert self.unlocked() and self.ns['native']('GetPlayerTextSpeed') == 2

    def setup(self, battery, pair):
        self.cold(battery)
        native = self.ns['native']
        for i in range(6 * self.mon_size):
            self.lib.write8(self.symbols['gParties'] + i, 0)
        self.lib.write8(self.symbols['gPartiesCount'], 0)
        team = [*pair, 126, 78]
        for species in team:
            assert native('ScriptGiveMon', species, 30, 0) == 0
        assert [m[0] for m in self.party()] == team
        native('SetDexPokemonPokenavFlags')
        native('EnableNationalPokedex')
        native('FlagSet', self.run_flag)
        self.ns['warp']('Route117_PokemonDayCare', 2, 4)
        assert not any(self.parents()) and not self.pending()
        self.select_fast_text()
        self.cold(self.save('initial.sav'))
        assert self.ns['native']('GetPlayerTextSpeed') == 2
        self.picture('01-creche')

    def deposit(self, pair):
        self.frames(4, 64)
        self.frames(16)
        self.press()
        for _ in range(115):
            if all(self.parents()) and self.unlocked():
                break
            # Show PARTY POKéMON, then select the first remaining party member.
            cursor = self.read8(self.symbols['sCursorArea'])
            self.press(64 if self.callback() == 'CB2_PokeStorage' and cursor in (0, 2) else 1)
        assert [m[0] for m in self.parents()] == list(pair) and self.unlocked()
        self.picture('02-pais')

    def go(self, x, y):
        for _ in range(180):
            px, py = self.position()
            if (px, py) == (x, y):
                self.frames(18)
                return
            if px != x:
                key = 16 if x > px else 32
            else:
                key = 128 if y > py else 64
            self.frames(3, key)
        raise AssertionError(('Blocked', self.position(), (x, y)))

    def walk_until(self, done, limit):
        previous = self.steps()
        for i in range(limit):
            self.frames(192, 16 if i % 2 == 0 else 32)
            self.frames(1)
            if done():
                return
            if i % 20 == 19:
                assert self.steps() > previous, ('No real steps', self.position())
                previous = self.steps()
        raise AssertionError(('Walk timeout', self.position(), self.steps()))

    def collect(self):
        self.walk_until(self.pending, 2200)
        self.frames(24)
        self.go(2, 4)
        self.go(2, 7)
        self.frames(48, 128)
        self.frames(100)
        assert self.ns['location']() == self.ns['map_id']('Route117')
        self.go(48, 6)
        self.frames(4, 32)
        self.frames(16)
        self.press()
        for _ in range(100):
            if any(m[1] for m in self.party()) and self.unlocked():
                break
            self.press()
        egg = self.party()[-1]
        assert egg[:2] == (489, True) and self.unlocked()
        self.picture('03-ovo-recebido')
        self.cold(self.save('egg.sav'))
        assert self.party()[-1] == egg
        self.picture('04-continue-com-ovo')
        return egg[2]

    def walk_to_hatch(self):
        self.go(51, 6)
        self.frames(24, 64)
        self.frames(110)
        assert self.ns['location']() == self.ns['map_id']('Route117_PokemonDayCare')
        self.go(self.position()[0], 4)
        self.frames(18)
        start = self.steps()
        self.walk_until(lambda: not self.unlocked() or not self.party()[-1][1], 1800)
        for _ in range(125):
            if self.callback() == 'CB2_EggHatch':
                break
            self.press()
        assert self.callback() == 'CB2_EggHatch'
        self.frames(530)
        return start

    def confirm_hatch(self, pid, start):
        self.picture('05-eclosao')
        expected = (489, False, pid)
        for _ in range(180):
            if self.unlocked() and self.party()[-1] == expected:
                break
            self.press(2)
        assert self.unlocked() and self.party()[-1] == expected
        self.cold(self.save('hatched.sav'))
        assert self.party()[-1] == expected
        self.press(8)
        self.frames(75)
        syms = self.symbols
        actions = [self.read8(syms['sCurrentStartMenuActions'] + i) for i in range(self.read8(syms['sNumStartMenuActions']))]
        target = next(i for i, action in enumerate(actions)
                      if self.read32(syms['sStartMenuItems'] + action * 8 + 4) & ~1 == syms['StartMenuPokemonCallback'])
        for _ in range(12):
            if self.read8(syms['sStartMenuCursorPos']) == target:
                break
            self.press(128)
        self.press()
        self.frames(90)
        self.picture('06-phione-apos-continue')
        return self.steps() - start

    def time_hatch(self, battery):
        self.cold(battery)
        species, is_egg, pid = self.party()[-1]
        assert species == 489 and is_egg
        assert self.ns['native']('GetPlayerTextSpeed') == 2
        step = self.frames
        frames = 0

        def counted_step(count, keys=0):
            nonlocal frames
            step(count, keys)
            frames += count

        self.frames = counted_step
        try:
            clock = time.perf_counter()
            start_steps = self.walk_to_hatch()
            elapsed = time.perf_counter() - clock
        finally:
            self.frames = step
        steps = self.confirm_hatch(pid, start_steps)
        return dict(quadros=frames, segundos_sem_limite=round(elapsed, 4),
                    passos_no_corredor=steps, velocidade_texto='FAST',
                    save_sha256=hashlib.sha256(battery.read_bytes()).hexdigest())

    def run(self, battery, case):
        pair = PAIRS[case]
        self.setup(battery, pair)
        self.deposit(pair)
        start = self.steps()
        if case == 'negative':
            self.walk_until(lambda: self.steps() - start >= 4096, 1500)
            assert not self.pending() and not any(m[1] for m in self.party())
            self.cold(self.save('negative.sav'))
            assert not self.pending() and [m[0] for m in self.parents()] == list(pair)
            count = self.steps() - start
            # Separate diagnostic after the controls-only save/Continue test.
            assert self.ns['native']('GetDaycareCompatibilityScore', self.daycare()) == 0
            return dict(passos_sem_ovo=count, compatibilidade_nativa=0)
        pid = self.collect()
        count = self.steps() - start
        start_steps = self.walk_to_hatch()
        return dict(passos_ate_receber_ovo=count, passos_ate_eclosao=self.confirm_hatch(pid, start_steps), personalidade=pid)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    for name in ('source', 'rom', 'battery', 'library', 'output'):
        cli.add_argument('--' + name, type=Path, required=True)
    cli.add_argument('--case', choices=(*PAIRS, 'tempo-eclosao'), required=True)
    args = cli.parse_args()
    run = DaycareRun(args.source.resolve(), args.library.resolve(), args.rom.resolve(), args.output.resolve())
    try:
        result = run.time_hatch(args.battery) if args.case == 'tempo-eclosao' else run.run(args.battery, args.case)
        assert run.lib.read16(run.symbols['gJourneyBuildRules']) == 493
        result.update(edicao='Hard' if run.read8(run.symbols['gJourneyBuildRules'] + 2) else 'Normal',
                      caso=args.case, rom_sha256=hashlib.sha256(args.rom.read_bytes()).hexdigest())
        (args.output / 'resultado.json').write_text(json.dumps(result, indent=2) + '\n')
    finally:
        run.lib.stop()


if __name__ == '__main__':
    main()
