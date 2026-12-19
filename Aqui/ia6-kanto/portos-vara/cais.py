"""Preparação por warp e interações pelo controle no mGBA."""
import ctypes
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
import sys
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
engine = run_path(str(HERE.parent / "margens/campo.py"))
Regional, FIELD, step = (engine[k] for k in ("Regional","FIELD","step"))
sys.path.insert(0, str(ROOT / "mods/hoenn/gen1-4-dewford-ivs"))
from test_services import Services


def check_corner(path):
    """A área descoberta da quina reproduz a mesma encosta e água a oeste."""
    from PIL import Image
    with Image.open(path) as frame:
        for y, width in enumerate((16, 16, 6, 5, 4, 3, 2, 1), 72):
            for dx in range(width):
                assert frame.getpixel((128+dx, y)) == frame.getpixel((48+dx, y)), (dx, y)
        red, green, blue = frame.getpixel((128, 76))[:3]
        assert blue > green > red


def run(lib, folder, edition):
    folder.mkdir(exist_ok=True, parents=True)
    c = ctypes.CDLL(str(lib))
    c.image.restype = ctypes.c_void_p
    c.read32.restype = ctypes.c_uint32
    seed = folder/"inicio.sav"
    with ZipFile(ROOT / f"Aqui/provas-ia2-gen1-4/crise-sootopolis/ilhas-228/balcao/{edition}.zip") as z:
        seed.write_bytes(z.read("A/lilycove.sav"))
    rom = ROOT / "roms" / f"Pokemon-Journey-Gen1-4-{edition}.gba"
    g = Regional(c, rom, seed, folder, FIELD)
    g.output, g.inputs, g.steps, g.meta = folder, [], [], {}
    g.fast_text()
    result = {"rom":sha256(rom.read_bytes()).hexdigest(), "quadros":[]}

    def snap(name):
        shot = g.photo(name)
        shot["surf"] = bool(g.surfing())
        result["quadros"].append(shot)
        print(name, g.position(), shot["surf"],flush=True)

    def start(b, x, y):
        g.warp((37,b),x,y)
        c.frames(70,0)

    try:
        start(0,17,25)
        s = Services(g)
        result["repel"] = []
        for steps in (0, 1, 100, 200, 250, 0x8001, 0):
            s.native(0x0811e534, 0x4021, steps)
            assert g.var(0x4021) == steps
            allow = [s.native(0x0824bbf0, level) for level in (1, 50, 100)]
            assert allow == [int(steps in (0,0x8001))]*3, allow
            result["repel"].append(dict(contador=steps, permitidos=allow))
        assert g.surfing()
        snap('oeste')
        step(g,"R")
        assert not g.surfing() and g.position() == (18,25)
        snap('passarela')
        step(g,'U')
        g.press(64,12,285)
        assert g.location() == (76,41)
        g.press(128,12,285)
        assert g.location() == (37,0)
        snap('porta')
        start(0,19,25)
        assert g.surfing()
        step(g,"L")
        assert not g.surfing() and g.position() == (18,25)
        step(g,"D")
        assert not g.surfing()
        snap('grama')
        result["continue"] = g.save_continue(folder/"teste.sav")
        assert g.position() == (18,26) and not g.surfing()
        for b,x,y,name in [(0,22,27,'arvores'),(0,13,17,'norte'),(0,13,26,'margem'),
                            (8,9,10,'cinnabar'),(8,7,15,'cais'),(8,3,14,'quina'),
                            (44,60,7,'rota25'),(12,19,12,'escada'),(13,15,13,'parede'),
                            (13,9,7,'enseada'),(17,16,13,'seven'),(17,24,13,'seven-mar'),(18,10,22,'six'),
                            (59,9,6,'sevault')]:
            start(b,x,y)
            snap(name)
            if name == "seven":
                check_corner(folder / "seven.png")
        for b,x,y,key in [(12,10,17,'R'),(13,12,11,'L'),(16,10,16,'R'),
                          (17,13,17,'R'),(18,13,26,'L'),(46,18,3,'R'),
                          (49,14,17,'L'),(59,13,1,'R'),(15,12,31,'L')]:
            if b == 15:
                g.warp((76,53),11,13)
                for _ in range(2):
                    g.press(128,12,265)
                    if g.location() == (37,15):
                        break
                g.press(1,2,145)
                g.chat()
                c.frames(90,0)
            start(b,x,y)
            assert g.surfing(), (b,x,y)
            step(g,key)
            assert not g.surfing()
            snap(f'ilha-{b}')
        (folder / "resultado.json").write_text(json.dumps(result,indent=2)+"\n")
    finally:
        c.stop()


if __name__ == '__main__':
    run(Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), sys.argv[3])
