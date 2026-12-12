"""Check the pilot coastline through every tide phase and from both maps."""

import json
import tempfile
from hashlib import sha256
from pathlib import Path

# isort: off
from vistas import play, settings
from piloto import pilot
from cameras import inspect
from praia_teste import panorama
# isort: on


def main():
    a = settings()
    data = pilot(a.rom.read_bytes())
    out = a.out / "piloto"
    out.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        rom = tmp / "private.gba"
        rom.write_bytes(data)
        with play(a.core, rom, a.save, tmp) as run:
            result = inspect(run, data, out)
        with play(a.core, rom, a.save, tmp) as run:
            panorama(run, out, full=True)
    result["rom_sha256"] = sha256(data).hexdigest()
    (out / "cameras.json").write_text(json.dumps(result, indent=2) + "\n")
    print(a.ed, len(result["phases"]), "animation phases")


if __name__ == "__main__":
    main()
