"""Walk from the Seafloor Cavern entrance into Room 1 and encounter its Gen 1–4 family."""
import argparse
import hashlib
import json
from pathlib import Path

from validate_phione_daycare import DaycareRun


def validate(source, library, rom, battery, output):
    run = DaycareRun(source, library, rom, output)
    try:
        run.cold(battery)
        run.ns['warp']('SeafloorCavern_Entrance', 10, 3)
        run.cold(run.save('entrada.sav'))
        run.picture('entrada')
        run.frames(48, 64)
        run.frames(100)
        assert run.ns['location']() == run.ns['map_id']('SeafloorCavern_Room1')
        run.picture('sala-1')
        # The first floor's southern corridor has natural land encounters.
        for i in range(250):
            if run.callback() == 'BattleMainCB2':
                break
            run.frames(75, 16 if i % 2 == 0 else 32)
            run.frames(8)
        assert run.callback() == 'BattleMainCB2', (run.position(), run.callback())
        run.frames(220)
        wild = run.mon(run.symbols['gParties'] + 6 * run.mon_size)
        assert wild and wild[0] in (152, 153, 154)
        run.picture('encontro')
        result = dict(rom_sha256=hashlib.sha256(rom.read_bytes()).hexdigest(),
                      origem='SeafloorCavern_Entrance', mapa_batalha='SeafloorCavern_Room1',
                      especie=wild[0], encontro_forcado=False)
        (output / 'acesso.json').write_text(json.dumps(result, indent=2) + '\n')
    finally:
        run.lib.stop()


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    for name in ('source', 'library', 'rom', 'battery', 'output'):
        cli.add_argument('--' + name, type=Path, required=True)
    args = cli.parse_args()
    validate(args.source.resolve(), args.library.resolve(), args.rom.resolve(), args.battery, args.output.resolve())
