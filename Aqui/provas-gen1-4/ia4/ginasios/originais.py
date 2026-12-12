"""Photograph both ends of the 16 original gym maps assigned to IA 4."""

import argparse
import csv
import ctypes
import hashlib
import json
from pathlib import Path
import struct
import sys
import tempfile

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
sys.path[:0] = [
    str(HERE.parent / "estojo"),
    str(HERE.parent / "mapas"),
    str(HERE.parent),
]
from campo import place_outside
from portas import Cart
from validar import ROOT, Run, capture

# Local object IDs taken from the compiled leader scripts. Both twins use
# the same battle script and have independent map objects.
GYMS = {
    "Hoenn": [
        ("Rustboro", "MAP_RUSTBORO_CITY_GYM", (1,)),
        ("Dewford", "MAP_DEWFORD_TOWN_GYM", (1,)),
        ("Mauville", "MAP_MAUVILLE_CITY_GYM", (1,)),
        ("Lavaridge", "MAP_LAVARIDGE_TOWN_GYM_1F", (1,)),
        ("Petalburg", "MAP_PETALBURG_CITY_GYM", (1,)),
        ("Fortree", "MAP_FORTREE_CITY_GYM", (1,)),
        ("Mossdeep", "MAP_MOSSDEEP_CITY_GYM", (1, 9)),
        ("Sootopolis", "MAP_SOOTOPOLIS_CITY_GYM_1F", (1,)),
    ],
    "Kanto": [
        ("Pewter", "MAP_PEWTER_CITY_GYM", (1,)),
        ("Cerulean", "MAP_CERULEAN_CITY_GYM", (3,)),
        ("Vermilion", "MAP_VERMILION_CITY_GYM", (1,)),
        ("Celadon", "MAP_CELADON_CITY_GYM", (7,)),
        ("Fuchsia", "MAP_FUCHSIA_CITY_GYM", (7,)),
        ("Saffron", "MAP_SAFFRON_CITY_GYM", (7,)),
        ("Cinnabar", "MAP_CINNABAR_ISLAND_GYM", (8,)),
        ("Viridian", "MAP_VIRIDIAN_CITY_GYM", (8,)),
    ],
}


def collect(run, cart, room, local_ids):
    terrain = cart.room(room)
    x, y = terrain[3][0][:2]
    entrance = (x, y - 1)
    group, number = room
    header = cart.ptr(cart.ptr(0x1516C90 + 4 * group) + 4 * number)
    events = cart.ptr(header + 4)
    actors = cart.ptr(events + 4)
    positions = {
        cart.data[actors + 24 * i]: struct.unpack_from(
            "<hh", cart.data, actors + 24 * i + 4
        )
        for i in range(cart.data[events])
    }
    x, y = positions[local_ids[0]]
    inside = next(
        p
        for p in [(x, y + 1), (x - 1, y), (x + 1, y), (x, y - 1)]
        if cart.walkable(terrain, *p) and p not in positions.values()
    )
    images = []
    observations = []
    for point in (entrance, inside):
        assert cart.walkable(terrain, *point)
        place_outside(run, room, *point)
        run.c.frames(60, 0)
        assert run.unlocked() and run.position() == point
        images.append(capture(run.c))
        live = {}
        for i in range(16):
            obj = 0x02001590 + 36 * i
            local = run.c.read8(obj + 8)
            if run.c.read8(obj) & 1 and local in local_ids:
                live[local] = (run.c.read16(obj + 16) - 7, run.c.read16(obj + 18) - 7)
        observations.append(
            {
                "position": point,
                "leaders_loaded": sorted(live),
                "leader_tiles": live,
            }
        )
    return images, observations


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("edition", choices=("Normal", "Hard"))
    for key in ("rom", "bridge", "out"):
        parser.add_argument(key, type=Path)
    a = parser.parse_args()
    data = a.rom.read_bytes()
    sha = hashlib.sha256(data).hexdigest()
    release = ROOT / "mods/hoenn/gen1-4-fiery-victory/validation.json"
    assert sha == json.loads(release.read_text())[a.edition]["rom_sha256"]
    cart = Cart(data)
    with (HERE.parent / "mapas/indices.tsv").open() as f:
        allocated = {
            row["map_id"]: (int(row["group"]), int(row["number"]))
            for row in csv.DictReader(f, delimiter="\t")
            if "_GYM" in row["map_id"]
        }
    assert set(allocated) == {
        name for entries in GYMS.values() for _, name, _ in entries
    }
    battery = (
        ROOT
        / "Aqui/provas-ia2-gen1-4/24-insignias"
        / (a.edition.lower() + "-24-insignias.sav")
    )
    c = ctypes.CDLL(str(a.bridge.resolve()))
    c.image.restype = ctypes.c_void_p
    a.out.mkdir(parents=True, exist_ok=True)
    font = ImageFont.truetype("DejaVuSans.ttf", 15)
    font_bold = ImageFont.truetype("DejaVuSans-Bold.ttf", 18)
    results = []
    for region, gyms in GYMS.items():
        sheet = Image.new("RGB", (1000, 846), "#faf9f5")
        draw = ImageDraw.Draw(sheet)
        draw.text((12, 9), f"{region} · {a.edition}", fill="#27333e", font=font_bold)
        draw.text(
            (12, 37),
            "Entrada e arena cadastrada no save de 24 insígnias.",
            fill="#36434c",
            font=font,
        )
        for i, (city, name, leaders) in enumerate(gyms):
            with tempfile.TemporaryDirectory() as tmp:
                run = Run(c, a.rom.resolve(), battery, Path(tmp), 0x081A7A31)
                try:
                    images, obs = collect(run, cart, allocated[name], leaders)
                finally:
                    c.stop()
            x = 12 + (i % 2) * 496
            y = 67 + (i // 2) * 195
            draw.text((x, y), city, fill="#27333e", font=font_bold)
            for j, picture in enumerate(images):
                sheet.paste(picture, (x + 242 * j, y + 26))
            comparison = {}
            if city == "Mauville":
                early = (
                    ROOT
                    / "Aqui/provas-ia2-gen1-4"
                    / ("Littleroot-" + a.edition + ".sav")
                )
                with tempfile.TemporaryDirectory() as temp:
                    run = Run(c, a.rom.resolve(), early, Path(temp), 0x081A7A31)
                    try:
                        _, before = collect(run, cart, allocated[name], leaders)
                        assert (
                            before[-1]["leaders_loaded"] == [1]
                            and not obs[-1]["leaders_loaded"]
                        )
                        comparison = {"save": early.name, "observations": before}
                    finally:
                        c.stop()
            results.append(
                dict(
                    city=city,
                    map_id=name,
                    room=allocated[name],
                    leaders=leaders,
                    observations=obs,
                    earlier_battery=comparison,
                )
            )
            print(a.edition, city, obs[-1]["leaders_loaded"], flush=True)
        sheet.save(a.out / (region + "-" + a.edition + ".png"))
    (a.out / ("originais-" + a.edition + ".json")).write_text(
        json.dumps(
            dict(
                edition=a.edition, rom_sha256=sha, battery=battery.name, results=results
            ),
            indent=2,
        )
        + "\n"
    )


if __name__ == "__main__":
    main()
