"""Executa a revisão histórica da IA 4, com os hashes da distribuição #240."""

import json
import sys
from pathlib import Path

sys.path.insert(0, "Aqui/provas-gen1-4/ia4/ginasios")
import revisao

ed, bridge, out = sys.argv[1:]
assert ed in ("Normal", "Hard") and __debug__
rom = Path("roms") / f"Pokemon-Journey-Gen1-4-{ed}.gba"
release = json.loads(Path("mods/hoenn/gen1-4-npc-117/manifest.json").read_bytes())
revisao.MANIFEST = {key: {"target": r["rom_sha256"]} for key, r in release.items()}
sys.argv = [sys.argv[0], ed, str(rom), bridge, str(Path(out) / ed)]
revisao.main()
