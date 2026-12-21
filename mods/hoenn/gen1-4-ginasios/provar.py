"""Percursos reais com o mGBA. O reforço de batalha é exclusivo da bateria de teste."""

from pathlib import Path
from hashlib import sha256
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import ctypes, json, sys
from percursos import SPECS, ORIGINAL, FACING, geometry, steps

ROOT = Path(__file__).resolve().parents[3]
PROOF = ROOT / "Aqui/provas-gen1-4/ia4/plantas-235"
sys.path.insert(0, str(PROOF))
from jogar import (
    Run,
    capture,
    change_map,
    move_to,
    place_outside,
    prepare_rematch,
    trainer_position,
    warp_record,
    finish_battle,
    UP,
    DOWN,
    LEFT,
    RIGHT,
)
from legado import progress, loaded


def controls(g, data, i, out):
    key, w, h, turns, gates = SPECS[i]
    _, road, actors = geometry(i)
    prepare_rematch(g, i)
    x, y, _, door, num, group = warp_record(data, 87, i)
    ex, ey, _, _, room, bank = warp_record(data, group, num, door)
    assert (bank, room) == (87, i) and (x, y) == road[0]
    start = (ex - 1, ey) if i == 7 else (ex, ey + 1)
    place_outside(g, (group, num), *start, dialogue=i == 4)
    change_map(g, RIGHT if i == 7 else UP, (87, i))
    assert g.position() in road[:2] and 2 in g.visible()
    capture(g.c).save(out / f"{i}-entrada.png")
    pending = list(range(1769 + i * 4, 1773 + i * 4))
    seen = []
    save = None
    for p in road[road.index(g.position()) + 1 :]:
        n = len(seen)
        if n < 4 and p == gates[n][:2]:
            assert trainer_position(g, pending[0]) == actors[n][:2]
            capture(g.c).save(out / f"{i}-posto{n}.png")
            move_to(g, p, pending, seen)
            assert len(seen) == n + 1 and seen[-1]["distance"] == 3
            print(key, "treinador", n + 1, flush=True)
        else:
            move_to(g, p)
            if n == 2 and save is None:
                save = p
                g.save_continue(out / f"{i}-meio.sav")
                assert g.position() == p and g.location() == (87, i)
                assert all(g.flag(0x1000 + s["trainer"] - 1760) for s in seen)
                assert not any(g.flag(0x1000 + s - 1760) for s in pending)
                capture(g.c).save(out / f"{i}-continue.png")
    assert not pending and save and len(seen) == 4 and 1 in g.visible()
    g.press({7: UP, 8: DOWN, 9: LEFT, 10: RIGHT}[FACING.get(i, 7)], hold=2, wait=60)
    assert g.position() == road[-1]
    capture(g.c).save(out / f"{i}-lider.png")
    g.press(1, wait=70)
    finish_battle(g, 1760 + i)
    assert g.flag(0x1040 + i) and g.flag(0x1048 + i)
    for p in reversed(road[1:-1]):
        move_to(g, p)
    change_map(g, DOWN, (group, num))
    returned = g.position()
    assert abs(returned[0] - ex) <= 1 and abs(returned[1] - ey) <= 2
    g.save_continue(out / f"{i}-saida.sav")
    assert g.position() == returned and g.location() == (group, num)
    assert g.flag(0x1040 + i) and g.flag(0x1048 + i)
    capture(g.c).save(out / f"{i}-saida.png")
    return dict(
        passos=len(road) - 1, alunos=seen, lider=1760 + i, continua=save, saida=returned
    )


def old_save(g, i, out):
    key, w, h, path, _ = ORIGINAL[i]
    place_outside(g, (87, i), w // 2, h - 2)
    capture(g.c).save(out / f"{i}-entrada.png")
    spot = next(
        (p for p in steps(path)[6:] if p not in geometry(i)[0]), (w // 2 - 2, h - 3)
    )
    place_outside(g, (87, i), *spot)
    g.save_continue(out / f"{i}-antigo.sav")
    assert g.position() == spot
    state = progress(g)
    # A partida do circuito já venceu o líder. Para a foto, reabrir a luta
    # só depois de gravar a bateria usada para verificar o Continue.
    prepare_rematch(g, i)
    place_outside(g, (87, i), *path[-1])
    assert 1 in g.visible()
    g.press({7: UP, 8: DOWN, 9: LEFT, 10: RIGHT}[FACING.get(i, 7)], hold=2, wait=60)
    assert g.position() == path[-1]
    capture(g.c).save(out / f"{i}-lider.png")
    return dict(antes=spot, estado=state)


def run(ed, rom, bridge, dest, mode, indices):
    dest = dest / ed
    out = dest / mode
    out.mkdir(parents=True, exist_ok=True)
    seed = dest / "inicio.sav"
    with ZipFile(PROOF / "provas.zip") as z:
        seed.write_bytes(z.read(ed + "/circuito.sav"))
    c = ctypes.CDLL(str(bridge.resolve()))
    c.image.restype = ctypes.c_void_p
    data = rom.read_bytes()
    digest = sha256(data).hexdigest()
    for i in indices:
        key, w, h, *_ = SPECS[i]
        print(ed, mode, key, flush=True)
        battery = dest / "antes" / f"{i}-antigo.sav" if mode == "legado" else seed
        with TemporaryDirectory() as tmp:
            g = Run(c, rom.resolve(), battery.resolve(), Path(tmp), 0x081A7A31)
            try:
                if mode == "antes":
                    report = old_save(g, i, out)
                elif mode == "legado":
                    prev = json.loads((dest / "antes" / f"{i}.json").read_bytes())
                    assert g.location() == (87, i) and g.position() == (
                        w // 2,
                        h - 3,
                    ), g.position()
                    assert progress(g) == prev["estado"] and {2, 255} <= set(
                        g.visible()
                    )
                    report = dict(depois=g.position(), blocos=loaded(c, data, i))
                    capture(c).save(out / f"{i}-retorno.png")
                    move_to(g, (w // 2, h - 2))
                else:
                    assert mode == "depois"
                    g.initial_party = bytes(c.read8(0x020365CC + n) for n in range(600))
                    report = controls(g, data, i, out)
                report.update(edicao=ed, sha256=digest, mapa=[87, i])
                (out / f"{i}.json").write_text(json.dumps(report, indent=2) + "\n")
            except Exception:
                capture(c).save(out / f"{i}-falha.png")
                print("Parou", g.position(), g.location(), flush=True)
                raise
            finally:
                c.stop()


if __name__ == "__main__":
    ed, rom, bridge, dest, mode, *ids = sys.argv[1:]
    run(ed, Path(rom), Path(bridge), Path(dest), mode, list(map(int, ids)) or range(8))
