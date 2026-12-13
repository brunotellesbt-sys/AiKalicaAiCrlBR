"""Replay the separate #207 coastline, explicitly checking both patch orders."""

import json
import tempfile
from hashlib import sha256
from pathlib import Path
from types import SimpleNamespace

# isort: off
from salas import play, settings
from vestibulos import transform
from piloto import pilot
from fachadas import transform as beach
from teste import exercise
from cameras import inspect
# isort: on


def main():
    a = settings()
    campaign = a.rom.read_bytes()
    both = pilot(campaign)
    assert both == transform(beach(pilot(a.old.read_bytes()))[0])
    out = a.out / "lavender"
    out.mkdir(exist_ok=True)
    args = SimpleNamespace(edition=a.ed, rom=a.rom, bridge=a.bridge)
    exercise(args, out, campaign, both)
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        rom = tmp / "private.gba"
        rom.write_bytes(both)
        with play(a.core, rom, a.save, tmp) as run:
            result = inspect(run, both, out)
    result["rom_sha256"] = sha256(both).hexdigest()
    (out / "cameras.json").write_text(json.dumps(result, indent=2) + "\n")
    print(a.ed, "ok")


if __name__ == "__main__":
    main()
