"""Reproduz os BPS e verifica a composição com a oficina e o ginásio de Flannery."""

import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from norman import HERE, PARENT, apply, bps, combine, package, repair, sha256

WORKSHOP = HERE.parent / "gen1-4-lavender-workshop"
INDEX = json.loads((WORKSHOP / "validation.json").read_bytes())
COMBINED = HERE / "completa"


def lavender(edition, updated, directory):
    entry = INDEX[edition]["recovery"]
    patch = (WORKSHOP / entry["patch"]).read_bytes()
    if sha256(patch).hexdigest() != entry["bps"] or sha256(updated).hexdigest() != entry["parent"]:
        raise ValueError("Base ou BPS de Lavender divergente")
    base = apply(patch, updated)
    if sha256(base).hexdigest() != entry["target"]:
        raise ValueError("Saída do #195 divergente")
    final = repair(base, True)

    # Os mesmos 30 bytes devem mudar exatamente da mesma forma nas duas bases.
    def changes(a, b):
        return [(i, x, y) for i, (x, y) in enumerate(zip(a, b, strict=True)) if x != y]

    diff = changes(updated, repair(updated, True))
    if len(diff) != 30 or changes(base, final) != diff:
        raise ValueError("Interferência entre a oficina e as correções de campanha")
    delta = bps(base, final)
    if apply(delta, base) != final:
        raise ValueError("BPS de integração divergente")
    (directory / f"{edition}-apos-195.bps").write_bytes(delta)
    return final, {
        "parent_sha256": entry["target"],
        "patch_sha256": sha256(delta).hexdigest(),
        "rom_sha256": sha256(final).hexdigest(),
    }


def lavaridge(edition, updated, workshop):
    # Os dois lotes partiram do mesmo #192. Nunca aplique um BPS do #192
    # à saída de outro. Confira cada alteração contra a mesma base.
    folder = HERE.parent / "gen1-4-lavaridge"
    entry = json.loads((folder / "manifest.json").read_bytes())[edition]
    patch = (folder / f"{edition}-apos-192.bps").read_bytes()
    if sha256(patch).hexdigest() != entry["bps_192"] or sha256(updated).hexdigest() != entry["parent"]:
        raise ValueError("Base ou BPS de Lavaridge divergente")
    gym = apply(patch, updated)
    if sha256(gym).hexdigest() != entry["target"]:
        raise ValueError("Saída do #196 divergente")
    out = bytearray(workshop)
    for i, (old, new) in enumerate(zip(updated, gym, strict=True)):
        if old != new:
            if out[i] != old:
                raise ValueError(f"Colisão com Lavaridge em {i:#x}")
            out[i] = new
    return bytes(out)


def reproduce(folder, output, with_gym=False):
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        joint = root / "completa"
        joint.mkdir()
        for edition in ("Normal", "Hard"):
            source = (folder / f"{edition}.gba").read_bytes()
            if sha256(source).hexdigest() != PARENT[edition]["rom_sha256"]:
                raise ValueError(f"Base incorreta para {edition}")
            for directory in (root, joint):
                record = package(edition, source, directory, directory == joint)
                manifest = HERE / directory.relative_to(root) / "validation.json"
                if record != json.loads(manifest.read_bytes())[edition]:
                    raise ValueError(f"Manifesto divergente em {directory}")
            final, record = lavender(edition, combine(edition, source), joint)
            if record != json.loads((COMBINED / "oficina.json").read_bytes())[edition]:
                raise ValueError(f"Manifesto divergente após o #195 em {edition}")
            if with_gym:
                final = lavaridge(edition, combine(edition, source), final)
                expected = json.loads((COMBINED / "lavaridge.json").read_bytes())[edition]
                if sha256(final).hexdigest() != expected:
                    raise ValueError(f"Composição com o #196 divergente em {edition}")
            if output:
                with (output / f"{edition}.gba").open("xb") as f:
                    f.write(final)
            print(edition, record["rom_sha256"])
        for patch in root.rglob("*.bps"):
            if patch.read_bytes() != (HERE / patch.relative_to(root)).read_bytes():
                raise ValueError(f"BPS divergente em {patch.name}")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("base", type=Path, help="Pasta com Normal.gba e Hard.gba do #188")
    p.add_argument("--saida", type=Path, help="Pasta para salvar as duas candidatas após o #195")
    p.add_argument("--lavaridge", action="store_true", help="Conferir também a composição com o #196")
    args = p.parse_args()
    reproduce(args.base, args.saida, args.lavaridge)
