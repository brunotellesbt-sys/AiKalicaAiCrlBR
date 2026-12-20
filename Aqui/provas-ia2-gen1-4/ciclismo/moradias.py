"""Verificar os eventos dos 31 interiores com baterias de teste no mGBA."""

from pathlib import Path
import ctypes, sys, json, struct, os
from zipfile import ZipFile
from PIL import Image

sys.path.insert(
    0, str(Path(__file__).resolve().parents[3] / "mods/hoenn/gen1-4-fire-emerald")
)
from montar import ROOT
from build_gen1_4_good_rod import FAMILY_HOMES, map_header, pointer, sha

sys.path.insert(0, str(ROOT / "mods/hoenn/porygon-prayer"))
from test_native import Run, SAVE1


class FireRun(Run):
    def boot(self, save):
        # O novo título já aceita START. Evitar o A adicional da animação
        # anterior, pois ele abriria uma conversa ao voltar ao campo.
        copy = self.folder / "loaded.sav"
        copy.write_bytes(save.read_bytes())
        c = self.c
        assert c.start(os.fsencode(self.rom)) and c.load_save(os.fsencode(copy))
        for frames, key in [
            (480, 0),
            (1, 8),
            (40, 0),
            (1, 8),
            (200, 0),
            (1, 8),
            (140, 0),
            (1, 1),
            (440, 0),
        ]:
            c.frames(frames, key)
        assert self.unlocked()


def check(lib, roms, out, ed):
    core = ctypes.CDLL(str(lib.resolve()))
    core.image.restype = ctypes.c_void_p
    core.read32.restype = ctypes.c_uint32
    folder = out / ed
    folder.mkdir(exist_ok=True, parents=True)
    rom = roms / f"Pokemon-Journey-Gen1-4-{ed}.gba"
    data = rom.read_bytes()
    save = folder / "inicial.sav"
    with ZipFile(ROOT / "Aqui/alerta-visual-234/ia1/abertura/aberturas.zip") as z:
        save.write_bytes(z.read(ed + "/2/RED/jogo.sav"))
    g = FireRun(core, rom.resolve(), save, folder, 0x081A7A31)
    cases = []

    def photo(tag):
        Image.frombytes(
            "RGBA", (240, 160), ctypes.string_at(core.image(), 240 * 160 * 4)
        ).convert("RGB").save(folder / (tag + ".png"))

    def pocket():
        base = core.read32(SAVE1)
        return range(base + 0xF10, base + 0x1090, 4)

    def count(id=710):
        mask = core.read16(core.read32(0x030052D0) + 0xB4)
        return [core.read16(p + 2) ^ mask for p in pocket() if core.read16(p) == id]

    def varset(v, value):
        core.write16(core.read32(SAVE1) + 0x2198 + 2 * (v - 0x4000), value)

    def setflag(n, on):
        at = core.read32(SAVE1) + 0x1E30 + n // 8
        m = 1 << (n % 8)
        core.write8(at, (core.read8(at) & ~m) | (m if on else 0))

    def talk(who, tag, expected):
        x, y = struct.unpack_from("<hh", data, objects + 24 * (who - 1) + 4)
        g.warp((room >> 8, room & 255), x, y + 1)
        assert who in g.visible(), (home, who, g.visible())
        g.press(64, 2, 16)
        g.press(1, 2, 70)
        assert not g.unlocked(), (home, who, g.position())
        if home in (1, 2, 3, 17, 18, 19) and tag == "entrega":
            photo(str(home) + "-fala")
        if home in (1, 2, 17, 18) and tag in ("repetir", "legado"):
            photo(str(home) + "-" + tag)
        for i in range(40):
            if g.unlocked():
                break
            g.press(1, 2, 65)
            if home in (1, 2, 3, 17, 18, 19) and tag == "entrega" and i == 3:
                photo(str(home) + "-item")
        flags = [g.flag(n) for n in (0xE3, 0x1173)]
        cases.append([home, tag, who, x, y, count(), count(707), flags])
        assert (
            g.unlocked()
            and count(707) == expected
            and count() == expected
            and flags == [bool(expected)] * 2
        ), cases[-1]

    try:
        assert count() == [1]
        for home in range(1, 32):
            _, room, _, _, people, second, third = struct.unpack_from(
                "<4H3Bx", data, FAMILY_HOMES + 12 * (home - 1)
            )
            events = pointer(data, map_header(data, room) + 4)
            objects = pointer(data, events + 4)
            dad = 2 if second == 2 else 3 if third == 2 else data[events]
            owner = 1 if home == 17 else dad
            for p in pocket():
                if core.read16(p) in (707, 710):
                    core.write16(p, 0)
                    core.write16(p + 2, core.read16(core.read32(0x030052D0) + 0xB4))
            for flag in (0xE3, 0x1173):
                setflag(flag, False)
            varset(0x40FB, 0)
            varset(0x40F7, home)
            varset(0x40FD, int(home < 17))
            setflag(0xB56, False)
            talk(owner, "antes", [])
            setflag(0xB56, True)
            if owner != 1:
                talk(1, "mae", [])
            for sibling in range(2, people + 1):
                if sibling != owner:
                    talk(sibling, "irmaos", [])
            talk(owner, "entrega", [1])
            talk(owner, "repetir", [1])
            if home in (1, 2, 17, 18):
                for slot in pocket():
                    if core.read16(slot) == 707:
                        core.write16(slot, 0)
                        core.write16(
                            slot + 2, core.read16(core.read32(0x030052D0) + 0xB4)
                        )
                varset(0x40FB, 0)
                assert not count(707) and count() == [1]
                talk(owner, "legado", [1])
            print(ed, home, owner, len(cases), flush=True)
        (folder / "casas.json").write_text(
            json.dumps(dict(sha256=sha(data), cases=cases), ensure_ascii=False) + "\n"
        )
    except:
        photo("erro")
        raise
    finally:
        core.stop()


if __name__ == "__main__":
    check(*map(Path, sys.argv[1:4]), sys.argv[4])
