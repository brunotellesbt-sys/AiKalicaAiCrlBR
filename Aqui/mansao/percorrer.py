"""Percurso mGBA nas duas edições. Usar a biblioteca de rodada-144/bridge_campo.c."""
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZIP_DEFLATED

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
P = run_path(str(ROOT / "mods/hoenn/gen1-4-pesca/provar.py"))
TOWN = (37, 8)
MART = (46, 7)


def run(lib, old, new, ed, out, tmp):
    name = f"Pokemon-Journey-Gen1-4-{ed}.gba"
    seed = tmp / "origem.sav"
    with ZipFile(HERE.parent / "estabilidade-b/inicio-cinnabar" / (ed + ".zip")) as z:
        seed.write_bytes(z.read("new.sav"))
    c = P["bridge"](lib)
    log = {"base": sha256((old/name).read_bytes()).hexdigest(),
           "rom": sha256((new/name).read_bytes()).hexdigest(), "passos": {}}

    def boot(folder, save=seed):
        g = P["Run"](c, folder / name, save, tmp, P["FIELD"])
        trip = P["Trip"](g, out)
        trip.svc.native(0x082055D8, 12, 0)  # luz diurna só na cópia de teste
        return g, trip

    def snap(label, key, x, y, free=True):
        state = (*g.location(), *g.position(), g.unlocked())
        print(ed, label, state, flush=True)
        assert state == (*key, x, y, free)
        t.shot(label)
        log["passos"][label] = dict(estado=state, sha256=t.frames[label])

    def stage(x, y, key=TOWN):
        g.warp(key, x, y)
        c.frames(180, 0)

    def walk(seq):
        for button in seq:
            g.press(dict(u=64, d=128, r=16, l=32)[button], hold=14, wait=28)
        c.frames(190, 0)

    def scenes(prefix):
        for x, y, label in ((19, 12, "entrada"), (20, 6, "ginasio"), (16, 14, "porto")):
            stage(x, y)
            snap(prefix + label, TOWN, x, y)
        t.svc.native(0x0811E630, 0x11A7)  # isolar o estado após a vitória
        stage(8, 5, (96, 53))
        snap(prefix + "familia", (96, 53), 8, 5)

    g, t = boot(old)
    scenes("antes-")
    stage(17, 14)
    t.svc.save_and_continue(out/"rua-antiga.sav")
    snap("antiga", TOWN, 17, 14)
    c.stop()

    g, t = boot(new, out/"rua-antiga.sav")
    snap("calcada", TOWN, 14, 12)
    c.stop()
    g, t = boot(new)
    snap("retomar-casa", (96, 53), 4, 8)
    assert not g.flag(0x11A7)
    stage(7, 5, (96, 115))
    snap("antes-vitoria", (96, 115), 7, 5)
    scenes("depois-")
    stage(16, 7)
    walk("rrrrrr")
    snap("atras", TOWN, 22, 7)
    walk("llllll")
    snap("volta-atras", TOWN, 16, 7)
    stage(19, 12)
    # Da calçada até o quarto andar e de volta, apenas botões e Continue.
    walk("u")
    snap("chegada", (96, 112), 7, 9)
    walk("uuuu")
    snap("hall", (96, 112), 7, 5)
    walk("uuurrrrrr")
    snap("escada2", (96, 113), 2, 2)
    walk("rrrrr")
    snap("biblioteca", (96, 113), 7, 2)
    walk("rrrrrr")
    snap("escada3", (96, 114), 2, 2)
    walk("rrrrr")
    snap("jantar", (96, 114), 7, 2)
    walk("rrrrrr")
    snap("escada4", (96, 115), 2, 2)
    walk("rrrrdddr")
    snap("residencia", (96, 115), 7, 5)
    log["save"] = t.svc.save_and_continue(out/"cobertura.sav")
    snap("continuar", (96, 115), 7, 5)
    g.press(64, hold=2, wait=20)
    g.press(1, wait=105)
    snap("revanche", (96, 115), 7, 5, False)
    for _ in range(8):
        if g.unlocked():
            break
        g.press(2, wait=60)
    assert g.unlocked()
    walk("luuulllll")
    snap("volta3", (96, 114), 12, 2)
    walk("l"*11)
    snap("volta2", (96, 113), 12, 2)
    walk("l"*11)
    snap("volta1", (96, 112), 12, 2)
    walk("llllldddddddd")
    snap("saida", TOWN, 19, 12)
    walk("rrdddddll")
    snap("loja", TOWN, 19, 17)
    walk("u")
    snap("compras", MART, 4, 7)
    walk("d")
    snap("retorno-loja", TOWN, 19, 17)
    walk("llluuuurrr")
    snap("telhado-loja", TOWN, 19, 13)
    # Evento de Bill na saída do Ginásio. A fala trava os controles de propósito.
    c.stop()
    g, t = boot(new)
    t.svc.native(0x0811E630, 0x11A7)
    t.svc.native(0x0811E848, 6207)
    t.svc.native(0x0811E534, 0x4171, 1)
    try:
        g.warp(TOWN, 20, 5)
    except AssertionError:
        assert g.location() == TOWN and g.position() == (20, 5) and not g.unlocked()
    c.frames(150, 0)
    snap("convite", TOWN, 20, 5, False)
    for i in range(24):
        if g.unlocked():
            break
        g.press(1, wait=76)
        if g.location() == TOWN and g.position() == (22, 8) and "embarque" not in log["passos"]:
            snap("embarque", TOWN, 22, 8, False)
    snap("chegada-bill", (37, 46), 20, 6)
    c.stop()
    (out/"prova.json").write_text(json.dumps(log, indent=2)+"\n")


def main(lib, old, new, dest):
    dest.mkdir(parents=True, exist_ok=True)
    for ed in ("Normal", "Hard"):
        with TemporaryDirectory() as path:
            out = Path(path) / "provas"
            out.mkdir()
            run(lib, old, new, ed, out, Path(path))
            with ZipFile(dest/(ed+".zip"), "w", ZIP_DEFLATED) as z:
                for p in sorted(out.iterdir()):
                    z.write(p, p.name)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
