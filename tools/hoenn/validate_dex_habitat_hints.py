"""Inspect AREA pages, their marker counts, caption width and zoom in mGBA."""
import argparse
import hashlib
import json
from pathlib import Path
import re

from validate_atlas_final_source import constants
from validate_phione_daycare import DaycareRun
from validate_phione_world import open_dex_area

EXPECTED = {
    152: 'Procure na sala 1 da Seafloor Cavern.',
    153: 'Procure na sala 1 da Seafloor Cavern.',
    154: 'Procure na sala 1 da Seafloor Cavern.',
    284: 'Em Celadon, evolua Surskit no Nv. 22.',
    333: 'Na grama da Ilha Miragem, se surgir na Rota 130.',
    334: 'Na grama da Ilha Miragem, se surgir na Rota 130.',
    489: 'Ovo de Manaphy com Ditto',
    490: 'A: ZOOM  ORANGE: LOCATIONS',
}


def inspect(source, rom, library, battery, output):
    rom_bytes = rom.read_bytes()
    chars = dict(re.findall(r"^'(.)'\s*=\s*([0-9A-F]{2})\b", (source / 'charmap.txt').read_text(), re.M))
    run = DaycareRun(source, library, rom, output)
    results = {}
    try:
        for number, caption in EXPECTED.items():
            run.cold(battery)
            native = run.ns['native']
            native('GetSetPokedexFlag', number, 2)  # Mark seen for the list fixture.
            native('GetSetPokedexFlag', number, 3)
            count = native('JourneyWorldDexLocationCount', number)
            assert (count > 0) == (number != 489)
            text = bytes(int(chars[c], 16) for c in caption) + b'\xff'
            address = rom_bytes.index(text) + 0x08000000
            width = native('GetStringWidth', 0, address, 0)
            assert 0 < width <= 224, (number, width)
            area = open_dex_area(run, source, number)
            assert run.lib.read16(area + 4) == number and run.read8(area + 38) == count
            run.picture(f'area-{number}')
            if count:
                run.press(1)
                assert run.read8(area + 40) == 1
                run.picture(f'zoom-{number}')
                run.press(1)
                assert run.read8(area + 40) == 0
            run.press(2)
            run.frames(200)
            assert not run.read32(run.symbols['sWorldDex'])
            results[number] = dict(texto=caption, largura_px=width, marcadores=count, zoom=bool(count))
        # Exercise the native phase at both sides of each boundary and both regions' caps.
        run.cold(battery)
        flags, _ = constants(source, ['FLAG_BADGE01_GET', 'FLAG_KANTO_BADGE01_GET'])
        phase_cases = []
        for kanto in range(9):
            for hoenn in range(9):
                for bank, count in ((flags['FLAG_KANTO_BADGE01_GET'], kanto), (flags['FLAG_BADGE01_GET'], hoenn)):
                    for i in range(8):
                        bit = bank + i
                        addr = run.ns['save']() + run.ns['FLAG_OFFSET'] + bit // 8
                        mask = 1 << (bit % 8)
                        prev = run.read8(addr)
                        run.lib.write8(addr, prev | mask if i < count else prev & ~mask)
                actual = native('JourneyWildPhase')
                assert actual == min((kanto + hoenn) // 6, 2)
                phase_cases.append([kanto, hoenn, actual])
        (output / 'area.json').write_text(json.dumps(dict(
            rom_sha256=hashlib.sha256(rom_bytes).hexdigest(), entradas=results, fases=phase_cases), indent=2) + '\n')
    finally:
        run.lib.stop()


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    for name in ('source', 'rom', 'library', 'battery', 'output'):
        cli.add_argument('--' + name, type=Path, required=True)
    args = cli.parse_args()
    inspect(args.source.resolve(), args.rom.resolve(), args.library.resolve(), args.battery, args.output.resolve())
