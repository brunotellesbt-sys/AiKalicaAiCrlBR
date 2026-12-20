"""Verificar a retomada na ilhota de Natu com o mGBA."""
from pathlib import Path
from runpy import run_path
from hashlib import sha256
from zipfile import ZipFile
import ctypes, json, sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sea = run_path(str(HERE.parent / "gen1-4-sea31/provar.py"))
sys.path.insert(0, str(HERE.parent / "gen1-4-dewford-ivs"))
from test_services import Services


def check(lib, base, current, folder, ed):
    folder.mkdir(exist_ok=True, parents=True)
    c = ctypes.CDLL(str(lib))
    c.image.restype = ctypes.c_void_p
    c.read32.restype = ctypes.c_uint32
    name = f"Pokemon-Journey-Gen1-4-{ed}.gba"
    save = folder / "entrada.sav"
    with ZipFile(ROOT / f"Aqui/provas-ia2-gen1-4/crise-sootopolis/ilhas-228/balcao/{ed}.zip") as z:
        save.write_bytes(z.read("A/lilycove.sav"))
    result = {}
    for label, path in (("antes", base), ("depois", current)):
        rom = path / name
        g = sea["SeaRun"](c, rom, save, folder, sea["field"]["FIELD"])
        g.output, g.inputs, g.steps, g.meta = folder, [], [], {}
        g.fast_text()
        if label == "antes":
            g.warp((90,66),16,13)
            save = folder / "antigo.sav"
            g.save_continue(save)
        assert g.location() == (90,66) and g.position() == (16,13) and g.unlocked()
        native = Services(g).native
        value = native(0x08152138,23,20)
        sand = native(0x081710B0,0x5A42,33,3)
        grass = native(0x0819810C,value)
        assert (value,sand,grass) == ((33,1,0) if label=="antes" else (2,0,1))
        result[label] = dict(rom=sha256(rom.read_bytes()).hexdigest(),terreno=value,areia=sand,grama=grass)
        c.stop()
    (folder / f"{ed}.json").write_text(json.dumps(result,indent=2)+"\n")


if __name__=="__main__":
    check(*(Path(s).resolve() for s in sys.argv[1:5]),sys.argv[5])
