"""Negative control for #236. Exits nonzero while early Rocket occupation is visible."""
import json
from pathlib import Path
import sys
from zipfile import ZipFile


def conflicts(rows):
    if len(rows) != 12 or len({row['name'] for row in rows}) != 12:
        raise ValueError('Amostra incompleta')
    for row in rows:
        kanto = row['before']['insignias'][1].bit_count()
        guards = {int(n) for n in row['actors'] if 1 <= int(n) <= 8}
        # The two six-badge pre-victory seeds have completed the prerequisites.
        eligible = kanto >= 6 and not row['won']
        if bool(guards) != eligible:
            yield f"{row['name']} · Kanto {kanto} · guardas {sorted(guards)}"


if __name__ == '__main__':
    # Pass a fresh output folder from entrada.py to exercise a future candidate.
    failed = False
    for edition in ('Normal','Hard'):
        if len(sys.argv) > 1:
            data = (Path(sys.argv[1])/edition/'entrada.json').read_bytes()
        else:
            with ZipFile(Path(__file__).with_name(f'entrada-{edition}.zip')) as z:
                data = z.read('entrada.json')
        errors = list(conflicts(json.loads(data)))
        print(edition, len(errors), 'divergências')
        for error in errors:
            print(error)
        failed |= bool(errors)
    raise SystemExit(int(failed))
