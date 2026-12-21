"""Percursos de Surf, balcão, bateria e Continue em Ever Grande no mGBA."""

import ctypes, sys, json
from pathlib import Path
from runpy import run_path
from hashlib import sha256
from zipfile import ZipFile, ZIP_DEFLATED
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE.parent / "gen1-4-fire-emerald"))
field = run_path(str(ROOT / "Aqui/ia6-kanto/margens/campo.py"))
title = run_path(str(HERE.parent / "gen1-4-fire-emerald/provar.py"))


sys.path.insert(0, str(ROOT / "tools/hoenn"))
SYM = {
    "gMain": 0x030067D4,
    "sNumStartMenuActions": 0x0203AEAE,
    "sCurrentStartMenuActions": 0x0203AEA0,
    "sStartMenuItems": 0x09091950,
    "StartMenuWorldMapCallback": 0x0821E0E8,
    "sStartMenuCursorPos": 0x0203AE9C,
    "CB2_JourneyWorldMap": 0x0817AAC4,
    "sJourneyWorldMap": 0x02009A78,
}


class SeaRun(field["Regional"]):
    boot = title["FireRun"].boot


def run(lib, base, updated, out, ed):
    c = ctypes.CDLL(str(lib.resolve()))
    c.image.restype = ctypes.c_void_p
    c.read32.restype = ctypes.c_uint32
    folder = out / ed
    folder.mkdir(exist_ok=True, parents=True)
    seed = folder / "inicio.sav"
    with ZipFile(
        ROOT / f"Aqui/provas-ia2-gen1-4/crise-sootopolis/ilhas-228/balcao/{ed}.zip"
    ) as z:
        seed.write_bytes(z.read("A/lilycove.sav"))

    def photo(name):
        Image.frombytes(
            "RGBA", (240, 160), ctypes.string_at(c.image(), 240 * 160 * 4)
        ).convert("RGB").save(folder / (name + ".png"))

    def boot(rom, battery):
        g = SeaRun(c, rom, battery, folder, field["FIELD"])
        g.output, g.inputs, g.steps, g.meta = folder, [], [], {}
        g.fast_text()
        return g

    def state():
        return (*g.location(), *g.position())

    name = f"Pokemon-Journey-Gen1-4-{ed}.gba"
    old, new = base / name, updated / name
    result = {
        key: sha256(path.read_bytes()).hexdigest()
        for key, path in (("antes", old), ("depois", new))
    }

    sys.path.insert(0, str(HERE.parent / "gen1-4-dewford-ivs"))
    from test_services import Services, MART

    def walk(path):
        for letter in path:
            key, dx, dy = field["DIR"][letter]
            start = state()
            for _ in range(2):
                g.press(key, 7, 44)
                if not g.unlocked():
                    c.frames(100, 0)
                    if not g.unlocked():
                        photo("ligacao")
                        g.resume_walk()
                if state() != start:
                    break
            assert (
                state() == (*start[:2], start[2] + dx, start[3] + dy) and g.unlocked()
            ), (start, letter, state())

    def door(key, expected):
        for _ in range(2):
            g.press(key, 7, 225)
            if state() == expected:
                break
        assert state() == expected and g.unlocked(), state()

    def place(group, number, x, y):
        g.warp((group, number), x, y)
        c.frames(180, 0)
        assert state() == (group, number, x, y) and g.unlocked(), state()
        c.write16(c.read32(0x030052CC) + 0x2198 + 2 * 0x21, 500)

    def wall(k):
        pos = state()
        g.press(k, 20, 40)
        assert state() == pos and g.unlocked(), (pos, k, state())

    def shop():
        door(64, (96, 95, 3, 7))
        photo("interior")
        walk("UUUU")
        g.press(32, 2, 18)
        photo("balcao")
        s = Services(g)
        s.until(0x08213D29)
        c.frames(100, 0)
        photo("estoque")
        data = c.read32(MART + 8)
        stock = [c.read16(data + 2 * i) for i in range(c.read16(MART + 12))]
        result["itens"] = stock
        print("estoque", stock, s.balance(), flush=True)
        item, price = 30, 1500  # Hyper Potion
        result["compra"] = s.buy_cap(stock, item, price)
        photo("compra")
        s.close()
        result["loja"] = g.save_continue(folder / "mart.sav")
        assert state() == (96, 95, 3, 3)
        photo("continue")
        assert [s.balance(), s.quantity(item)] == [
            result["compra"]["saldo"][1],
            result["compra"]["quantidade"][1],
        ]
        walk("DDDD")
        for x in (3, 4):
            if x == 4:
                door(64, (96, 95, 3, 7))
                walk("R")
            door(128, (0, 8, 21, 49))
            photo(f"saida-{x}")
        result["retorno"] = state()

    def gift(item, flag, tag):
        s = Services(g)
        before = s.quantity(item)
        assert not g.flag(flag)
        for i in range(2):
            g.press(128, 2, 20)
            g.press(1, 2, 50)
            assert not g.unlocked()
            for _ in range(35):
                g.press(1, 2, 50)
                if g.unlocked():
                    break
            assert g.unlocked() and g.flag(flag) and s.quantity(item) == before + 1, (
                tag,
                i,
                before,
                s.quantity(item),
                state(),
            )
        result[tag] = [before, s.quantity(item)]

    def families():
        place(0, 8, 14, 49)
        door(64, (86, 0, 3, 8))
        walk("UURRRURUUUL")
        photo("terreo-depois")
        walk("D")
        gift(32, 0x1B3E, "full-restore")
        walk("U")
        door(64, (86, 1, 4, 2))
        photo("andar-depois")
        walk("DRRR")
        gift(34, 0x1B3F, "max-revive")
        walk("LLLU")
        result["familia"] = g.save_continue(folder / "familia.sav")
        assert state() == (86, 1, 4, 2) and g.flag(0x1B3F) and g.flag(0x1B3E)
        door(64, (86, 0, 6, 2))
        walk("RDDDLDLLLDD")
        door(128, (0, 8, 14, 49))
        photo("volta-familia")
        print("Famílias", result["full-restore"], result["max-revive"], flush=True)

    def atlas(phase):
        from validate_atlas_approved_routes import capture_atlas

        place(0, 43, 110, 27)
        capture_atlas(
            dict(
                lib=c,
                s=SYM,
                press=lambda k: g.press(k, 2, 40),
                step=lambda n: c.frames(n, 0),
                picture=lambda name: photo(name + "-" + phase),
            )
        )
        p = c.read32(SYM["sJourneyWorldMap"])
        pos = [c.read8(p + i) for i in (2060, 2061)]
        result["gps-" + phase] = pos
        if phase == "depois":
            assert pos == [131, 96], pos
        g.press(2, 2, 200)
        g.press(2, 2, 90)
        assert not c.read32(SYM["sJourneyWorldMap"])

    def scenes(phase):
        points = {
            "alto": (0, 8, 7, 49),
            "baixo": (0, 8, 12, 56),
            "banca": (0, 8, 27, 53),
            "costa": (0, 8, 12, 79),
            "canal": (94, 54, 1, 0),
            "montanha": (0, 42, 79, 31),
            "margem": (0, 42, 79, 53),
            "praia": (0, 43, 75, 26),
            "praca": (0, 8, 21, 49),
        }
        for title, pt in points.items():
            place(*pt)
            photo(title + "-" + phase)
            if phase == "antes":
                continue
            if title == "alto":
                wall(64)
                walk("RRLL")
            elif title == "baixo":
                walk("D")
                wall(128)
                walk("ULLRR")
            elif title == "banca":
                walk("U")
                wall(16)
                walk("DLL")
                wall(64)
                walk("RR")
            elif title == "costa":
                wall(128)
                walk("RRRRR")
                door(128, (94, 54, 1, 0))
                photo("entrada")
                door(64, (0, 8, 17, 79))
                photo("retorno")
                walk("LLLLL")
                assert g.surfing()
            elif title == "montanha":
                wall(16)
                walk("U")
                wall(64)
                walk("D")
            elif title == "margem":
                wall(128)
                wall(16)
                walk("LDDDD")
                wall(128)
                walk("UUUUR")
            elif title == "praia":
                walk("RRRDDL" + "RUULLL")
                assert g.surfing()
            elif title == "praca":
                walk("LLUUUURRRR")
                photo("beiral")
                wall(128)
                walk("LLLLDDDDRR")
            assert state() == pt, (title, state())
        atlas(phase)
        print("Percurso", phase, result["gps-" + phase], flush=True)

    g = boot(old, seed)
    place(86, 0, 6, 2)
    photo("terreo-antes")
    place(86, 1, 4, 2)
    photo("andar-antes")
    resident = folder / "moradia-antiga.sav"
    result["segundo-antes"] = g.save_continue(resident)
    c.stop()
    g = boot(new, resident)
    assert state() == (86, 1, 4, 2)
    door(64, (86, 0, 6, 2))
    photo("segundo-continue")
    door(64, (86, 1, 4, 2))
    c.stop()
    g = boot(old, seed)
    scenes("antes")
    place(0, 8, 21, 49)
    photo("casa-antes")
    battery = folder / "praca.sav"
    result["antigo"] = g.save_continue(battery)
    c.stop()
    g = boot(new, battery)
    c.frames(80, 0)
    assert state() == (0, 8, 21, 49)
    photo("fachada")
    shop()
    families()
    scenes("depois")
    place(0, 8, 17, 79)
    result["canal"] = g.save_continue(folder / "canal.sav")
    assert state() == (0, 8, 17, 79) and g.surfing() and g.unlocked()
    door(128, (94, 54, 1, 0))
    door(64, (0, 8, 17, 79))
    photo("canal-continue")
    c.stop()
    print(ed, "Ever Grande OK", flush=True)
    (folder / "campo.json").write_text(json.dumps(result, indent=2) + "\n")
    with ZipFile(out / (ed + ".zip"), "w", ZIP_DEFLATED) as z:
        for f in sorted(folder.iterdir()):
            if (
                f.suffix in (".png", ".json", ".sav")
                and f != seed
                and f.name != "loaded.sav"
            ):
                z.write(f, f.name)


if __name__ == "__main__":
    run(*(Path(a).resolve() for a in sys.argv[1:5]), sys.argv[5])
