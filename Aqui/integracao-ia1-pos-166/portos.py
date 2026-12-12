"""Replay the #160 ship approaches and round trips on the authenticated campaign port."""
import argparse
import csv
import ctypes
import gzip
import hashlib
import json
from pathlib import Path
import struct
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PROOF = HERE.parent/'provas-gen1-4/ia3/fechamento'
MOD = ROOT/'mods/hoenn/atlas-reef-seams'
sys.path[:0] = [str(PROOF), str(ROOT/'mods/hoenn/porygon-prayer'), str(MOD)]
from ports import BOATS
from preparar_save import prepare
from test_native import Run, OBJECTS

# Joypad recordings use libretro bit positions. The native mGBA bridge uses GBA keys.
KEY = {0:0, 16:64, 32:128, 64:32, 128:16, 256:1, 1:2}
BASE = 0x08000000


def check(library, rom, edition):
    raw = rom.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    expected = json.loads((MOD/'validation.json').read_bytes())['campaign'][edition]['sha256']
    common = json.loads((MOD.parent / "gen1-4-lavender-campaign/validation.json").read_bytes())[edition]
    v11 = json.loads((MOD.parent / "gen1-4-campaign-v11/validation.json").read_bytes())[edition]
    if digest not in (expected, common["rom_sha256"], v11["rom_sha256"]):
        raise ValueError(f'ROM differs from the {edition} campaign candidate')
    with (PROOF/'registro.tsv').open() as stream:
        maps = {r['mapa']:(int(r['grupo']),int(r['numero'])) for r in csv.DictReader(stream,delimiter='\t')}
    cases = json.loads(gzip.decompress((PROOF/'percursos-156-corrigida.json.gz').read_bytes()))[edition]
    core = ctypes.CDLL(str(library.resolve()))
    core.image.restype = ctypes.c_void_p

    def pointer(address):
        return struct.unpack_from('<I', raw, address)[0] - BASE

    def boat_graphics(case):
        host_name, local_id = case['case'].split('-')
        _,(group,number),obj,_,_ = next(r for r in BOATS if r[0] == maps[host_name] and r[2] == int(local_id))
        header = pointer(pointer(0x1516c90+4*group)+4*number)
        templates = pointer(pointer(header+4)+4)
        return struct.unpack_from('<H',raw,templates+24*(obj-1)+1)[0]

    output = {}
    for case in cases['cascos'] + [c for c in cases['bilhetes'] if c['case'].startswith('campeao-')]:
        hull = case in cases['cascos']
        stages = case['points'] if hull else [p for p in case['points'] if p['stage'] in ('inicio','ida-chegada','volta-chegada')]
        initial = stages[0]
        with TemporaryDirectory() as directory:
            tmp = Path(directory)
            save = tmp/'seed.sav'
            save.write_bytes(prepare(edition,'surf' if hull else 'balsa',initial['map'],*initial['xy']))
            run = Run(core,rom,save,tmp,field_callback=0x081a7a31)
            observed = []
            try:
                def observe(point):
                    assert (run.location(),run.position()) == (maps[point['map']],tuple(point['xy'])), (case['case'],point['stage'],run.location(),run.position())
                    if hull:
                        actors = []
                        for i in range(16):
                            obj = OBJECTS + 36*i
                            if core.read8(obj)&1 and core.read16(obj+4)==gfx:
                                actors.append([core.read16(obj+16)-7,core.read16(obj+18)-7])
                        assert actors == [a[1:] for a in point['atores']], (case['case'],point['stage'],actors)
                    observed.append(point['stage'])
                if hull:
                    gfx = boat_graphics(case)
                observe(initial)
                points = {p['frame']:p for p in stages[1:]}
                for start,frames,mask in case['controls']:
                    if start < initial['frame']:
                        continue
                    core.frames(frames, KEY[mask])
                    if start+frames in points:
                        observe(points[start+frames])
                assert len(observed) == len(stages)
            finally:
                core.stop()
        output[case['case']] = observed
    return dict(rom_sha256=digest, casos=output)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('edition', choices=['Normal','Hard'])
    for name in ('library','rom','output'):
        parser.add_argument(name,type=Path)
    args = parser.parse_args()
    args.output.write_text(json.dumps(check(args.library,args.rom,args.edition),indent=2)+'\n')
