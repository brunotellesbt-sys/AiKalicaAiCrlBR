"""Rehearse the 96.6 handoff on copies of #221 or its #215 parent."""

import argparse
import ctypes
import json
import sys
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from zipfile import ZipFile

from transferir import BEACH, TERRAIN_SHA, attach

# isort: split
from build_gen1_4_good_rod import apply
from cameras import inspect
from cavernas import HALL, MODS, NEW_MARKERS, ROOT, patch
from costa_teste import fixture
from margem import AREA, fixture_chart
from partidas import areas, old_doors, reopen
from teste import exercise, maps, panorama, play

sys.path[:0] = [str(MODS / f"gen1-4-{m}") for m in ("vestibulos", "regiao-continue")]
import regiao
import vestibulos

LUA = ROOT / "Aqui/provas-gen1-4/ia3/lua"


def safeguards(coast):
    offset = patch.entrance(coast, *HALL, 0) + 6
    layout = patch.ptr(coast, patch.header(coast, *BEACH))
    grid = patch.ptr(coast, layout + 12)
    link = patch.ptr(coast, patch.header(coast, *BEACH) + 12)
    for pos, bad, error in [
        (offset, bytes(reversed(BEACH)), "Unexpected door"),
        (grid + 2 * (53 * 11 + 36), b"\x75\x04", "Unexpected Moon-Dream"),
        (patch.ptr(coast, link + 4) + 4, b"\x06", "Expected a reciprocal"),
    ]:
        broken = bytearray(coast)
        broken[pos : pos + len(bad)] = bad
        try:
            attach(broken)
        except ValueError as exc:
            assert error in str(exc), exc
        else:
            raise AssertionError(("bad coast accepted", pos))


def campaign(source, ed):
    hashes = json.loads((regiao.HERE / "manifest.json").read_bytes())[ed]
    release = MODS / "gen1-4-escadas-ligas"
    manifest = json.loads((release / "manifest.json").read_bytes())[ed]
    if sha256(source).hexdigest() == manifest["rom_sha256"]:
        return source
    assert sha256(source).hexdigest() == hashes["parent_sha256"]
    fixed = regiao.fix(source)
    assert sha256(fixed).hexdigest() == hashes["rom_sha256"]
    parent = vestibulos.transform(fixed)
    assert parent == regiao.fix(vestibulos.transform(source))
    bps = (release / f"{ed}.bps").read_bytes()
    assert sha256(bps).hexdigest() == manifest["bps_sha256"]
    assert sha256(parent).hexdigest() == manifest["rom_sha256"]
    assert apply(bps, source) == parent
    return parent


def prepare(source, ed, archive):
    parent = campaign(source, ed)
    assert sha256(archive.read("praia.bin")).hexdigest() == TERRAIN_SHA
    coast = fixture(parent, beach=BEACH)
    art = fixture_chart(coast, archive, ed)
    safeguards(coast)
    data = attach(coast)
    expected = [
        (dex, room, *NEW_MARKERS.get(dex, (x, y)), kind, how)
        for dex, room, x, y, kind, how in patch.AREA.iter_unpack(coast[AREA])
    ]
    assert list(patch.AREA.iter_unpack(data[AREA])) == expected
    return (
        parent,
        data,
        {
            "campaign": sha256(source).hexdigest(),
            "parent": sha256(parent).hexdigest(),
            "coast": sha256(coast).hexdigest(),
            "candidate": sha256(data).hexdigest(),
            "area": sha256(data[AREA]).hexdigest(),
            "chart": art,
            "beach": BEACH,
        },
    )


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("edition", choices=["Normal", "Hard"])
    for name in ["rom", "bridge", "output"]:
        p.add_argument(name, type=Path)
    args = p.parse_args()
    ed = args.edition
    out = args.output / ed
    out.mkdir(exist_ok=True, parents=True)
    high = (
        ROOT
        / "Aqui/provas-ia2-gen1-4/24-insignias"
        / (ed.lower() + "-24-insignias.sav")
    )
    with (
        TemporaryDirectory() as td,
        ZipFile(LUA / "provas.zip") as proof,
        ZipFile(LUA / "compatibilidade.zip") as pairs,
    ):
        tmp = Path(td)
        parent, data, report = prepare(args.rom.read_bytes(), ed, proof)
        before = tmp / "before.gba"
        before.write_bytes(parent)
        config = SimpleNamespace(rom=before, edition=ed, bridge=args.bridge)
        exercise(config, out, parent, data, beach=BEACH)
        core = ctypes.CDLL(str(args.bridge.resolve()))
        core.image.restype = ctypes.c_void_p
        rom = tmp / (ed + ".gba")
        rom.write_bytes(data)
        records, cart, _ = maps(data, parent, beach=BEACH)
        report["doors"] = old_doors(
            core, args.rom.resolve(), rom, cart, records[492], high, tmp, out
        )
        report["saves"] = reopen(core, rom, cart, ed, tmp, out, proof, pairs)
        report["area_views"] = areas(core, rom, ed, tmp, out)
        with play(core, rom, high, tmp) as run:
            report["cameras"] = inspect(run, data, out, beach=BEACH)
        with play(core, rom, high, tmp) as run:
            panorama(run, out, full=True, beach=BEACH)
        (out / "transferencia.json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
