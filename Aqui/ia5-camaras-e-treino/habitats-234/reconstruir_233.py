"""Extract the #233 controls from the pinned #228 input in an empty folder."""

import argparse
import base64
import json
from pathlib import Path
import subprocess
import sys

from habitats import HERE, ROOT, digest, path_for

sys.path.insert(0, str(ROOT / "tools/unova"))
from bps import apply

PARENT = "6b8a9bc9878c44f1fc2a6c24ec7fcec2b3330593"
REF = "772b909b41aa54737dd2c34908cbf114f4fe25dd"


def main():
    arg = argparse.ArgumentParser(description=__doc__)
    arg.add_argument("out", type=Path)
    arg.add_argument("--bps", type=Path, help="BPS locais do commit fixado em vez de gh api")
    a = arg.parse_args()
    a.out.mkdir(exist_ok=True, parents=True)
    if any(a.out.iterdir()):
        raise ValueError("Use uma pasta vazia")
    for ed, expected in json.loads((HERE / "pr-233.json").read_bytes()).items():
        name = path_for(ed)
        parent = subprocess.check_output(["git", "show", f"{PARENT}:roms/{name}"], cwd=ROOT)
        if a.bps:
            patch = (a.bps / f"{ed}.bps").read_bytes()
        else:
            endpoint = f"repos/brunotellesbt-sys/AiKalicaAiCrlBR/contents/mods/hoenn/gen1-4-lavender-lunar/{ed}.bps?ref={REF}"
            patch = base64.b64decode(subprocess.check_output(["gh", "api", endpoint, "--jq", ".content"]))
        if digest(parent) != expected["parent_sha256"] or digest(patch) != expected["bps_sha256"]:
            raise ValueError(f"Base ou BPS incorreto para {ed}")
        result = apply(patch, parent)
        if digest(result) != expected["rom_sha256"]:
            raise ValueError(f"Saída incompatível para {ed}")
        (a.out / name).write_bytes(result)


if __name__ == "__main__":
    main()
