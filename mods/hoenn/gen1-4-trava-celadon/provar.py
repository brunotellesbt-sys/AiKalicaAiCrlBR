"""Reproduzir a quinta travessia e a chegada ao porto no mGBA."""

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

    def step(direction, expected):
        origin = state()
        for _ in range(2):
            g.press(field["DIR"][direction][0], 7, 44)
            if not g.unlocked():
                g.resume_walk()
            if state() != origin:
                break
        assert state() == expected and g.unlocked(), (
            origin,
            direction,
            state(),
            expected,
        )
        return state()

    def buffers():
        return c.read16(0x02035B3C)

    canal, city = (96, 9, 14, 0), (37, 6, 46, 39)
    oldsave = folder / "celadon-antigo.sav"
    g = boot(old, seed)
    g.warp(canal[:2], *canal[2:])
    c.frames(85, 0)
    photo("celadon-antes")
    result["celadon-antigo"] = g.save_continue(oldsave)
    c.frames(80, 0)
    counts = []
    for direction in "UDUDU":
        origin = state()
        for _ in range(2):
            g.press(field["DIR"][direction][0], 7, 44)
            if state() != origin or buffers() == 5:
                break
        counts.append(buffers())
    assert counts == [1, 2, 3, 4, 5] and (state() != city or not g.unlocked()), (
        counts,
        state(),
    )
    result["falha"] = {
        "copias": counts,
        "destino_lido": state(),
        "controle": g.unlocked(),
    }
    print(ed, "antes", result["falha"], flush=True)
    c.stop()
    g = boot(new, oldsave)
    c.frames(80, 0)
    assert state() == canal
    trip = []
    for direction in "UD" * 6:
        dest = step(direction, city if direction == "U" else canal)
        assert buffers() == 0
        trip.append([*dest, buffers()])
    result["travessias"] = trip
    step("U", city)
    step("U", (37, 6, 46, 38))
    photo("celadon-depois")
    step("D", city)
    step("D", canal)
    result["celadon-novo"] = g.save_continue(folder / "celadon-novo.sav")
    assert state() == canal
    print(ed, "Celadon OK", flush=True)
    c.stop()

    dock = (37, 5, 23, 34)
    ship = (35, 4, 32, 5)
    portsave = folder / "vermilion-antigo.sav"
    layer = run_path(str(HERE / "montar.py"))

    def verify():
        assert state() == dock and g.unlocked()
        ptr, stride = c.read32(0x3002618), c.read32(0x3002610)
        for x, y, _, value in layer["ROWS"]:
            cell = c.read16(ptr + 2 * ((y + 7) * stride + x + 7)) & 65535
            assert cell == value, (x, y, hex(cell), hex(value))

    for label, path in (("antes", old), ("depois", new)):
        g = boot(path, seed)
        g.warp((35, 4), 32, 6)
        c.frames(80, 0)
        step("U", ship)
        step("U", dock)
        photo("vermilion-" + label)
        if label == "antes":
            result["vermilion-antigo"] = g.save_continue(portsave)
        else:
            verify()
        result[label + "-retorno"] = step("D", ship)
        step("D", (35, 4, 32, 6))
        c.stop()
    g = boot(new, portsave)
    verify()
    result["vermilion-novo"] = g.save_continue(folder / "vermilion-novo.sav")
    verify()
    step("D", ship)
    step("U", dock)
    verify()
    c.stop()
    print(ed, "Vermilion OK", flush=True)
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
