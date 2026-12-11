"""Test local door roundtrips for the maritime assignment on the campaign ROMs."""
import argparse
import ctypes
from hashlib import sha256
import json
from pathlib import Path
import sys
import tempfile

from gravar import FIELD, HERE, ROOT, Run, edition_digest, read_rows

sys.path.insert(0,str(HERE.parents[1]/'ia4/mapas'))
from portas import Cart, audit


def run(edition, rom, library, output):
    raw = rom.read_bytes()
    digest = edition_digest(edition,raw)
    cart = Cart(raw)
    rows = [r for r in read_rows(HERE/'acessos.tsv') if int(r['entradas_fixas_externas']) and int(r['warps'])]
    core = ctypes.CDLL(str(library.resolve()))
    battery = ROOT/'Aqui/provas-ia2-gen1-4/24-insignias'/(edition.lower()+'-24-insignias.sav')
    records = []
    with tempfile.TemporaryDirectory() as temp:
        game = Run(core,rom.resolve(),battery,Path(temp),FIELD)
        try:
            for row in rows:
                observed = audit(game,cart,battery,dict(map_id=row['map_id'],group=row['grupo'],number=row['numero']))
                records.append(observed)
                print(edition,row['mapa'],observed['status'],flush=True)
        finally:
            core.stop()
    output.write_text(json.dumps(dict(edition=edition,rom_sha256=digest,
                                     battery_sha256=sha256(battery.read_bytes()).hexdigest(),
                                     results=records),ensure_ascii=False,indent=2)+'\n')


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('edition',choices=['Normal','Hard'])
    for arg in ('rom','library','output'):
        parser.add_argument(arg,type=Path)
    args = parser.parse_args()
    run(args.edition,args.rom,args.library,args.output)
