"""Monte as quatro ROMs de referência e os seis saves da primeira parte."""
import argparse
import errno
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "tools/unova"))
from bps import apply


def blob(revision, path):
    return subprocess.check_output(["git", "-C", str(ROOT), "cat-file", "blob", f"{revision}:{path}"])


def checked(data, expected, name):
    digest = hashlib.sha256(data).hexdigest()
    if digest != expected:
        raise ValueError(f"{name}: SHA-256 {digest}, esperado {expected}")
    return data


def prepare(base, staging, proof):
    avatar_revision = proof["fonte_pr_150"]
    coast_revision = proof["fonte_pr_151"]
    digests = {}

    def save(relative_path, data, expected):
        dest = staging / relative_path
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(checked(data, expected, relative_path))
        digests[relative_path] = expected

    for edition, hashes in proof["roms_por_edicao_e_pr"].items():
        stem = f"Pokemon-Journey-Gen1-4-{edition}"
        filename = stem + ".gba"
        frontier = checked((base / filename).read_bytes(), hashes["141"], filename)
        dex = checked(apply(blob(coast_revision, f"mods/hoenn/frontier-dex-habitats/{edition}.bps"), frontier),
                      hashes["143"], f"#143 {edition}")
        coast = checked(apply(blob(coast_revision, f"mods/hoenn/coastal-frontier/{edition}.bps"), dex),
                        hashes["147"], f"#147 {edition}")
        avatar_patch = blob(avatar_revision, f"mods/hoenn/persistent-avatar/{edition}.bps")
        postgame_patch = blob(coast_revision, f"mods/hoenn/gen1-4-campaign-retest/coastal-frontier/{stem}.bps")
        save(f"protagonista/{filename}", apply(avatar_patch, dex), hashes["150"])
        save(f"costa-pos-jogo/{filename}", apply(postgame_patch, coast), hashes["151"])

    for record in proof["retomadas"]["resultado_identico_nas_duas_edicoes"]:
        name = record["arquivo"]
        save(f"saves/{name}", blob(avatar_revision, f"Aqui/ia5-protagonista/saves/{name}"), record["bateria_sha256"])

    lines = [f"{digest}  {name}\n" for name, digest in sorted(digests.items())]
    (staging / "SHA256SUMS").write_text("".join(lines), encoding="ascii")
    return digests


def deliver(base, target):
    proof = json.loads((HERE / "conferencia.json").read_bytes())
    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=target.parent) as scratch:
        staging = Path(scratch) / "entrega"
        staging.mkdir()
        digests = prepare(base, staging, proof)
        try:
            os.rename(staging, target)
        except OSError as error:
            if error.errno not in (errno.EEXIST, errno.ENOTEMPTY) or not target.is_dir():
                raise
            # A previous run may already have delivered the same files.
            for name, expected in digests.items():
                checked((target / name).read_bytes(), expected, target / name)
            if (target / "SHA256SUMS").read_bytes() != (staging / "SHA256SUMS").read_bytes():
                raise ValueError(f"Manifesto divergente em {target}")
    print(f"Entrega conferida em {target} (4 ROMs e 6 saves).")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", type=Path, required=True, help="pasta das duas ROMs phione-frontier do #141")
    parser.add_argument("--saida", type=Path, required=True, help="pasta para o material da integração")
    args = parser.parse_args()
    try:
        deliver(args.base, args.saida)
    except (ValueError, OSError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"Falha ao preparar a entrega: {error}\n")
