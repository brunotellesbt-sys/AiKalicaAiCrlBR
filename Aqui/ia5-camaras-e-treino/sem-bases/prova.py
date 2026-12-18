"""Reproduzir a falta de memória do atlas e verificar partidas descartáveis no mGBA."""

from pathlib import Path
import json, sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "porto-celadon"))
from jogar import Cruise, Run, FIELD, bridge, game, digest, capture_atlas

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


def trial(c, cart, seed, dest, legacy):
    with TemporaryDirectory() as tmp:
        g = Run(c, cart, seed, Path(tmp), FIELD)
        t = Cruise(g, dest)
        limited = {}

        def capture(tag):
            state = c.read32(0x02009A78)
            if tag == "atlas-1x":
                # Limitar cada bloco livre apenas enquanto R é pressionado.
                start = a = c.read32(0x3001574)
                while True:
                    assert 0x201960C <= a < 0x2035B0C and c.read16(a + 2) == 0xA3A3, (
                        hex(a)
                    )
                    if not c.read8(a) & 1 and c.read32(a + 4) & 0x3FFFF > 12288:
                        limited[a] = c.read32(a + 4)
                        c.write32(a + 4, (limited[a] & ~0x3FFFF) | 12288)
                    a = c.read32(a + 12)
                    if a == start:
                        break
                print(hex(state), limited, flush=True)
                if not legacy:
                    assert state == 0x203BF00
            else:
                assert c.read32(state + 0x814) == 0x203C800
                t.shot("zoom")

        try:
            fast(c)
            g.warp((37, 6), 25, 37)
            c.frames(90, 0)
            before = t.state()
            try:
                capture_atlas(
                    dict(
                        lib=c,
                        s=SYM,
                        press=lambda k: g.press(k, 2, 40),
                        step=lambda n: c.frames(n, 0),
                        picture=capture,
                    )
                )
            except AssertionError:
                if not legacy or not limited:
                    raise
                c.frames(50, 0)
                t.shot("erro-anterior")
                return dict(telas=t.frames, livres=list(limited.values()))
            finally:
                for addr, v in limited.items():
                    c.write32(addr + 4, v)
            assert not legacy
            g.press(2, wait=200)
            g.press(2, wait=90)
            assert g.unlocked() and t.state() == before and c.read32(0x2009A78) == 0
            t.walk("RL")
            t.record("volta")
            return dict(telas=t.frames, livres=list(limited.values()), passos=t.track)
        finally:
            c.stop()


def fast(c):
    p = c.read32(0x030052D0) + 30
    c.write8(p, (c.read8(p) & ~7) | 2)


def recover(c, orig, cart, seed, dest):
    with TemporaryDirectory() as tmp:
        folder = Path(tmp)
        battery = folder / "interior.sav"
        old = Run(c, orig, seed, folder, FIELD)
        a = Cruise(old, dest)
        try:
            fast(c)
            c.write16(c.read32(0x030052CC) + 0x2198 + 2 * 0x97, 1)
            old.warp((25, 0), 4, 5)
            c.frames(120, 0)
            print("old", a.state(), flush=True)
            a.record("interior")
            a.svc.save_and_continue(battery)
        finally:
            c.stop()
        g = Run(c, cart, battery, folder, FIELD)
        t = Cruise(g, dest)
        try:
            t.record("saida")
            print("new", t.state(), flush=True)
            assert t.state() == (0, 13, 9, 1) and g.unlocked()
            t.walk("LR")
            t.svc.save_and_continue(folder / "saida.sav")
            assert t.state() == (0, 13, 9, 1)
            return dict(
                telas={**a.frames, **t.frames},
                passos=t.track,
                bateria=digest(battery.read_bytes()),
            )
        finally:
            c.stop()


def interact(g, direction):
    g.press(direction, 2, 16)
    g.press(1, 2, 80)


def stop(g):
    for _ in range(18):
        if g.unlocked():
            return
        g.press(2, wait=60)
    raise AssertionError(g.position())


def menus(c, cart, seed, dest):
    with TemporaryDirectory() as tmp:
        g = Run(c, cart, seed, Path(tmp), FIELD)
        t = Cruise(g, dest)
        try:
            fast(c)
            female = c.read8(c.read32(0x030052D0) + 16)
            print("female", female)
            g.warp((1, 3 if female else 1), 8 if female else 0, 2)
            c.frames(70, 0)
            interact(g, 64)
            for _ in range(7):
                if c.read8(0x0203655C) == 3:
                    break
                g.press(1, wait=60)
            c.frames(70, 0)
            t.shot("pc")
            print("pc", c.read8(0x0203655C), hex(c.read32(0x2036560)))
            assert c.read8(0x0203655C) == 3
            assert [c.read8(c.read32(0x2036560) + i) for i in range(3)] == [0, 1, 3]
            stop(g)
            g.warp((30, 0), 2, 4)
            c.frames(90, 0)
            interact(g, 64)
            stop(g)
            print("state1", g.var(0x40BE))
            c.write16(c.read32(0x030052CC) + 0x2198 + 0x48 * 2, 1000)
            c.write16(c.read32(0x030052CC) + 0x2198 + 0xBE * 2, 2)
            interact(g, 64)
            for _ in range(8):
                if c.read32(0x020017DC) or g.unlocked():
                    break
                g.press(1, wait=65)
            c.frames(55, 0)
            print("state2", g.var(0x40BE), hex(c.read32(0x020017DC)), g.unlocked())
            t.shot("flautas")
            for _ in range(5):
                g.press(128, wait=18)
            t.shot("sair")
            g.press(1, wait=70)
            assert g.var(0x40BE) == 2 and g.var(0x4048) == 1000
            stop(g)
            return t.frames
        except Exception:
            t.shot("falha")
            raise
        finally:
            c.stop()


def check_routes(c, cart, seed, dest):
    cases = [
        ("arvore", 25, 16, 26),
        ("amarela", 26, 24, 37),
        ("marrom", 29, 19, 71),
        ("azul", 31, 55, 16),
        ("moita", 34, 7, 102),
        ("vermelha", 38, 49, 4),
    ]
    with TemporaryDirectory() as tmp:
        g = Run(c, cart, seed, Path(tmp), FIELD)
        t = Cruise(g, dest)
        try:
            fast(c)
            for name, k, x, y in cases:
                g.warp((0, k), x, y)
                c.frames(70, 0)
                t.repel(250)
                t.reef("U", name)
                g.press(1, wait=65)
                assert g.unlocked() and t.state()[:3] == (k, x, y)
            return dict(telas=t.frames, trechos=cases)
        except Exception:
            t.shot("erro-rota")
            raise
        finally:
            c.stop()


def run(c, ed, base, output):
    cart, seed = game(ed)
    orig = base / cart.name
    dest = output / ed
    dest.mkdir(parents=True, exist_ok=True)
    report = dict(
        rom=digest(cart.read_bytes()),
        origem=digest(orig.read_bytes()),
        bateria=digest(seed.read_bytes()),
    )
    report["anterior"] = trial(c, orig, seed, dest, True)
    report["mapa"] = trial(c, cart, seed, dest, False)
    report["interior"] = recover(c, orig, cart, seed, dest)
    report["menus"] = menus(c, cart, seed, dest)
    report["rotas"] = check_routes(c, cart, seed, dest)
    (dest / "prova.json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    run(bridge(Path(sys.argv[1])), sys.argv[2], Path(sys.argv[3]), Path(sys.argv[4]))
