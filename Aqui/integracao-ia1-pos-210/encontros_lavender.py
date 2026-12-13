"""Compara o piloto de Lavender sobre o #205 e a campanha do #215."""

import argparse
import ctypes
from hashlib import sha256
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PILOT = ROOT / "Aqui/provas-gen1-4/ia4/lavender/piloto"
sys.path[:0] = [
    str(PILOT),
    str(ROOT / "Aqui/ia5-camaras-e-treino/lavender"),
    str(ROOT / "tools/hoenn"),
]
from teste import SAVE_FLAGS, candidate, maps, play
from provas import (
    BATTLE, DEX, PAIRS, SITES, Services, battle, end_without_catching, in_order,
    stock_ball, throw, visit,
)
from verify_gen1_4_atlas_campaign import changed_bytes
from build_gen1_4_good_rod import apply


def digest(data):
    return sha256(data).hexdigest()


def compose(ed, old, public):
    pack = ROOT / "mods/hoenn/gen1-4-varas-sevii"
    hashes = json.loads((pack / "manifest.json").read_bytes())[ed]
    delta = (pack / f"{ed}.bps").read_bytes()
    extra = ROOT / "mods/hoenn/gen1-4-fachadas-tutor"
    joint = json.loads((extra / "manifest.json").read_bytes())[ed]
    patch = (extra / f"{ed}.bps").read_bytes()
    assert digest(old) == hashes["parent_sha256"] and digest(delta) == hashes["bps_sha256"]
    intermediate = apply(delta, old)
    assert digest(intermediate) == hashes["rom_sha256"] == joint["parent_sha256"]
    assert digest(patch) == joint["bps_sha256"] and apply(patch, intermediate) == public
    assert digest(public) == joint["rom_sha256"]
    prior = candidate(old, ed)
    baseline = json.loads((PILOT / "v12" / ed / "resultado.json").read_bytes())
    assert digest(prior) == baseline["private_sha256"]
    merged = candidate(public, ed)
    assert len(old) == len(public) == len(prior) == len(merged) == 33554432
    release, pilot = changed_bytes(old, public), changed_bytes(old, prior)
    assert len(changed_bytes(old, intermediate)) == 226
    assert not release.keys() & pilot.keys()
    assert changed_bytes(prior, merged) == release and changed_bytes(public, merged) == pilot
    area = {p for p in pilot if 0x90495C <= p < 0x9098B4}
    assert len(area) == 6
    return merged, dict(
        base_205=digest(old), base_210=digest(intermediate), campanha=digest(public), piloto_205=digest(prior),
        piloto_atual=digest(merged), bytes_piloto=len(pilot), bytes_campanha=len(release),
        bytes_area=sorted(area),
    )


def surf_ko(run):
    # Keep Swampert's original Surf. Limit stat adjustments to this battle.
    c = run.c
    player, opponent = 0x020003D4, 0x02000460
    assert c.read16(player) == 260 and c.read16(player + 16) == 57
    c.write16(player + 6, 1200)
    c.write16(player + 8, 1800)
    c.write16(opponent + 10, 20)
    run.press(1, wait=50)
    run.press(128, wait=25)
    run.press(1, wait=25)
    assert c.read16(0x02000298) == 57
    for _ in range(120):
        if run.unlocked():
            break
        run.press(1 if c.read32(0x030067D8) == BATTLE else 2, wait=80)
    assert run.unlocked() and c.read8(0x02000148) == 1


def retry_room(core, rom, seed, tmp, dex, site):
    flag = SAVE_FLAGS[dex]
    with play(core, rom, seed, tmp) as run:
        svc = Services(run)
        svc.native(0x0820E47C)  # HealPlayerParty
        saves = {}
        for action in ("fuga", "nocaute", "captura"):
            assert not svc.native(DEX, dex, 1) and not run.flag(flag)
            assert visit(run, site)
            if action == "captura":
                stock_ball(run)
            battle(run, dex, site)
            if action == "fuga":
                assert end_without_catching(run, True) == 4
            elif action == "nocaute":
                surf_ko(run)
            else:
                throw(run)
            battery = tmp / f"{dex}-{action}.sav"
            saves[action] = svc.save_and_continue(battery)
            assert digest(battery.read_bytes()) == saves[action]
            caught = action == "captura"
            assert bool(svc.native(DEX, dex, 1)) == run.flag(flag) == caught
        assert not visit(run, site)
    return dict(dex=dex, saves=saves, reabriu_apos_fuga=True, reabriu_apos_nocaute=True,
                reabriu_apos_captura=False)


def test(core, ed, games, base, folder):
    name = f"Pokemon-Journey-Gen1-4-{ed}.gba"
    public = (games / name).read_bytes()
    merged, report = compose(ed, (base / name).read_bytes(), public)
    rom = folder / name
    rom.write_bytes(merged)
    seeds = ROOT / "Aqui/provas-ia2-gen1-4/24-insignias"
    high = seeds / f"{ed.lower()}-24-insignias.sav"
    report["origem"] = digest(high.read_bytes())
    records, cart, _ = maps(merged, public)
    report["mewtwo"] = []
    for first, second in (PAIRS[150], PAIRS[150][::-1]):
        row = in_order(core, rom, high, folder, 150, first, second)
        assert row["save_sha256"] == digest((folder / f"{first}.sav").read_bytes())
        report["mewtwo"].append(row)
        print(ed, first, row["segundo_apos_continue"], flush=True)
    report["retorno"] = []
    for dex, record in sorted(records.items()):
        room = record["room"]
        x, y = record["position"]
        site = str(dex)
        SITES[site] = (cart.map_ids[cart.symbols[room]], (x, y + 1), 1)
        try:
            row = retry_room(core, rom, high, folder, dex, site)
        finally:
            del SITES[site]
        report["retorno"].append(row)
        print(ed, dex, "fuga, nocaute e nova batalha", flush=True)
    return report


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Execute sem -O")
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("base205", "games", "bridge", "output"):
        parser.add_argument(arg, type=Path)
    args = parser.parse_args()
    core = ctypes.CDLL(str(args.bridge.resolve()))
    core.image.restype = ctypes.c_void_p
    args.output.mkdir(exist_ok=True, parents=True)
    result = {}
    with ZipFile(args.output / "batalhas.zip", "w", compression=ZIP_DEFLATED) as archive:
        for ed in ("Normal", "Hard"):
            with TemporaryDirectory() as tmp:
                folder = Path(tmp)
                result[ed] = test(core, ed, args.games, args.base205, folder)
                # Keep only the native battle batteries, never the temporary cartridge.
                names = [f"{site}.sav" for site in PAIRS[150]]
                names.extend(f"{r['dex']}-{a}.sav" for r in result[ed]["retorno"] for a in r["saves"])
                for name in names:
                    archive.write(folder / name, f"{ed}/{name}")
    (args.output / "encontros.json").write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n")
