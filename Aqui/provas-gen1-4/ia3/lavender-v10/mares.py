"""Enter Shoal Cave at both RTC tides and verify the active layout at both doors."""
import argparse
import ctypes
import json
import os
from pathlib import Path
import struct
import sys
import tempfile
import time
from gravar import FIELD, GRID, GROUPS, HERE, Run, edition_digest, prepare, read_rows
sys.path.insert(0,str(HERE.parents[1]/'ia4'))
from campo import cross, place_outside


def record(edition, rom, library, output):
    raw = rom.read_bytes()
    digest = edition_digest(edition,raw)
    registry = read_rows(HERE.parent/'fechamento/registro.tsv')
    ids = {r['mapa']:(int(r['grupo']),int(r['numero'])) for r in registry}
    def grid(name):
        def ptr(at):
            return struct.unpack_from('<I',raw,at)[0]-0x08000000
        g,n = ids[name]
        header = ptr(ptr(GROUPS+g*4)+n*4)
        layout = ptr(header)
        w,h = struct.unpack_from('<II',raw,layout)
        return struct.unpack_from('<H',raw,header+18)[0],w,struct.unpack_from('<'+'H'*(w*h),raw,ptr(layout+12))
    core=ctypes.CDLL(str(library.resolve()))
    def inspect(game, room):
        low,w,lw=grid('ShoalCave_LowTide'+room)
        high,hw,hwds=grid('ShoalCave_HighTide'+room)
        assert w==hw
        wet=game.flag(0xb90)
        actual=core.read16(core.read32(0x030052cc)+0x32)
        assert game.location()==ids['ShoalCave_LowTide'+room] and actual==(high if wet else low)
        # These tiles distinguish the two loaded grids independently of the flag.
        parts=[]
        for idx,(a,b) in enumerate(zip(lw,hwds,strict=True)):
            if a==b:
                continue
            x,y=idx%w,idx//w
            addr=core.read32(GRID+8)+2*((y+7)*core.read32(GRID)+x+7)
            word=core.read16(addr)
            assert word==(b if wet else a),(x,y,word,a,b)
            parts.append([x,y,word])
            if len(parts)==8:
                break
        assert len(parts)==8
        return dict(high=wet,layout=actual,xy=game.position(),samples=parts)
    coast=ids['Route125']
    outer=ids['ShoalCave_LowTideEntranceRoom']
    inner=ids['ShoalCave_LowTideInnerRoom']
    phases={}
    with tempfile.TemporaryDirectory() as td:
        folder=Path(td)
        seed=folder/'start.sav'
        seed.write_bytes(prepare(edition,'terra','Route125',22,20))
        for shift in (0,6,12,18):
            os.environ['TZ']=f'UTC{shift:+d}'
            time.tzset()
            game=Run(core,rom.resolve(),seed,folder,FIELD)
            try:
                assert game.location()==coast and game.position()==(22,20) and cross(game,outer,64)
                entry=inspect(game,'EntranceRoom')
                phase='alta' if entry['high'] else 'baixa'
                if phase in phases:
                    continue
                assert cross(game,coast,128) and game.position()==(22,20)
                assert cross(game,outer,64)
                place_outside(game,outer,6,3)
                assert cross(game,inner,64)
                inside=inspect(game,'InnerRoom')
                assert inside['high']==entry['high']
                assert cross(game,outer,128) and game.position() in ((6,2),(6,3))
                phases[phase]=dict(timezone=os.environ['TZ'],entrada=entry,interior=inside,retorno=game.position())
                if len(phases)==2:
                    break
            finally:
                core.stop()
    assert len(phases)==2,phases
    output.write_text(json.dumps(dict(edition=edition,rom_sha256=digest,phases=phases),indent=2)+'\n')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('edition',choices=['Normal','Hard'])
    for arg in ('rom','library','output'):
        p.add_argument(arg,type=Path)
    a=p.parse_args()
    record(a.edition,a.rom,a.library,a.output)
