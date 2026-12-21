"""Pontos preparados no mGBA com a mesma bateria e a mesma câmera."""
import csv
import ctypes
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
import sys
from zipfile import ZipFile, ZIP_DEFLATED
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
MOD = ROOT / "mods/hoenn"
LAYER = MOD / "gen1-4-ilhotas-surf"
sea = run_path(str(MOD / "gen1-4-sea31/provar.py"))
field = sea["field"]
sys.path.insert(0, str(MOD / "gen1-4-dewford-ivs"))
from test_services import Services

VIEWS = [
    ("canal26", (96, 9), 33, 62),
    ("arvore26", (96, 9), 13, 46),
    ("canal97", (96, 12), 48, 36),
    ("hoenn", (93, 9), 13, 28),
    ("nadador26", (96, 9), 21, 44),
    ("nadadora97", (96, 12), 50, 20),
]


def run(lib, base, updated, out, ed):
    c = ctypes.CDLL(str(lib.resolve()))
    c.image.restype = ctypes.c_void_p
    c.read32.restype = ctypes.c_uint32
    folder = out / ed
    folder.mkdir(exist_ok=True, parents=True)
    seed = folder / "inicio.sav"
    with ZipFile(ROOT / f"Aqui/provas-ia2-gen1-4/crise-sootopolis/ilhas-228/balcao/{ed}.zip") as z:
        seed.write_bytes(z.read("A/lilycove.sav"))
    name = f"Pokemon-Journey-Gen1-4-{ed}.gba"
    log = {"roms": [sha256((d / name).read_bytes()).hexdigest() for d in (base, updated)]}

    def boot(path, battery):
        g = sea["SeaRun"](c, (path / name).resolve(), battery.resolve(), folder, field["FIELD"])
        g.output, g.inputs, g.steps, g.meta = folder, [], [], {}
        g.fast_text()
        c.frames(70, 0)
        return g

    def warp(key, x, y):
        g.warp(key, x, y)
        c.frames(70, 0)
        c.write16(c.read32(0x030052CC) + 0x2198 + 2 * 0x21, 500)
        assert g.unlocked() and g.location() == key and g.position() == (x, y), (key, g.position())

    def photo(label):
        Image.frombytes("RGBA", (240, 160), ctypes.string_at(c.image(), 240 * 160 * 4)).convert(
            "RGB"
        ).save(folder / (label + ".png"))
        log[label] = [g.location(), g.position(), g.surfing()]

    for label, path in (("antes", base), ("depois", updated)):
        g = boot(path, seed)
        for tag, k, x, y in VIEWS:
            print(label, tag, flush=True)
            warp(k, x, y)
            photo(label + "-" + tag)
        c.stop()

    # A bateria salva antes do PR deve reabrir na posição original,
    # preenchendo a vista antiga com a grama nova.
    g = boot(base, seed)
    warp((96, 9), 33, 60)
    old = folder / "antigo.sav"
    g.save_continue(old)
    c.stop()
    g = boot(updated, old)
    native = Services(g).native
    assert g.location() == (96, 9) and g.position() == (33, 60)
    assert native(0x08152138, 40, 67) == 2
    photo("continue")
    c.stop()

    # Combate por interação. A bateria de teste tem Surf no terceiro
    # espaço do primeiro integrante. Usar o menu normal de golpes.
    g = boot(updated, seed)
    warp((96, 9), 21, 44)
    native = Services(g).native
    assert not native(0x080B77E0, 1905)
    g.press(16, 8, 25)
    g.press(16, 12, 25)
    g.press(1, 6, 35)
    for i in range(125):
        c.frames(42, 0)
        if i == 1:
            photo("dialogo")
        if i == 8:
            assert c.read16(0x0200081A) == 1905 and c.read32(0x020000C8) & 8
            photo("duelo")
        if i == 16:
            c.frames(3, 128)
            c.frames(4, 0)
        c.frames(6, 1)
        if i > 20 and g.unlocked():
            break
    c.frames(40, 0)
    photo("retorno")
    print("Retorno", i, g.position(), g.unlocked(), flush=True)
    assert g.unlocked() and g.surfing() and g.position() == (22, 44)
    assert native(0x080B77E0, 1905)
    assert not native(0x080B77E0, 1904) and not native(0x080B77E0, 1906)
    post = folder / "vitoria.sav"
    g.save_continue(post)
    c.stop()
    g = boot(updated, post)
    native = Services(g).native
    assert native(0x080B77E0, 1905) and not native(0x080B77E0, 1906)
    log["vitoria"] = 1905
    c.stop()

    # Sorteio nativo por mapa, com insígnias preparadas em memória.
    rules = run_path(str(MOD / "gen1-4-encontros/montar.py"))
    raw = (updated / name).read_bytes()
    g = boot(updated, seed)
    native = Services(g).native
    addr = c.read32(0x030052CC)
    log["nadadores"] = {}
    with (LAYER / "nadadores.tsv").open() as f:
        for row in csv.DictReader(f, delimiter="\t"):
            tid = int(row["id"])
            p = native(0x0816FFB0, tid)
            assert p == 0x0922A394 + 52 * (tid-1903)
            k = tuple(map(int, row["mapa"].split(".")))
            assert not native(0x081A471C, k[0]*256+k[1], int(row["x"]), int(row["y"]))
            assert not native(0x080B77E0, tid)
            native(0x080B7850, tid)
            assert native(0x080B77E0, tid)
            flag = int(row["flag"], 16)
            assert c.read8(addr+0x1E30+flag//8) & (1 << (flag%8))
            native(0x080B78C0, tid)
            assert not native(0x080B77E0, tid)
            log["nadadores"][tid] = [hex(p), hex(c.read32(p+8)), hex(flag)]
    with (LAYER / "ilhas.tsv").open() as f:
        islands = list(csv.DictReader(f, delimiter="\t"))
    log["blocos"] = []
    # Não iniciar o ensaio de terreno na linha de visão de um treinador.
    sys.path.insert(0, str(ROOT / "tools/porymap"))
    from campanha import Campaign
    campaign = Campaign(raw)
    for row in islands:
        k = tuple(map(int, row["mapa"].split(".")))
        points = [tuple(map(int, item.split(","))) for item in row["coordenadas"].split()]
        trainers = campaign.map(k)["object_events"]
        x, y = max(points, key=lambda p: min(
            (abs(p[0]-e["x"])+abs(p[1]-e["y"]) + 5*int(p[0]!=e["x"] and p[1]!=e["y"])
             for e in trainers), default=0))
        print("Ilhota", k, x, y, flush=True)
        warp(k, x, y)
        for u, v in points:
            behavior = native(0x08152138, u+7, v+7)
            assert behavior == 2, (k, u, v, behavior)
        assert native(0x0819810C, 2)
        log["blocos"].append([k, x, y, len(points)])
    print("Ilhas", len(islands), flush=True)
    log["sorteios"] = []
    for badges in (0, 6, 12):
        for bank in (0xB5D, 0x1AB0):
            for i in range(8):
                flag = bank + i
                at = addr + 0x1E30 + flag // 8
                bit = 1 << (flag % 8)
                c.write8(at, (c.read8(at) & ~bit) | (bit if i < badges // 2 else 0))
        phase = native(0x081799CC)
        assert phase == badges // 6
        sample = {}
        for row in islands:
            if row["mapa"] in sample:
                continue
            group, num = map(int, row["mapa"].split("."))
            c.write8(addr+4, group)
            c.write8(addr+5, num)
            roots = [int(s.split(":")[0]) for s in row["familia:porcentagem"].split()]
            expected = set.union(*(set.union(*rules["stages"](raw, n)) for n in roots))
            index = native(0x0824BE54)
            assert index < 655 and raw[0x1281100+84*index:0x1281102+84*index] == bytes(
                map(int, row["origem"].split(".")))
            assert native(0x08179D3C, 0)
            rolls = [native(0x08179A78, 1, 0) for i in range(6)]
            assert set(rolls) <= expected, (row, rolls)
            sample[row["mapa"]] = [index, rolls]
        log["sorteios"].append(sample)
        print("Fase", phase, len(sample), flush=True)
    c.stop()

    # Caminhar pelos blocos e deixar o motor iniciar encontros sem sorteio
    # forçado. Fechar avisos do comunicador quando interromperem o percurso.
    for tag, k, x, y in [("rota26", (96, 9), 33, 60), ("rota97", (96, 12), 48, 34),
                         ("hoenn", (93, 9), 14, 26)]:
        g = boot(updated, seed)
        warp(k, x, y)
        c.write16(c.read32(0x030052CC) + 0x2198 + 2 * 0x21, 0)
        for i in range(150):
            g.press(32 if g.position()[0] >= x else 16, 8, 30)
            if not g.unlocked():
                c.frames(140, 0)
                if c.read32(0x030067D8) == 0x080853FD:
                    break
                for _ in range(8):
                    if g.unlocked():
                        break
                    g.press(1)
        assert c.read32(0x030067D8) == 0x080853FD and not c.read32(0x020000C8) & 8, tag
        c.frames(350, 0)
        photo("selvagem-" + tag)
        print("Encontro", tag, i, flush=True)
        c.stop()

    with ZipFile(HERE / f"{ed}.zip", "w", ZIP_DEFLATED) as archive:
        for tag in sorted(k for k in log if (folder / (k + ".png")).exists()):
            archive.write(folder / (tag + ".png"), tag + ".png")
        archive.writestr("resultado.json", json.dumps(log, indent=2) + "\n")


if __name__ == "__main__":
    run(*[Path(s).resolve() for s in sys.argv[1:5]], sys.argv[5])
