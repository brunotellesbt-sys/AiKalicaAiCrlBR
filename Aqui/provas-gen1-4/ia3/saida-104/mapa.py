"""Abrir o Atlas pelo menu em cada margem a partir dos SAVEs do percurso."""

from pathlib import Path
from runpy import run_path
import ctypes, json, sys
from PIL import Image

HERE = Path(__file__).resolve().parent
field = run_path(str(HERE / "campo.py"))
sys.path.insert(0, str(field["ROOT"] / "tools/hoenn"))
from validate_atlas_approved_routes import capture_atlas

# ABI da campanha Gen 1–4, como na prova de Petalburg do #296.
SYM = dict(
    gMain=0x030067D4,
    sNumStartMenuActions=0x0203AEAE,
    sCurrentStartMenuActions=0x0203AEA0,
    sStartMenuItems=0x09091950,
    StartMenuWorldMapCallback=0x0821E0E8,
    sStartMenuCursorPos=0x0203AE9C,
    CB2_JourneyWorldMap=0x0817AAC4,
    sJourneyWorldMap=0x02009A78,
)
digest = field["digest"]


def run(lib, roms, folder, ed):
    c = ctypes.CDLL(str(lib.resolve()))
    c.image.restype = ctypes.c_void_p
    c.read32.restype = ctypes.c_uint32
    cart = roms / f"Pokemon-Journey-Gen1-4-{ed}.gba"
    folder = folder / ed
    report = json.loads((folder / "campo.json").read_bytes())
    assert digest(cart) == report["rom"]
    rows = {}
    for slot in ("rota104", "petalburg"):
        seed = folder / (slot + ".sav")
        place, sha = report["saves"][slot]
        assert digest(seed) == sha
        g = field["api"]["SeaRun"](
            c,
            cart.resolve(),
            seed.resolve(),
            folder.resolve(),
            field["api"]["field"]["FIELD"],
        )
        row = rows[slot] = dict(inputs=[], frames={})
        g.output, g.inputs, g.steps, g.meta = folder, row["inputs"], [], {}

        def check():
            assert (
                [*g.location(), *g.position()] == place and g.surfing() and g.unlocked()
            )

        def photo(label):
            ptr = c.read32(SYM["sJourneyWorldMap"])
            values = [c.read16(ptr + i) & 65535 for i in range(2052, 2064, 2)]
            path = folder / f"{slot}-{label}.png"
            Image.frombytes(
                "RGBA", (240, 160), ctypes.string_at(c.image(), 240 * 160 * 4)
            ).convert("RGB").save(path)
            row["frames"][label] = [values, digest(path)]
            print(ed, slot, label, values, flush=True)

        try:
            c.frames(100, 0)
            check()
            capture_atlas(
                dict(
                    lib=c,
                    s=SYM,
                    press=lambda k: g.press(k, 2, 40),
                    step=lambda n: c.frames(n, 0),
                    picture=photo,
                )
            )
            g.press(2, 2, 200)
            g.press(2, 2, 90)
            check()
        finally:
            c.stop()
    (folder / "atlas.json").write_text(
        json.dumps(dict(rom=report["rom"], positions=rows), separators=(",", ":"))
        + "\n"
    )


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:4]), sys.argv[4])
