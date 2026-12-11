"""Replay the three pre-Lavender A/B/E saves on the same v11 candidate."""
import argparse
import json
from pathlib import Path
import tempfile

from validar_migracao import ROOT, digest, profile, symbols, validate
from atlas_surf_source import Source


def run(edition, source, old_rom, library, output):
    view=Source(source)
    prior=view.js('.journey-atlas-approved-routes')['save_moves']
    base=ROOT/'mods/hoenn/atlas-approved-routes'
    with tempfile.TemporaryDirectory() as temp:
        folder=Path(temp)
        profile(source,old_rom,edition,symbols(source),folder)
        paths={'A':('JourneyAtlasSea107',4,4),'B':('JourneyAtlasSea300',4,12),'E':('JourneyAtlasScene028',2,18)}
        cases={}
        for lane,origin in paths.items():
            moved,=[r[3:] for r in prior if tuple(r[:3])==origin]
            old=base/('v9.sav' if lane=='E' else f'v9-{lane}.sav')
            saved=output/lane/'v11.sav'
            for step,battery,resave in [(1,old,saved),(2,saved,None)]:
                report=validate(folder,library,output/lane/str(step),battery,resave,expected_geometry_version=11)
                field=report['runs'][-1]
                assert field['field_map']==list(divmod(view.identities[moved[0]],256)) and field['player_tile']==moved[1:]
                assert field['player_surfing'] and field['player_elevation']==1
            cases[lane]=dict(origin=origin,destination=moved,old_sha256=digest(old),saved_sha256=digest(saved))
        (output/'legado.json').write_text(json.dumps(dict(edition=edition,rom_sha256=digest(folder/'pokeemerald.gba'),
                                                        cases=cases),indent=2)+'\n')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('edition',choices=['Normal','Hard'])
    for arg in ('source','old_rom','library','output'):
        p.add_argument(arg,type=Path)
    a=p.parse_args()
    run(a.edition,a.source,a.old_rom,a.library,a.output)
