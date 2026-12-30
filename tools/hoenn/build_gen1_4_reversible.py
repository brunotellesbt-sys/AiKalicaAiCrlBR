"""Empacotar uma transformação de bytes em BPS de ida e volta nas duas edições."""
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path

ROOT = Path(__file__).resolve().parents[2]


def build_pair(base, out, manifest, apply_changes, meta):
    bps = run_path(str(ROOT / "tools/rom_hacks/remove_hm_walls.py"))["bps"]
    apply = run_path(str(ROOT / "tools/unova/bps.py"))["apply"]
    expected = json.loads(manifest.read_bytes())
    out.mkdir(parents=True, exist_ok=True)
    for ed in ("Normal", "Hard"):
        name = f"Pokemon-Journey-Gen1-4-{ed}.gba"
        original = (base / name).read_bytes()
        digest = sha256(original).hexdigest()
        if digest != expected[ed]["rom_sha256"]:
            raise ValueError(f"Usar a base {ed} de {manifest.parent.name}")
        result = apply_changes(original)
        (out / name).write_bytes(result)
        row = meta[ed] = {"parent_sha256": digest, "rom_sha256": sha256(result).hexdigest()}
        for suffix, old, new in [("", original, result), ("-volta", result, original)]:
            blob = bps(old, new)
            if apply(blob, old) != new:
                raise ValueError("Patch divergente")
            (out / (ed + suffix + ".bps")).write_bytes(blob)
            row[ed + suffix + "_sha256"] = sha256(blob).hexdigest()
        print(ed, row["rom_sha256"])
    (out / "manifest.json").write_text(json.dumps(meta, indent=2) + "\n")
