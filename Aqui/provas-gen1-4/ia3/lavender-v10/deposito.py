"""Use the Storage Key and revisit the Abandoned Ship storeroom after Continue."""
import argparse
import ctypes
from hashlib import sha256
import json
from pathlib import Path
import sys
import tempfile

from gravar import FIELD, HERE, ROOT, Run, edition_digest, read_rows
sys.path.insert(0,str(HERE.parents[1]/'ia4'))
from campo import cross, place_outside


def check(edition, rom, library, output):
    digest = edition_digest(edition,rom.read_bytes())
    battery = ROOT/'Aqui/provas-ia2-gen1-4/24-insignias'/(edition.lower()+'-24-insignias.sav')
    table = read_rows(HERE.parent/'fechamento/registro.tsv')
    ids = {r['mapa']:(int(r['grupo']),int(r['numero'])) for r in table}
    core = ctypes.CDLL(str(library.resolve()))
    core.image.restype = ctypes.c_void_p
    corridor,office,room = [ids['AbandonedShip_'+s] for s in ('Corridors_B1F','CaptainsOffice','Room_B1F')]
    with tempfile.TemporaryDirectory() as td:
        folder=Path(td)
        game=Run(core,rom.resolve(),battery,folder,FIELD)
        def talk(direction):
            game.press(direction,hold=2,wait=16)
            game.press(1,wait=60)
            for _ in range(30):
                if game.unlocked():
                    break
                game.press(1,wait=35)
            assert game.unlocked()
        try:
            picked,used = 0x44c,0xef
            place_outside(game,corridor,11,5)
            assert not game.flag(picked) and not game.flag(used)
            talk(64)
            assert not cross(game,room,64) and game.location()==corridor and game.position()==(11,5)
            place_outside(game,office,1,6)
            talk(32)
            assert game.flag(picked) and not game.flag(used)
            place_outside(game,corridor,11,5)
            talk(64)
            assert game.flag(used) and cross(game,room,64)
            arrival=game.position()
            saved=game.save_continue(folder/'opened.sav')
            assert game.location()==room and game.position()==arrival and game.flag(picked) and game.flag(used)
            assert cross(game,corridor,128) and game.position()==(11,5)
            result=dict(edition=edition,rom_sha256=digest,seed_sha256=sha256(battery.read_bytes()).hexdigest(),
                        locked_at=[*corridor,11,5],key_from=[*office,0,6],picked_flag=picked,used_flag=used,
                        continued_at=[*room,*arrival],save_sha256=saved,returned_to=[*corridor,*game.position()])
            output.write_text(json.dumps(result,indent=2)+'\n')
        finally:
            core.stop()


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('edition',choices=['Normal','Hard'])
    for arg in ('rom','library','output'):
        p.add_argument(arg,type=Path)
    a=p.parse_args()
    check(a.edition,a.rom,a.library,a.output)
