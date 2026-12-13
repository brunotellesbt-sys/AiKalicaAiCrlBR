"""Temporary exit for the IA 3 walk. Never use this fixture to publish the campaign."""
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / 'tools/hoenn'))
from candidate_layer import Layer
from prepare_lunar_beach import PRIOR, LAYER, MID, stage

FIXTURE = 'lunar-exit-fixture'


def prepare(directory):
    stage(directory)
    layer = Layer(directory, FIXTURE, PRIOR + [LAYER])
    if previous := layer.existing():
        return previous
    path = 'data/maps/JourneySanctuaryEclipse/map.json'
    hall = json.loads((directory / path).read_bytes())
    door = hall['warp_events'][0]
    if door != dict(x=14, y=19, elevation=0, dest_map='MAP_JOURNEYATLASCAVE13', dest_warp_id='0'):
        raise ValueError('Lobby changed. Use the coordinated interior instead of this fixture.')
    door['dest_map'] = MID
    layer.stage(path, json.dumps(hall, indent=2) + '\n')
    return layer.finish(parent=LAYER, test_only=True)


if __name__ == '__main__':
    print(prepare(Path(sys.argv[1])))
