"""Repete a abertura e a navegação nas três páginas com a montagem de Lavender."""

import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "estojo"))
import validar

if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Execute sem -O")
    roms, lib, out = sys.argv[1:]
    manifest = HERE.parents[3] / "mods/hoenn/gen1-4-lavender-norte/manifest.json"
    validar.ROMS = {
        ed: row["rom_sha256"] for ed, row in json.loads(manifest.read_bytes()).items()
    }
    for ed in validar.ROMS:
        rom = Path(roms) / f"Pokemon-Journey-Gen1-4-{ed}.gba"
        sys.argv = [validar.__file__, ed, str(rom), lib, str(Path(out) / ed)]
        validar.main()
