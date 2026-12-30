"""Turnos de batalha, Sketch e evoluções do par Gen 1–4 em mGBA."""

import argparse
import ctypes
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / name) for name in ("manuais", "menus")]
from ensaiar import EDITIONS, ROOT, create, digest, pokemon, seed_path, seed_trainer
from verificar import PP

MOD = ROOT / "mods/hoenn/gen1-4-niveis-legado"
MON = 0x020365CC
# Cada caso parte do mesmo estado. Golpe, habilidades e itens de usuário e alvo.
CASES = {
    "soco": (7, 7, 7, 0, 0),
    "pele": (7, 7, 24, 0, 0),
    "capacete": (7, 7, 7, 0, 496),
    "pele_capacete": (7, 7, 24, 0, 496),
    "luva": (7, 7, 24, 760, 496),
    "magic_guard": (7, 98, 24, 0, 496),
    "surf": (57, 7, 7, 0, 0),
    "pressao": (57, 7, 46, 0, 0),
    "absorcao": (57, 7, 11, 0, 0),
    "mold_breaker": (57, 104, 11, 0, 0),
    "ability_shield": (57, 104, 11, 0, 758),
    "bulldoze": (523, 7, 7, 0, 0),
    "clear_body": (523, 7, 29, 0, 0),
    "covert_cloak": (523, 7, 7, 0, 761),
    "shield_dust": (523, 7, 19, 0, 0),
    "round": (496, 7, 7, 0, 0),
    "soundproof": (496, 7, 43, 0, 0),
    "aura_sphere": (396, 7, 7, 0, 0),
    "bulletproof": (396, 7, 171, 0, 0),
}
SKETCH = (5, 19, 38, 91, 98, 120, 146, 182, 223, 224, 238, 245, 252, 264, 291, 340)
# Fire, Water, Thunder, Leaf, Ice, Sun, Moon, Shiny.
STONES = range(211, 219)
EVOLUTIONS = {
    25: {213: 26}, 35: {217: 36}, 37: {211: 38}, 44: {214: 45, 216: 182},
    58: {211: 59}, 70: {214: 71}, 90: {212: 91}, 102: {214: 103}, 120: {212: 121},
    133: {211: 136, 212: 134, 213: 135, 214: 470, 215: 471},
}


def verify(log, edition):
    assert log["rom"] == json.loads((MOD / "manifest.json").read_bytes())[edition]["rom_sha256"]
    assert log["save"] == digest(seed_path(edition).read_bytes())
    rows = log["turnos"]
    assert rows.keys() == CASES.keys()
    recoil = {"pele": 500 // 8, "capacete": 500 // 6, "pele_capacete": 500 // 8 + 500 // 6}
    for name, row in rows.items():
        assert row["golpe"] == CASES[name][0]
        assert row["pp"] == (8 if name == "pressao" else 9), name
        assert row["velocidade_alvo"] == (5 if name == "bulldoze" else 6), name
        assert row["dano_usuario"] == recoil.get(name, 0), name
        if name in ("absorcao", "ability_shield"):
            assert row["dano_alvo"] == -125
        elif name in ("soundproof", "bulletproof"):
            assert row["dano_alvo"] == 0
        else:
            assert row["dano_alvo"] > 0, name
    assert log["sem_anterior"] == [166, 0]
    assert log["sketch"] == {str(m): [m, PP[str(m)]["pp"]] for m in SKETCH}
    assert set(log["uso"]) == set(log["sketch"])
    for key, row in log["uso"].items():
        move = int(key)
        assert row["pp_gastos"] == 1
        if move != 120:
            assert row["turnos"] == (2 if move in (19, 91, 291, 340) else 1)
        if move in (182, 252):  # Protect e Fake Out depois do primeiro turno
            assert row["dano_alvo"] == 0
        else:
            assert row["dano_alvo"] > 0, key
        if move == 38:
            assert row["dano_usuario"] > 0  # recuo de Double-Edge
        elif move == 120:
            assert row["dano_usuario"] == 400  # Self-Destruct
        elif move == 98:
            assert row["dano_usuario"] > 0  # controle de Tackle sem Protect
        else:
            assert row["dano_usuario"] == 0, key
    assert log["pedras"] == {str(s): [targets.get(i, 0) for i in STONES] for s, targets in EVOLUTIONS.items()}
    moves = [21, 51, 35, 78, 20, 30, 20, 30]
    evo = log["evolucao"]
    assert evo["antes"] == [70, 54, *moves] and evo["bolsa_antes"] == [1, 1]
    assert evo["depois"] == evo["continue"] == [71, 54, *moves]
    assert evo["bolsa_depois"] == evo["bolsa_continue"] == [0, 1]


def turn(run, move, ua=7, fa=7, ui=0, fi=0, other=150, number=1):
    from batalha import USER, FOE
    from amizade import menu

    c = run.c
    for x, ability, item, speed, hp in ((USER, ua, ui, 200, 400), (FOE, fa, fi, 15, 300)):
        for offset in (2, 4, 8, 10):
            c.write16(x + offset, 100)
        c.write16(x + 6, speed)
        c.write16(x + 42, hp)
        c.write16(x + 46, 500)
        c.write16(x + 32, ability)
        c.write16(x + 48, item)
        c.write16(x + 34, 0x101)
    for i in range(4):
        c.write16(FOE + 12 + 2*i, other)
        c.write8(FOE + 37 + i, 30)
    c.write16(USER + 12, move)
    c.write8(USER + 37, 1 if move == 166 else 10)
    run.press(1, wait=50)
    run.press(1, wait=25)
    for _ in range(320):
        if c.read8(0x020002AC) == number and menu(c):
            return dict(dano_alvo=300-c.read16(FOE+42), dano_usuario=400-c.read16(USER+42),
                        velocidade_alvo=c.read8(FOE+27), pp=c.read8(USER+37), golpe=c.read16(USER+12))
        c.frames(8, 0)
    raise AssertionError(("Fim do turno", move, number))


def use_copy(run, move):
    from batalha import USER, FOE
    from amizade import menu

    c = run.c
    hp, target, pp = c.read16(USER+42), c.read16(FOE+42), c.read8(USER+37)
    c.write8(USER+30, 12)  # Precisão máxima para isolar o efeito.
    run.press(1, wait=50)
    run.press(1, wait=25)
    for _ in range(450):
        n = c.read8(0x020002AC)
        # Self-Destruct encerra a luta com o único membro da equipe.
        if (n >= 3 and menu(c)) or (move == 120 and not c.read16(USER+42) and c.read16(FOE+42) < target):
            return dict(pp_gastos=pp-c.read8(USER+37), dano_alvo=target-c.read16(FOE+42),
                        dano_usuario=hp-c.read16(USER+42), turnos=n-2 if move != 120 else None)
        c.frames(8, 0)
    raise AssertionError(("Usar golpe copiado", move))


def battles(run, log):
    from batalha import visit, Services, FOE
    from amizade import menu, challenge, BATTLE

    c, svc = run.c, Services(run)
    seed_trainer(c, 235)
    create(svc, 235, 50)
    c.write8(0x02036FD5, 1)
    svc.native(0x0820E738, 0, 166, 0)
    assert visit(run, "Cerulean")
    challenge(run, "Cerulean")
    for _ in range(140):
        if menu(c):
            break
        if c.read32(0x030067D8) != BATTLE:
            run.press(1, wait=56)
        elif c.read32(0x030024FC) == 0x080637F5:
            run.press(2, wait=15)
        else:
            c.frames(8, 0)
    assert menu(c) and c.read16(FOE) == 150 and c.read8(0x020002AC) == 0
    state = ctypes.create_string_buffer(c.state_size())
    assert c.get_state(state)
    log["turnos"] = {}
    for name, args in CASES.items():
        assert c.put_state(state)
        log["turnos"][name] = turn(run, *args)
    assert c.put_state(state)
    fail = turn(run, 166)
    log["sem_anterior"] = [fail["golpe"], fail["pp"]]
    assert c.put_state(state)
    turn(run, 33, other=45)  # O alvo usa Growl antes do próximo turno.
    last = 0x02000336
    assert c.read16(last) == 45 and c.get_state(state)
    log["sketch"], log["uso"] = {}, {}
    for move in (45, *SKETCH):
        assert c.put_state(state)
        # Controle sem intervenção, depois isolar a rotina de cópia.
        if move != 45:
            c.write16(last, move)
        # O mesmo Tackle do alvo confronta Protect e o controle Quick Attack.
        row = turn(run, 166, number=2, other=33 if move in (182, 98) else 150)
        mon = pokemon(svc, MON)
        pair = [row["golpe"], row["pp"]]
        assert pair == [mon[2], mon[6]] == [move, PP[str(move)]["pp"]]
        if move != 45:
            log["sketch"][str(move)] = pair
            log["uso"][str(move)] = use_copy(run, move)


def stones(run, log, folder):
    from batalha import Services
    from testar_menus import menu, buttons

    c, svc = run.c, Services(run)
    # GetEvolutionTargetSpecies(mon, EVO_MODE_ITEM_USE, item, 0, 0, 0).
    stub = 0x0203B060
    for i, v in enumerate(bytes.fromhex("10b582b0002300930193034c00f002f802b010bd2047c046f1911c08")):
        c.write8(stub+i, v)
    log["pedras"] = {}
    for sid in EVOLUTIONS:
        create(svc, sid, 54)
        log["pedras"][str(sid)] = [svc.native(stub, MON, 3, item) for item in STONES]

    def stock():
        return [svc.native(0x08168450, item) for item in (214, 212)]

    create(svc, 70, 54)
    for slot, move in enumerate((21, 51, 35, 78)):
        svc.native(0x0820E738, 0, move, slot)
    for item in (214, 212):
        assert svc.native(0x0816869C, item, 1)
    evo = log["evolucao"] = dict(antes=pokemon(svc, MON), bolsa_antes=stock())
    menu(run, 2)
    buttons(run, [128]*6, 30)
    for wait in (50, 146, 120, *([125]*11), *([105]*4)):
        run.press(1, wait=wait)
    run.press(2, wait=105)  # Recusar Leaf Storm e confirmar.
    run.press(1, wait=110)
    buttons(run, [2]*10, 110)
    evo.update(depois=pokemon(svc, MON), bolsa_depois=stock())
    svc.save_and_continue(folder / "retorno.sav")
    evo["continue"] = pokemon(svc, MON)
    evo["bolsa_continue"] = stock()


def main():
    from testar_menus import play
    sys.path.insert(0, str(ROOT / "tools/hoenn"))
    from gen1_4_downloads import rom_at_layer

    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("lib", type=Path)
    p.add_argument("out", type=Path)
    args = p.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    c = ctypes.CDLL(str(args.lib.resolve()))
    c.image.restype = ctypes.c_void_p
    c.state_size.restype = ctypes.c_size_t
    for ed in EDITIONS:
        with TemporaryDirectory() as temp:
            folder = Path(temp)
            rom = folder / f"Pokemon-Journey-Gen1-4-{ed}.gba"
            rom.write_bytes(rom_at_layer(ROOT, ed, MOD.name))
            seed = seed_path(ed)
            log = dict(rom=digest(rom.read_bytes()), save=digest(seed.read_bytes()))
            with play(c, rom, seed, folder) as run:
                battles(run, log)
            with play(c, rom, seed, folder) as run:
                stones(run, log, folder)
            verify(log, ed)
            (args.out / f"interacoes-{ed}.json").write_text(json.dumps(log, indent=2)+"\n")
            print(ed, "OK", flush=True)


if __name__ == "__main__":
    main()
