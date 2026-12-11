import csv
import gzip
from hashlib import sha256
import json
from pathlib import Path
import struct
import unittest
from zipfile import ZipFile

from atlas_surf_truth import reference_blue_pixels
from prepare_lavender_coast_cut import CUT, plan_cut
from prepare_lavender_save_migration import PROOF, PROOF_SHA, SHORES_SHA

ROOT = Path(__file__).resolve().parents[2]
HERE = PROOF.parent


def rows(path):
    with path.open() as stream:
        return list(csv.DictReader(stream,delimiter='\t'))


def latest_save_block(data):
    banks = {}
    for start in range(0,len(data),4096):
        section,_,signature,counter = struct.unpack_from('<HHII',data,start+0xff4)
        if signature==0x08012025 and section<14:
            banks.setdefault(counter,{})[section] = data[start:start+3968]
    latest = banks[max(k for k,v in banks.items() if len(v)==14)]
    return b''.join(latest[i] for i in range(1,5))


class LavenderSaveMigration(unittest.TestCase):
    def test_exact_old_route_footprint_and_disjoint_shores(self):
        path = ROOT/'docs/design/atlas-surf-layout/native-chart-connected-review/source/geometry.json.gz'
        plan = json.loads(gzip.decompress(path.read_bytes()))
        pixels = reference_blue_pixels(ROOT/'mods/hoenn/lavender-coast-cut/mapa.png')
        plan['route_pixels'] = sorted(pixels | CUT)
        cut = plan_cut(plan)
        covered = set()
        for path,count,digest in [(PROOF,1836,PROOF_SHA),(HERE/'enseadas.tsv',355,SHORES_SHA)]:
            self.assertEqual(sha256(path.read_bytes()).hexdigest(),digest)
            points = set()
            for r in rows(path):
                lo,hi,y = map(int,(r['x_inicio'],r['x_fim_exclusivo'],r['y']))
                self.assertLess(lo,hi)
                span = {(r['mapa'],x,y) for x in range(lo,hi)}
                self.assertTrue(span.isdisjoint(points | covered))
                points.update(span)
            self.assertEqual(len(points),count)
            if path==PROOF:
                self.assertEqual(cut,points)
            else:
                self.assertEqual({n for n,x,y in points},{'JourneyAtlasScene016'})
            covered.update(points)

    def test_persisted_positions_flags_and_second_continue_in_both_editions(self):
        ids = {r['mapa']:[int(r['grupo']),int(r['numero'])] for r in rows(HERE.parent/'fechamento/registro.tsv')}
        with ZipFile(HERE/'baterias-v10.zip') as old, ZipFile(HERE/'provas-v11.zip') as new:
            marker = new.read('marker.json')
            self.assertEqual(len(old.namelist()),30)
            for ed in ('Normal','Hard'):
                report = json.loads((HERE/f'{ed}-v11.json').read_bytes())
                self.assertEqual(report['marker_sha256'],sha256(marker).hexdigest())
                self.assertEqual(report['compiled_positions'],2194)
                self.assertEqual(len(report['cases']),15)
                old_cases = json.loads((HERE/f'{ed}.json').read_bytes())['cases']
                for case,summary in report['cases'].items():
                    with self.subTest(edition=ed,case=case):
                        path=f'{ed}/{case}'
                        before=old.read(path+'.sav')
                        after=new.read(path+'/v11.sav')
                        self.assertEqual(sha256(before).hexdigest(),old_cases[case]['save_sha256'])
                        self.assertEqual(sha256(after).hexdigest(),summary['after_sha256'])
                        first=json.loads(new.read(path+'/1/cold-boot.json'))
                        second=json.loads(new.read(path+'/2/cold-boot.json'))
                        self.assertEqual(first['bundled_save_sha256'],sha256(before).hexdigest())
                        self.assertEqual(second['bundled_save_sha256'],sha256(after).hexdigest())
                        self.assertEqual(first['runs'][-1]['saved_battery_sha256'],second['bundled_save_sha256'])
                        start=old_cases[case].get('saved')
                        states=[(before,10,start['map'] if start else ids[case],
                                 start['xy'] if start else old_cases[case]['from_xy']),
                                (after,11,summary['map'],summary['xy'])]
                        blocks=[]
                        for raw,version,location,xy in states:
                            block=latest_save_block(raw)
                            blocks.append(block)
                            self.assertEqual(list(struct.unpack_from('<hhBB',block)),xy+location)
                            self.assertEqual(struct.unpack_from('<H',block,0x2198+2*0xdc)[0],version)
                        self.assertEqual(blocks[0][0x1e30:0x2198],blocks[1][0x1e30:0x2198])
                        for proof in (first,second):
                            field=proof['runs'][-1]
                            self.assertEqual(proof['rom_sha256'],report['candidate_sha256'])
                            self.assertEqual((field['player_tile'],field['field_map'],field['geometry_version']),
                                             (summary['xy'],summary['map'],11))
                            self.assertEqual(field['player_surfing'],summary['surf'])

    def test_v9_rescues_and_surviving_corridor_remain_traversable(self):
        with ZipFile(HERE/'provas-v11.zip') as archive:
            for ed in ('Normal','Hard'):
                coast = json.loads(archive.read(f'{ed}/costa/corredor.json'))
                path = [coast['start']]+[s[1:] for s in coast['steps']]
                self.assertEqual(len(path),113)
                self.assertEqual(path,path[::-1])
                self.assertEqual(path[56],['JourneyAtlasScene021',49,6])
                for name,digest in coast['captures'].items():
                    self.assertEqual(sha256(archive.read(f'{ed}/costa/{name}')).hexdigest(),digest)
                prior = json.loads(archive.read(f'{ed}/v9/legado.json'))
                self.assertEqual(prior['rom_sha256'],coast['rom_sha256'])
                self.assertEqual(set(prior['cases']),set('ABE'))
                for lane,case in prior['cases'].items():
                    report=json.loads(archive.read(f'{ed}/v9/{lane}/2/cold-boot.json'))
                    self.assertEqual(report['bundled_save_sha256'],case['saved_sha256'])
                    self.assertEqual(report['runs'][-1]['player_tile'],case['destination'][1:])
