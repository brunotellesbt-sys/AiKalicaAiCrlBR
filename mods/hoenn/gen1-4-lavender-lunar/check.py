"""Verify both parents and replay the two lunar campaign patches without a compiler."""
from hashlib import sha256
import json
from pathlib import Path
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
PROOF = HERE.parents[2] / 'Aqui/provas-gen1-4/ia3/campanha-lunar/provas.zip'
MANIFEST_SHA = '89cbdbed5181c5005b6576e37407554a62e0fc2b62a87a2467187a6a1032ef6b'
PROOF_SHA = 'f683495f6c9fe2204b20d3db72a08b5cf2d3c656cf26129e7f89e27a0b05d21d'


def digest(data):
    return sha256(data).hexdigest()


def metadata(edition):
    raw = (HERE / 'manifest.json').read_bytes()
    if digest(raw) != MANIFEST_SHA:
        raise ValueError('Changed lunar campaign manifest')
    return json.loads(raw)[edition]


def evidence(edition, parent, target):
    if digest(PROOF.read_bytes()) != PROOF_SHA:
        raise ValueError('Changed lunar campaign evidence')
    with ZipFile(PROOF) as z:
        def read(name):
            return json.loads(z.read(f'{edition}/{name}.json'))

        surf = read('surf/percurso')
        doors = read('portas/portas')
        captures = read('portas/resultado')
        dex = read('dex/dex')
        if (any(run['rom'] != target for run in [surf, doors, dex, read('surf/encontros')])
                or captures['private_sha256'] != target or captures['base_sha256'] != parent
                or doors['parent'] != parent or surf['parent'] != parent
                or read('surf/campanha')['rom'] != parent
                or len(surf['cases']) != 6 or len(surf['journey']['track']) != 164
                or len(doors['saves']) != 29 or any(s['after'] != 13 for s in doors['saves'].values())
                or len(dex['counts']) != 493 or dex['counts'][455:457] != [131, 131]):
            raise ValueError(f'Incomplete lunar campaign evidence for {edition}')


def install(parent, edition, apply):
    row = metadata(edition)
    patch = (HERE / (edition + '.bps')).read_bytes()
    if digest(parent) != row['parent_sha256'] or digest(patch) != row['bps_sha256']:
        raise ValueError(f'Unexpected parent or patch for Moon-Dream {edition}')
    result = apply(patch, parent)
    if len(result) != 0x2000000 or digest(result) != row['rom_sha256']:
        raise ValueError(f'Unexpected lunar campaign for {edition}')
    evidence(edition, row['parent_sha256'], row['rom_sha256'])
    return result
