"""Validate the two private Gen 1–4 profiles against their real v10 batteries."""
import argparse
import ctypes
from hashlib import sha256
import json
from pathlib import Path
import struct
import sys
import tempfile
from zipfile import ZipFile

from gravar import CONTROLS, CUTS, HERE, LODGES, POCKETS, ROOT, edition_digest, read_rows
from test_native import Run

sys.path.insert(0,str(ROOT/'tools/hoenn'))
from validate_cold_boot import validate
from validate_sevii_route_boundaries_source import symbols

TARGETS = {
    'oeste': ('JourneyAtlasSea137',4,3),
    'centro': ('JourneyAtlasScene021',49,6),
    'leste': ('JourneyAtlasSea095',28,2),
    'nadador-5': ('JourneyAtlasScene019',20,14),
    'nadador-86': ('JourneyAtlasSea137',7,2),
    'nadador-59': ('JourneyAtlasScene021',47,4),
    **{case: ('JourneyAtlasSea137',4,3) for case in POCKETS},
}


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def profile(source, old_rom, edition, table, folder):
    parent = old_rom.read_bytes()
    edition_digest(edition,parent)
    raw = bytearray((source/'pokeemerald.gba').read_bytes())
    rules = table['gJourneyBuildRules'][0]-0x08000000
    review = table['gJourneyReviewMode'][0]-0x08000000
    assert raw[rules:rules+4]==struct.pack('<HBB',1025,1,0) and raw[review]==0
    raw[0xa0:0xbe] = parent[0xa0:0xbe]
    raw[rules:rules+4] = struct.pack('<HBB',493,edition=='Hard',0)
    assert raw[0xbd]==(-sum(raw[0xa0:0xbd])-0x19)&255
    (folder/'pokeemerald.gba').write_bytes(raw)
    for item in source.iterdir():
        if item.name!='pokeemerald.gba':
            (folder/item.name).symlink_to(item.resolve())
    return rules


def check_table(rom, table, ids):
    def data(symbol):
        addr,size = table[symbol]
        offset = addr-0x08000000
        return rom[offset:offset+size]
    targets = list(struct.iter_unpack('<HBB',data('sLavenderTargets')))
    observed = {}
    # ARM APCS adds two bytes of tail padding to each six-byte row.
    for mid,y,left,end,idx in struct.iter_unpack('<HBBBB2x',data('sLavenderRows')):
        assert left<end
        for x in range(left,end):
            assert (mid,x,y) not in observed
            observed[mid,x,y] = targets[idx]
    expected = {}
    for r in read_rows(HERE/'resgates.tsv') + read_rows(HERE/'enseadas.tsv'):
        for x in range(int(r['x_inicio']),int(r['x_fim_exclusivo'])):
            expected[ids[r['mapa']],x,int(r['y'])] = (ids[r['destino']],int(r['x_destino']),int(r['y_destino']))
    assert len(expected)==1836+355
    for case,x,y in [('nadador-5',21,14),('nadador-86',7,1),('nadador-59',47,3)]:
        name,tx,ty = TARGETS[case]
        expected[ids[name],x,y] = (ids[name],tx,ty)
    assert observed==expected
    return len(observed)


def replay(source, old_rom, edition, library, output):
    output.mkdir(parents=True,exist_ok=True)
    registry = read_rows(HERE.parent/'fechamento/registro.tsv')
    ids = {r['mapa']:int(r['grupo'])*256+int(r['numero']) for r in registry}
    table = symbols(source)
    marker = source/'.journey-lavender-save-migration'
    for path,expected in json.loads(marker.read_bytes())['prepared_sha256'].items():
        assert digest(source/path)==expected
    old = json.loads((HERE/(edition+'.json')).read_bytes())
    cases = {}
    with tempfile.TemporaryDirectory() as temp, ZipFile(HERE/'baterias-v10.zip') as archive:
        folder = Path(temp)
        rules = profile(source,old_rom,edition,table,folder)
        rom = folder/'pokeemerald.gba'
        coverage = check_table(rom.read_bytes(),table,ids)
        for case in (*TARGETS,*LODGES):
            print(edition,case,flush=True)
            battery = folder/'before.sav'
            battery.write_bytes(archive.read(f'{edition}/{case}.sav'))
            assert digest(battery)==old['cases'][case]['save_sha256']
            after = output/case/'v11.sav'
            surf = case in TARGETS
            name,x,y = TARGETS[case] if surf else (case,*old['cases'][case]['from_xy'])
            expected_map = list(divmod(ids[name],256))
            checks = dict(expected_geometry_version=11,expected_map_cells=[(x,y,0x112b)] if surf else [],
                          verify_current_map_objects=surf,require_cleared_template_tail=surf)
            for i in (1,2):
                result = validate(folder,library,output/case/str(i),battery if i==1 else after,
                                  after if i==1 else None,**checks)
                field = result['runs'][-1]
                assert field['field_map']==expected_map and field['player_tile']==[x,y],(case,field)
                assert field['player_surfing']==surf and (not surf or field['player_elevation']==1),(case,field)
                if i==1:
                    assert field['saved_after_continue_with_controllers'] and field['saved_battery_sha256']==digest(after)
            row = dict(before_sha256=digest(battery),after_sha256=digest(after),map=expected_map,xy=[x,y],surf=surf,
                       second_continue_sha256=digest(output/case/'2/cold-boot.json'))
            if case in CUTS or case in POCKETS:
                for sym,addr in [('gMain',0x030067d4),('gPlayerAvatar',0x02001560),
                                 ('gSaveBlock1Ptr',0x030052cc),('gObjectEvents',0x02001590)]:
                    assert table[sym][0]==addr
                core = ctypes.CDLL(str(library.resolve()))
                core.image.restype = ctypes.c_void_p
                try:
                    run = Run(core,rom,after,folder,table['CB2_Overworld'][0]|1)
                    spec = CONTROLS['destino-'+(case if case in CUTS else 'oeste')]
                    for direction,xy in ((spec[3],spec[5:7]),(spec[7],(x,y))):
                        run.walk(direction,1)
                        assert run.position()==xy and list(run.location())==expected_map
                        assert core.read8(table['gPlayerAvatar'][0]) & 8
                    row['surf_roundtrip'] = [[x,y],list(spec[5:7]),[x,y]]
                finally:
                    core.stop()
            cases[case] = row
        report = dict(edition=edition,old_rom_sha256=digest(old_rom),candidate_sha256=digest(rom),
                      compiled_sha256=digest(source/'pokeemerald.gba'),elf_sha256=digest(source/'pokeemerald.elf'),
                      marker_sha256=digest(marker),rules_offset=rules,compiled_positions=coverage,cases=cases)
        (output/'resumo.json').write_text(json.dumps(report,indent=2)+'\n')


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('edition',choices=['Normal','Hard'])
    for arg in ('source','old_rom','library','output'):
        parser.add_argument(arg,type=Path)
    args = parser.parse_args()
    replay(args.source,args.old_rom,args.edition,args.library,args.output)
