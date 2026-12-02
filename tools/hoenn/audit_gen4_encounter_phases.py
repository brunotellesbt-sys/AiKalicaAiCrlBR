"""Cross the 493 Pokédex entries with standard terrain and the three wild encounter phases."""
import argparse
import csv
import gzip
import hashlib
import json
from collections import defaultdict
from pathlib import Path

from aquatic_species import aquatic_ids
from atlas_surf_source import Source
from validate_atlas_surf_ecology_source import CompiledEcology, ROOT

DATA = ROOT / 'mods/hoenn/phione-egg/ecologia'
BANDS = ('0–5', '6–11', '12–16')


def audit(source, output):
    census = json.loads(gzip.decompress((DATA / 'censo-local.json.gz').read_bytes()))
    for name, digest in census['source_inputs_sha256'].items():
        if hashlib.sha256((source / name).read_bytes()).hexdigest() != digest:
            raise ValueError('Census input changed: ' + name)
    # This audit models the stage draw below; refuse to reuse it after a rule change.
    wild = ''.join((source / 'src/journey_wild.c').read_text().split())
    if 'stage=phase==0?0:phase==1?Random()%2:1+Random()%2;' not in wild:
        raise ValueError('Review the native stage draw before regenerating the table')
    view = Source(source)
    compiled = CompiledEcology(view)
    catalog = json.loads((ROOT / 'tools/hoenn/catalog_metadata.json').read_bytes())
    compiled.catalog = {int(key): row for key, row in catalog['species'].items()}
    compiled.aquatic = aquatic_ids(catalog['species'])
    phases = defaultdict(set)
    for row in census['map_areas']:
        island = row['map'] == 'Route130' and row['field'] == 'land_mons'
        terrain = bool(row['trigger_sample'])
        if not row['native_header_present'] or not (terrain or island):
            continue
        pool = compiled.pools[493].get((view.identities[row['owner']], row['area']), ())
        members = set()
        for phase, stages in zip(BANDS, ((0,), (0, 1), (1, 2))):
            for root in pool:
                if root not in compiled.catalog or compiled.catalog[root]['national_dex'] in compiled.event_dex:
                    continue
                eligible = compiled.members(root, 493, row['area'] in (1, 3), stages)
                for species in eligible:
                    phases[census['map_constants'][row['map']], species, island].add(phase)
                members.update(eligible)
        if terrain and members != set(row['species']['493']):
            raise ValueError(('Phase union disagrees with the terrain census', row['map'], row['field']))
    with (DATA / 'habitats-gen1-4.tsv').open() as stream:
        inventory = list(csv.DictReader(stream, delimiter='\t'))
    assert [int(row['dex']) for row in inventory] == list(range(1, 494))
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open('w', newline='') as stream:
        writer = csv.writer(stream, delimiter='\t', lineterminator='\n')
        writer.writerow(('dex', 'especie', 'familia_ecologica', 'mapas_analisados', 'fases_regionais', 'fases_por_mapa', 'obtencao_analisada'))
        for row in inventory:
            number = int(row['dex'])
            species = catalog['canonical_species'][str(number)]
            physical = row['mapas_com_terreno_local'].split('|') if row['mapas_com_terreno_local'] else []
            method = 'encontro no mapa indicado'
            conditional = False
            if number == 489:
                method = 'ovo de Manaphy com Ditto'
            elif row['mapas_area_fixa']:
                method, physical = 'local fixo', row['mapas_area_fixa'].split('|')
            elif number in (152, 153, 154):
                method, physical = 'encontro na sala interna', ['MAP_SEAFLOOR_CAVERN_ROOM1']
            elif number == 284:
                method, physical = 'evoluir Surskit no Nv. 22', ['MAP_CELADON_CITY']
                species = catalog['canonical_species']['283']
            elif number in (333, 334):
                method, physical, conditional = 'grama de Mirage Island', ['MAP_ROUTE130'], True
            by_map = {}
            if row['mapas_area_comum']:
                for place in physical:
                    available = phases[place, species, conditional]
                    if not available:
                        raise ValueError(('No phase for habitat', number, place))
                    by_map[place] = [band for band in BANDS if band in available]
            bands = {band for available in by_map.values() for band in available}
            if row['mapas_area_comum'] and not bands:
                raise ValueError(('No phase witness for this species', number, physical))
            writer.writerow((number, row['especie'], row['raiz_familia_ecologica'],
                             '|'.join(physical), '|'.join(b for b in BANDS if b in bands),
                             '|'.join(place + '=' + ','.join(values) for place, values in by_map.items()), method))


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--source', type=Path, required=True)
    cli.add_argument('--output', type=Path, required=True)
    args = cli.parse_args()
    audit(args.source, args.output)
