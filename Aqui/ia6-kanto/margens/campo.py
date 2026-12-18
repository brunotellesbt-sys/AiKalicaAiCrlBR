"""Baterias pelo menu no par anterior e retomada no par com as margens."""
import ctypes
from hashlib import sha256
import json
from pathlib import Path
import sys
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE.parent / "ocupacao-silph"))
from continuidade import Regional, FIELD

# Origem no #282, posição esperada no Continue, Surf, barreira e passo livre.
CASES = {
    "foz": ((96,7,34,27), (34,25), True, "D", "U"),
    "rio": ((96,7,50,10), (50,10), True, "U", "R"),
    "enseada": ((0,30,4,29), (4,31), True, "", "U"),
    "gruta": ((0,30,5,32), (5,32), True, "", "R"),
    "limite": ((0,30,5,79), (5,79), True, "D", "R"),
    "bosque": ((0,3,1,34), (19,5), False, "", "R"),
    "costa": ((0,3,5,1), (19,5), False, "", "R"),
    "divisa": ((0,3,5,0), (19,5), False, "", "R"),
    "nadador": ((93,9,22,16), (22,16), True, "", "L"),
    "ilha": ((93,9,24,17), (26,17), False, "", "U"),
    "copas": ((37,0,23,2), (23,2), False, "U", "D"),
    "cais": ((37,0,23,24), (23,24), False, "", "R"),
    "cerulean": ((37,3,37,21), (37,21), False, "", "U"),
    "porto": ((76,17,12,42), (12,42), False, "", "L"),
}
DIR = dict(U=(64,0,-1), D=(128,0,1), L=(32,-1,0), R=(16,1,0))
BACK = dict(U="D", D="U", L="R", R="L")


def step(g, direction, wall=False):
    key, dx, dy = DIR[direction]
    x, y = old = g.position()
    dest = old if wall else (x+dx,y+dy)
    for _ in range(2):
        g.press(key,7,85)
        # A chamada aleatória do PokéNav pode pausar uma sequência.
        for _ in range(20):
            if g.unlocked():
                break
            g.press(1,2,60)
        if g.position() != old:
            break
    assert g.position() == dest and g.unlocked(), (old,direction,dest,g.position())
    return dest


def run(lib, folder, edition, previous, current, names):
    c = ctypes.CDLL(str(lib.resolve()))
    c.image.restype = ctypes.c_void_p
    c.read32.restype = ctypes.c_uint32
    folder.mkdir(parents=True, exist_ok=True)
    rom = f"Pokemon-Journey-Gen1-4-{edition}.gba"
    seed = folder / "inicio.sav"
    with ZipFile(ROOT / f"Aqui/provas-ia2-gen1-4/crise-sootopolis/ilhas-228/balcao/{edition}.zip") as z:
        seed.write_bytes(z.read("A/lilycove.sav"))

    def boot(base, save):
        g = Regional(c,(base / rom).resolve(),save.resolve(),folder,FIELD)
        g.output, g.inputs, g.steps, g.meta = folder, [], [], {}
        g.fast_text()
        return g

    if names == ["trajetos"]:
        paths(boot(current,seed),folder)
        c.stop()
        return
    for name in names or CASES:
        src, pos, surf, wall, direction = CASES[name]
        battery = folder / (name+"-antigo.sav")
        g = boot(previous,seed)
        if src[:2] == (0,3):  # Passar a cena automática da Devon, como no caso 14.
            for var,value in [(0x5a,7),(0x21,900)]:
                c.write16(c.read32(0x030052cc)+0x2198+2*var,value)
        g.warp(src[:2],*src[2:])
        c.frames(60,0)
        g.photo(name+"-antes")
        g.save_continue(battery)
        c.stop()
        g = boot(current,battery)
        c.frames(80,0)

        def check(xy):
            assert g.unlocked() and g.location() == src[:2]
            assert (g.position(),g.surfing()) == (xy,surf), (name,g.position(),g.surfing())
            if name in ("nadador","ilha"):
                assert g.actors()["4"] == [28,18]

        check(pos)
        g.photo(name)
        if wall:
            step(g,wall,True)
        to = step(g,direction)
        check(to)
        g.photo(name+"-ida")
        step(g,BACK[direction])
        check(pos)
        digest = g.save_continue(folder / (name+"-novo.sav"))
        check(pos)
        log = dict(mapa=src[:2], orig=src[2:], continue_antigo=pos, surf=surf,
                   bloqueio=wall, ida=to, volta=g.position(), continue_novo=True,
                   save_anterior=sha256(battery.read_bytes()).hexdigest(), save_novo=digest)
        (folder / (name+".json")).write_text(json.dumps(log))
        print(edition,name,pos,to,g.position(),flush=True)
        c.stop()


def paths(g, folder):
    results = {}
    for tag, loc, x, y, seq in [
        ("flores",(37,0),17,27,"RRRRRRLLLLLL"),
        ("sul",(37,0),23,26,"DDUU"),
        ("ponte",(37,0),18,26,"UUDD"),
        ("quina",(96,7),37,10,"LLRR"),
        ("estreito",(96,7),61,9,"RL"),
        ("canal",(96,8),5,1,"DDUU"),
        ("falesia",(0,30),4,30,"!UDU"),
        ("norte",(0,30),5,79,"!DUD"),
        ("porto",(76,17),12,42,"LR"),
        ("ginasio",(0,13),19,21,"UUDD"),
        ("cinzas",(0,13),3,23,"LLLRRR"),
        ("vermilion",(37,5),3,8,"LL!LRR"),
    ]:
        g.warp(loc,x,y)
        g.c.frames(80,0)
        g.photo(tag)
        wall = False
        record = []
        for k in seq:
            if k == "!":
                wall = True
                continue
            record.append(step(g,k,wall))
            wall = False
            assert g.location() == loc and g.surfing() == (loc in [(96,7),(96,8),(0,30),(37,5)])
            if tag == "flores" and len(record)==2:
                g.photo("livre")
        assert g.position() == (x,y), tag
        results[tag] = dict(mapa=loc, origem=(x,y), teclas=seq, passos=record)
        print(tag,record,flush=True)

    for name,loc,x,y,key,other,nx,ny in [
        ("rio-leste",(96,7),62,9,"R",(0,29),0,17),
        ("foz-canal",(96,7),21,31,"D",(96,8),5,0),
        ("canal-mar",(96,8),3,30,"D",(92,69),4,0),
        ("praia-mar",(0,30),0,32,"L",(92,69),7,1),
    ]:
        g.warp(loc,x,y)
        g.c.frames(80,0)
        g.photo(name+"-inicio")
        record = []
        for k,m,xy in [(key,other,(nx,ny)),(BACK[key],loc,(x,y))]:
            for _ in range(2):
                g.press(DIR[k][0],7,95)
                if g.location()==m:
                    break
            assert g.location()==m and g.position()==xy and g.surfing(), (name,g.location(),g.position())
            g.photo(name+("-ida" if k==key else "-volta"))
            record.append([*g.location(),*g.position()])
        results[name] = dict(teclas=key+BACK[key], passos=record)
        print(name,record,flush=True)
    (folder / "trajetos.json").write_text(json.dumps(results))


if __name__ == "__main__":
    lib,folder,ed,base,final,*cases = sys.argv[1:]
    run(Path(lib),Path(folder).resolve(),ed,Path(base),Path(final),cases)
