"""Cross the Gen 1–4 Pokédex rows with the source census of reachable encounter tiles."""
import argparse
import csv
import gzip
import hashlib
import json
from collections import defaultdict
from pathlib import Path

from atlas_surf_ecology import DEX_ROW

ROOT = Path(__file__).resolve().parents[2]


def rebuild_census(source, inventory_source, output):
    from candidate_layer import Layer
    from prepare_atlas_route_pruning import PROJECTION_MARKER_SHA
    from prepare_atlas_surf_redesign import source_audit
    from prepare_phione_egg import LAYER, PRIOR
    from validate_atlas_surf_ecology_source import census

    layer = Layer(source, 'audit', [*PRIOR, LAYER])
    layer.expected['.journey-coastal-world-map'] = PROJECTION_MARKER_SHA
    atlas = json.loads((source / '.journey-atlas-surf-layout').read_bytes())
    atlas.update(json.loads((source / '.journey-atlas-route-pruning').read_bytes()))
    view, physical, graph, _ = source_audit(layer, atlas, inventory_source=inventory_source)
    reachable = defaultdict(set)
    for key, component in zip(graph.keys, graph.labels):
        if component == graph.ocean_component:
            name, x, y = graph.location(key // 32)
            reachable[name].add((x, y))
    baseline = ROOT / 'mods/hoenn/versions/evidence/atlas-surf-layout/ecology/graph-bounded.json.gz'
    retired = json.loads(gzip.decompress(baseline.read_bytes()))['retired_maps']
    result = census(view, retired_maps=retired, reachable_cells=reachable)
    local = census(view, retired_maps=retired)
    output.mkdir(parents=True, exist_ok=True)
    for name, data in [('physical-source', physical), ('censo', result), ('censo-local', local)]:
        raw = json.dumps(data, sort_keys=True, separators=(',', ':')).encode()
        (output / (name + '.json.gz')).write_bytes(gzip.compress(raw, mtime=0))
    return output / 'censo.json.gz'


def audit(source, census_path, output, local_path=None):
    def source_json(path):
        return json.loads((source / path).read_bytes())

    output.mkdir(parents=True, exist_ok=True)
    catalog = json.loads((ROOT / 'tools/hoenn/catalog_metadata.json').read_text())
    census = json.loads(gzip.decompress(census_path.read_bytes()))
    if not census['graph_reachable_cells_supplied']:
        raise ValueError('Expected the bounded habitat census')
    # Only accept the actual geometry and encounter inputs consumed by this census.
    for name, expected in census['source_inputs_sha256'].items():
        if hashlib.sha256((source / name).read_bytes()).hexdigest() != expected:
            raise ValueError('Census input changed: ' + name)
    families = {}
    for habitat in source_json('.journey-final-ecology')['generation4']['locations']:
        for family in habitat['families']:
            for species in family['species']:
                families[species['id']] = family['root']

    encounters = defaultdict(list)
    for row in census['map_areas']:
        for species in row['species']['493']:
            if not row['native_header_present'] or not row['trigger_sample']:
                continue
            map_id = census['map_constants'][row['map']]
            x, y = row['trigger_sample'][0]
            encounters[species].append((map_id, row['field'], x, y))

    local_matches = defaultdict(set)
    if local_path:
        local = json.loads(gzip.decompress(local_path.read_bytes()))
        if local['graph_reachable_cells_supplied'] or local['catalog_sha256'] != census['catalog_sha256']:
            raise ValueError('Expected the local terrain census for this catalog')
        for name, expected in local['source_inputs_sha256'].items():
            if hashlib.sha256((source / name).read_bytes()).hexdigest() != expected:
                raise ValueError('Local census input changed: ' + name)
        for row in local['map_areas']:
            if row['native_header_present'] and row['trigger_sample']:
                for species in row['species']['493']:
                    local_matches[species].add(local['map_constants'][row['map']])

    pins = defaultdict(list)
    header = (source / 'src/data/journey_world_dex_locations.h').read_text()
    for name, map_id, x, y, fixed, cap in DEX_ROW.findall(header):
        if cap in ('0', '4'):
            pins[name].append((map_id, int(fixed)))

    rows = []
    for number in range(1, 494):
        species = catalog['canonical_species'][str(number)]
        name = catalog['species'][str(species)]['name']
        places = pins[name]
        fixed = sorted({map_id for map_id, flag in places if flag})
        ordinary = sorted({map_id for map_id, flag in places if not flag})
        witnesses = sorted(set(encounters[species]))
        matching = sorted({map_id for map_id, *_ in witnesses} & set(ordinary))
        rows.append(dict(dex=number, especie=name.removeprefix('SPECIES_'),
                         raiz_familia_ecologica=families.get(species, ''),
                         mapas_area_fixa='|'.join(fixed), mapas_area_comum='|'.join(ordinary),
                         mapas_com_correspondencia_exata='|'.join(matching),
                         mapas_com_terreno_local='|'.join(sorted(set(ordinary) & local_matches[species])),
                         amostras_de_terreno='|'.join(f'{m}/{f}/{x},{y}' for m, f, x, y in witnesses),
                         origem_exclusiva_por_ovo='Manaphy + Ditto' if number == 489 else '—'))
    phione, manaphy = rows[488:490]
    if local_matches[489]:
        raise ValueError('Phione still present in local terrain census')
    if any(phione[k] for k in ('mapas_area_fixa', 'mapas_area_comum', 'amostras_de_terreno')):
        raise ValueError('Phione still has a Gen 1–4 habitat')
    if 'MAP_JOURNEYLEGENDROOM0490' not in manaphy['mapas_area_fixa'].split('|'):
        raise ValueError('Missing Manaphy chamber')
    with (output / 'habitats-gen1-4.tsv').open('w', newline='') as stream:
        table = csv.DictWriter(stream, fieldnames=rows[0], delimiter='\t', lineterminator='\n')
        table.writeheader()
        table.writerows(rows)
    return dict(especies=len(rows), especies_com_pino_fixo=sum(bool(r['mapas_area_fixa']) for r in rows),
                especies_com_terreno_no_censo=sum(bool(r['amostras_de_terreno']) for r in rows),
                especies_com_area_e_terreno_no_mesmo_mapa=sum(bool(r['mapas_com_correspondencia_exata']) for r in rows),
                especies_com_area_e_terreno_local=sum(bool(r['mapas_com_terreno_local']) for r in rows),
                censo_sha256=hashlib.sha256(census_path.read_bytes()).hexdigest())


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ('source', 'output'):
        parser.add_argument('--' + key, type=Path, required=True)
    inputs = parser.add_mutually_exclusive_group(required=True)
    inputs.add_argument('--census', type=Path)
    inputs.add_argument('--inventory-source', type=Path, help='Authenticated layer-171 source')
    parser.add_argument('--local-census', type=Path)
    args = parser.parse_args()
    path = args.census or rebuild_census(args.source, args.inventory_source, args.output)
    local_path = args.local_census or (args.output / 'censo-local.json.gz' if args.inventory_source else None)
    print(json.dumps(audit(args.source, path, args.output, local_path), indent=2))
