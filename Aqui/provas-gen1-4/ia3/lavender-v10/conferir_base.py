"""Match the source migration footprint to the two coastal campaign cartridges of PR 169."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import struct
import sys
from gravar import GROUPS, HERE, ROOT, read_rows
sys.path.insert(0,str(ROOT/'Aqui/integracao-ia1-pos-166'))
from lavender import check


def compare(edition,rom):
    evidence,cut = check(rom,edition)
    plan = {(r['mapa'],x,int(r['y'])) for r in read_rows(HERE/'resgates.tsv')
            for x in range(int(r['x_inicio']),int(r['x_fim_exclusivo']))}
    assert plan==set(cut) and len(plan)==1836
    data = rom.read_bytes()
    ids = {r['mapa']:(int(r['grupo']),int(r['numero'])) for r in read_rows(HERE.parent/'fechamento/registro.tsv')}
    def ptr(at):
        return struct.unpack_from('<I',data,at)[0]-0x08000000
    def word(name,x,y):
        g,n=ids[name]
        layout=ptr(ptr(ptr(GROUPS+g*4)+n*4))
        width,height=struct.unpack_from('<II',data,layout)
        assert 0<=x<width and 0<=y<height
        return struct.unpack_from('<H',data,ptr(layout+12)+2*(width*y+x))[0]
    terrain=[]
    for r in read_rows(HERE/'enseadas.tsv'):
        terrain.extend(word(r['mapa'],x,int(r['y'])) for x in range(int(r['x_inicio']),int(r['x_fim_exclusivo'])))
    assert len(terrain)==355 and all(not w&0xc00 for w in terrain)
    targets={(r['destino'],int(r['x_destino']),int(r['y_destino'])) for r in read_rows(HERE/'resgates.tsv')}
    assert len(targets)==3 and all(word(*t)==0x112b for t in targets)
    return dict(rom_sha256=evidence['rom_sha256'],retired=len(cut),maps=len(evidence['mapas']),
                swimmers=evidence['nadadores'],targets=sorted(targets),shore_positions=len(terrain),
                shore_words_sha256=sha256(struct.pack('<355H',*terrain)).hexdigest())


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('normal','hard','output'):
        p.add_argument(n,type=Path)
    a=p.parse_args()
    reports={ed:compare(ed,rom) for ed,rom in [('Normal',a.normal),('Hard',a.hard)]}
    assert reports['Normal']['shore_words_sha256']==reports['Hard']['shore_words_sha256']
    a.output.write_text(json.dumps(reports,indent=2)+'\n')
