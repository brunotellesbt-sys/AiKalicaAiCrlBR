"""O nome prometido por cada personagem deve ser o do item que entra na mochila."""
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from struct import unpack_from
from unittest import TestCase, main

from gen1_4_downloads import rom_at_layer

ROOT = Path(__file__).resolve().parents[2]
MOD = ROOT / 'mods/hoenn/gen1-4-itens-galactic'
PROOF = ROOT / 'docs/design/itens-galactic'
mod = run_path(str(MOD / 'montar.py'))
encode = mod['encode']
ALPHABET = run_path(str(MOD.parent / 'gen1-4-dialogos-ingles/montar.py'))['alphabet']
CHARS = {code: char for char, code in ALPHABET.items()}
CHARS[0xB4] = '’'


def string(rom, offset):
    return rom[offset:rom.index(0xFF, offset)]


class GalacticItems(TestCase):
    def test_dialogue_and_bag(self):
        rewards = ('Adamant Orb', 'Lustrous Orb', 'Griseous Orb')
        modern = ('Adamant Crystal', 'Lustrous Globe', 'Griseous Core')
        for edition in ('Normal', 'Hard'):
            with self.subTest(edition=edition):
                rom = rom_at_layer(ROOT, edition, MOD.name)
                old = mod['parent'](rom, edition)
                self.assertTrue(mod['prepare'](old, edition) == rom)
                self.assertTrue(mod['install'](old, edition) == rom)
                # Revert only the two ticket strings, the three lines of dialogue
                # and their operands. All other bytes must match the #369 build.
                check = bytearray(rom)
                for i, (addr, new, legacy) in enumerate(zip((0x3EDF01, 0x3EDF31, 0x3EDF56),
                                                          rewards, modern)):
                    item = unpack_from('<H', rom, addr + 3)[0]
                    self.assertEqual(item, 401 + i)
                    self.assertEqual(string(rom, mod['name_address'](rom, item)), encode(new))
                    modern_id = (792, 794, 793)[i]
                    self.assertEqual(string(rom, mod['name_address'](rom, modern_id)), encode(legacy))
                    start = mod['pointer'](rom, addr - 7)
                    text = string(old, start)
                    self.assertIn(encode(legacy.upper()), text)
                    self.assertEqual(string(rom, start), text.replace(encode(legacy.upper()), encode(new.upper())))
                    check[start:start + len(text)] = text
                    check[addr + 3:addr + 5] = old[addr + 3:addr + 5]
                for item, name in ((729, 'MysticTicket'), (730, 'AuroraTicket')):
                    addr = mod['name_address'](rom, item)
                    self.assertEqual(string(rom, addr), encode(name))
                    self.assertIn(encode(name.upper() + '!'), rom)
                    end = old.index(0xFF, addr)
                    check[addr:end] = old[addr:end]
                self.assertTrue(check == old, 'Mudança fora das entregas ou dos bilhetes')

    def test_item_guides(self):
        stones = (ROOT / 'docs/itens-e-evolucoes.md').read_text()
        forms = (ROOT / 'docs/encontros-especiais-e-formas.md').read_text()
        for edition in ('Normal', 'Hard'):
            rom = rom_at_layer(ROOT, edition, MOD.name)

            def name(item):
                raw = string(rom, mod['name_address'](rom, item))
                return ''.join(CHARS[code] for code in raw)

            for item in (*range(292, 339), *range(829, 874), 465, 770, 771):
                self.assertIn(name(item), stones)
            for item in (*range(246, 288), *range(694, 703), 803, 804, 805):
                self.assertIn(name(item), forms)

    def test_mgba(self):
        log = json.loads((PROOF / 'provas.json').read_bytes())
        self.assertEqual(log['itens'], [401, 402, 403, 792, 794, 793])
        for edition in ('Normal', 'Hard'):
            row = log[edition]
            self.assertEqual(row['rom'], sha256(rom_at_layer(ROOT, edition, MOD.name)).hexdigest())
            self.assertEqual(row['etapas'], [4, 5, 6, 7])
            self.assertEqual(row['depois'], [n + 1 for n in row['antes'][:3]] + row['antes'][3:])
            self.assertEqual(row['continuar'], row['depois'])


if __name__ == '__main__':
    main()
