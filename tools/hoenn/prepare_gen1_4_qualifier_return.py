"""Release the player on a return visit to the Gen 1–4 qualifier plaza."""
import argparse
import json
from dataclasses import dataclass
from pathlib import Path

from prepare_frontier_qualifier_access import (
    QUALIFIER_ARRIVAL, QUALIFIER_OFFSET, pointer, sha256,
)
from rom_hacks.remove_hm_walls import bps
from unova.bps import apply


@dataclass(frozen=True)
class ParentBuild:
    sha256: dict[str, str]
    arrival_offset: int
    arrival: bytes
    release_offset: int


PARENTS = {
    "coastal-avatar": ParentBuild(
        {
            "Normal": "ea0e591174b9f654697a0773bf47e02dfb72d8c5e262cf6465f9ab788b4787d5",
            "Hard": "b3156c41640662fe36c550869bc5c1b2f30d22a7135249ab063fbf27388f2555",
        },
        0x3EF1DF,
        bytes.fromhex("23 45 13 17 08 21 0d 80 00 00 06 01 2c f5 3e 08 05 14 f2 3e 08"),
        0x3EF52B,
    ),
    "coastal-frontier": ParentBuild(
        {
            "Hard": "51638913bf492024b18b83a0c3e6195b857333f5915267da2de67eb27eb2d4cd",
            "Normal": "049122615e2edb5a506521abcb41174f548d5952265c6525f2b07686f2bbb550",
        },
        0x3EF0CF,
        bytes.fromhex("23 45 13 17 08 21 0d 80 00 00 06 01 1c f4 3e 08 05 04 f1 3e 08"),
        0x3EF41B,
    ),
    "gen1-4-postgame-repairs": ParentBuild(
        {
            "Hard": "a4ccf60f3a47faef2b17d1a4b80b72289f4dd3f43e5360d7a01eb8825ef8750b",
            "Normal": "32ec3f5fd1ed54f806bf7f249d0747aed4d9cb802023f5df49203c402a2703ef",
        },
        QUALIFIER_OFFSET, QUALIFIER_ARRIVAL, 0x3EF199,
    ),
    "phione-frontier": ParentBuild(
        {
            "Hard": "0dd6f8bdac897b2d2a6db34ce6649ed769a96719afc419b5d62561d804d9ab8e",
            "Normal": "766ba3fb327bdee60172b973dbd7a36ec383470098923e206a088eddd2fa7a76",
        },
        0x3EF057,
        bytes.fromhex("23 45 13 17 08 21 0d 80 00 00 06 01 a4 f3 3e 08 05 8c f0 3e 08"),
        0x3EF3A3,
    ),
}


def build(source, edition, parent):
    if sha256(source) != parent.sha256[edition]:
        raise ValueError(f"Unexpected Gen 1–4 {edition} ROM for the selected parent")
    offset = parent.arrival_offset
    if source[offset:offset + len(parent.arrival)] != parent.arrival:
        raise ValueError("Unexpected qualifier arrival script")
    if source[parent.release_offset:parent.release_offset + 2] != b"\x6b\x02":
        raise ValueError("Missing releaseall/end at JourneyQualifier_Release")
    false_target = offset + 12
    if source[false_target:false_target + 4] != pointer(parent.release_offset + 1):
        raise ValueError("Unexpected destination for an unavailable qualifier")

    # The coordinate event has already taken control of the player here.
    result = bytearray(source)
    result[false_target:false_target + 4] = pointer(parent.release_offset)
    return bytes(result)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-dir", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--parent", choices=PARENTS, required=True)
    args = parser.parse_args()
    parent = PARENTS[args.parent]
    manifest = {}
    patches = {}
    for edition in parent.sha256:
        name = f"Pokemon-Journey-Gen1-4-{edition}"
        source = (args.base_dir / f"{name}.gba").read_bytes()
        target = build(source, edition, parent)
        patch = bps(source, target)
        if apply(patch, source) != target:
            raise ValueError(f"BPS round trip failed for {edition}")
        patches[f"{name}.bps"] = patch
        manifest[edition] = {
            "source_sha256": sha256(source),
            "rom_sha256": sha256(target),
            "patch_sha256": sha256(patch),
        }
    args.output.mkdir(parents=True, exist_ok=True)
    for name, patch in patches.items():
        (args.output / name).write_bytes(patch)
    (args.output / "builds.json").write_text(json.dumps(manifest, indent=2) + "\n")


if __name__ == "__main__":
    main()
