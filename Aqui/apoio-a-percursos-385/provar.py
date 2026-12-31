"""Ensaio local dos 73 mapas de apoio à IA A após o #388."""
import argparse
import ctypes
from hashlib import sha256
import json
import os
from pathlib import Path
import sys
from struct import unpack_from
from tempfile import TemporaryDirectory
import time
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[2]
IA2 = ROOT / "Aqui/provas-ia2-gen1-4"
IA4 = ROOT / "Aqui/provas-gen1-4/ia4"
IA6 = ROOT / "Aqui/ia6-kanto/saves"
sys.path[:0] = [str(IA2 / "salas-de-evento"), str(IA4 / "mapas"), str(ROOT / "tools/hoenn")]
from jogar import (
    CATEGORIES, FIELD, Game, advance, arena, contest, league, party_bytes, screenshot, select_party,
)
from campo import place_outside, field_ready
from batalha import finish_battle
from circuitos import Cart, traverse, use_door
from test_gen1_4_estabilidade_c import slots

LAYER = "gen1-4-duplas-galactic"
KEYS = dict(N=64, S=128, L=16, O=32, A=1, B=2)


def at(g, *expected):
    actual = (*g.location(), *g.position())
    if actual[:len(expected)] != expected or not g.unlocked():
        raise ValueError((expected, actual, g.unlocked(), hex(g.c.read32(0x030067D8))))


def snap(g, name):
    row = g.photo(name)
    row.update(livre=g.unlocked(), surf=bool(g.c.read8(0x02001560) & 8))
    g.shots.append(row)


def move(g, keys):
    for key in keys:
        g.press(KEYS[key], 2 if key in "AB" else 11, 150)


def put(g, group, number, x, y):
    place_outside(g, (group, number), x, y)
    at(g, group, number, x, y)


def save(g, name="continue"):
    pos = (*g.location(), *g.position())
    at(g, *pos)
    before = g.progress()
    path = g.output / (name + ".sav")
    g.saves[path.name] = g.save_continue(path)
    slots(path.read_bytes())
    if not g.unlocked():
        dialog(g)
    at(g, *pos)
    assert before == g.progress()
    snap(g, name)


def var(g, index, value):
    g.c.write16(g.c.read32(0x030052CC) + 0x2198 + 2 * (index - 0x4000), value)


def dialog(g):
    if not field_ready(g, dialogue=True):
        raise ValueError(("diálogo", g.location(), g.position()))


def storage(g):
    def talk(key):
        g.press(key, 2, 16)
        g.press(1, wait=60)
        dialog(g)
    put(g, 24, 57, 11, 5)
    origin = g.location()
    assert not g.flag(0x44C) and not g.flag(0xEF)
    talk(64)
    move(g, "N")
    at(g, *origin, 11, 5)
    snap(g, "fechado")
    put(g, 24, 63, 1, 6)
    talk(32)
    assert g.flag(0x44C) and not g.flag(0xEF)
    snap(g, "chave")
    put(g, *origin, 11, 5)
    talk(64)
    assert g.flag(0xEF)
    snap(g, "aberto")
    move(g, "N")
    at(g, 24, 61)
    snap(g, "dentro")
    save(g)
    assert g.flag(0x44C) and g.flag(0xEF)
    move(g, "S")
    at(g, *origin, 11, 5)
    snap(g, "volta")
    return dict(chave=True, deposito=True)


def dotted(g):
    put(g, 35, 115, 6, 6)
    snap(g, "origem")
    g.c.write8(0x0203BD5C, 1)
    g.initial_party = party_bytes(g)
    for n in (116, 117, 118, 119, 120, 115):
        room = g.location()
        warp = next(w for w in g.cart.room(room)[3] if w[4:] == (n, 35))
        use_door(g, g.cart, room, warp)
        assert field_ready(g)
        at(g, 35, n)
        snap(g, str(n))
        if n == 119:
            save(g)
    return dict(circuito=True)


# Partida da aproximação, comandos até o mapa de interesse, chegada e saída.
ROUTES = {
    "dewford": ((0, 21, 79, 8), "L", (76, 58), "O"),
    "rota1": ((37, 1, 22, 39), "S", (37, 19), "N"),
    "rota101": ((0, 10, 8, 19), "S", (0, 16), "N"),
    "rota102": ((0, 0, 29, 16), "L", (0, 17), "O"),
    # O script de aproximação interpreta y=139 como negativo. Começar no sul.
    "rota118": ((0, 33, 57, 0), "N", (0, 34), "S"),
    "rota13": ((37, 30, 14, 119), "S", (37, 31), "N"),
    "rota14": ((37, 33, 71, 7), "L", (37, 32), "O"),
    "rota17": ((37, 34, 2, 19), "S", (37, 35), "N"),
    "rota21_south": ((37, 8, 12, 0), "N", (37, 40), "S"),
    "rota24": ((37, 3, 22, 0), "N", (37, 43), "S"),
    "rota3": ((37, 2, 47, 20), "L", (37, 21), "O"),
    "rota9": ((37, 3, 47, 16), "L", (37, 27), "O"),
    "safarinorth": ((26, 0, 39, 0), "L", (26, 1), "O"),
    "safarinortheast": ((26, 1, 39, 0), "L", (26, 12), "O"),
    "safarinorthwest": ((26, 1, 0, 0), "O", (26, 0), "L"),
    "safarisoutheast": ((26, 3, 39, 16), "L", (26, 13), "O"),
    "saffron": ((37, 23, 23, 39), "S", (37, 11), "N"),
    "sevault": ((37, 17, 7, 19), "S", (37, 59), "N"),
    "pilar": ((37, 52, 23, 39), "L", (37, 53), "O"),
    "labirinto": ((37, 50, 2, 19), "S", (37, 51), "N"),
    "rota21north": ((37, 40, 12, 0), "N", (37, 39), "S"),
    "lobby": ((26, 18, 8, 15), "N", (84, 0), "SSS"),
    "enigma3": ((29, 0, 4, 2), "LNA", (29, 5), "S"),
    "enigma4": ((29, 0, 4, 2), "LNA", (29, 6), "S"),
    "recepcao": ((26, 4, 26, 66), "N", (26, 50), "LLSSS"),
    "prado": ((37, 16, 23, 12), "L", (37, 52), "O"),
    "vale": ((37, 56, 0, 90), "O", (37, 57), "L"),
    "four": ((92, 20, 7, 6), "L", (37, 15), "O"),
    "rota105": ((0, 19, 20, 79), "S", (0, 20), "N"),
    "galactic": ((24, 66, 37, 4), "A", (83, 21), "SS"),
    "scorched": ((0, 35, 19, 24), "N", (24, 73), "S"),
    "terra": ((24, 105, 5, 4), "S", (24, 104), "N"),
    "oficina": ((35, 88, 21, 10), "NL", (84, 2), "SS"),
    "torre3": ((35, 89, 4, 11), "NO", (35, 90), "O"),
    "torre4": ((35, 92, 4, 11), "NO", (35, 91), "O"),
    "torre6": ((35, 94, 11, 17), "NO", (35, 93), "O"),
    "enigma": ((29, 0, 4, 2), "LNA", (29, 3), "S"),
    "anne1": ((35, 5, 17, 9), "SS", (35, 16), "N"),
    "anne2": ((35, 8, 10, 3), "N", (35, 26), "S"),
    "capitao": ((35, 6, 30, 3), "NL", (35, 11), "O"),
    "tidal": ((25, 41, 16, 3), "NL", (25, 42), "L"),
}


def direct(g, name):
    origin, keys, target, back = ROUTES[name]
    if name.startswith("enigma"):
        var(g, 0x4044, target[1] - 3)
        var(g, 0x40A7, 1)
    if name == "tidal":
        var(g, 0x40D4, 1)
    put(g, *origin)
    g.initial_party = party_bytes(g)
    snap(g, "origem")
    if name == "galactic":
        g.press(64, 2, 40)
    move(g, keys)
    if name in ("galactic", "lobby") or name.startswith("enigma"):
        for _ in range(10):
            if g.location() == target:
                break
            g.press(1, wait=80)
    assert g.location() == target, (g.location(), g.position(), target)
    if name in ("anne1", "anne2") and not field_ready(g):
        finish_battle(g)
    dialog(g)
    at(g, *target)
    snap(g, "entrada")
    save(g)
    for key in back:
        move(g, key)
        if g.location() == origin[:2]:
            break
    dialog(g)
    at(g, *origin[:2])
    if name == "lobby":
        at(g, *origin[:2], 11, 16)
    else:
        assert sum(abs(a-b) for a, b in zip(g.position(), origin[2:])) <= 2
    snap(g, "volta")
    return dict(origem=origin, destino=target)


def indigo(g):
    class Final:
        # A cerimônia começa sem devolver o controle ao jogador.
        c = g.c
        press = g.press
        initial_party = party_bytes(g)

        def unlocked(self):
            return self.c.read32(0x030067D8) == FIELD

    try:
        g.warp((35, 79), 6, 12)
    except AssertionError:
        assert g.location() == (35, 79) and not g.unlocked()
    snap(g, "final")
    advance(g, lambda: g.c.read32(0x030067D8) == 0x080853FD and g.c.read32(0x030024FC) == 0x0805ED8D, 65)
    snap(g, "batalha")
    finish_battle(Final())
    advance(g, lambda: g.location() == (35, 80), 150)
    g.press(0, wait=180)
    advance(g, lambda: g.position() == (5, 4), 65)
    snap(g, "hall")
    progress = g.progress()
    for _ in range(80):
        g.press(1, wait=72)
    path = g.output / "liga.sav"
    assert g.c.export_save(os.fsencode(path))
    slots(path.read_bytes())
    g.saves[path.name] = sha256(path.read_bytes()).hexdigest()
    g.c.stop()
    g.boot(path)
    at(g, 38, 1, 6, 6)
    assert g.progress() == progress
    snap(g, "continue")
    return dict(vitoria=True, equipe_reforcada=True)


def tent(g, ed):
    with ZipFile(IA6.parent / "interiores" / (ed + ".zip")) as z:
        trace = json.loads(z.read("tenda/resultado.json"))
    buttons = {0: 0, 1: 2, 8: 8, 16: 64, 32: 128, 64: 32, 128: 16, 256: 1}
    put(g, 0, 14, 3, 8)
    snap(g, "origem")
    seen = False
    # O primeiro A e a espera na gravação antiga fazem parte do preparo.
    for _, frames, key in trace["controls"][2:]:
        if key == 8:
            break
        g.press(buttons[key], frames, 0)
        if not seen and g.location() == (6, 2) and g.position() == (6, 5):
            snap(g, "sala")
            seen = True
    assert seen
    at(g, 0, 14, 3, 8)
    snap(g, "volta")
    save(g)
    return dict(tenda=True)


def pwt(g):
    put(g, 84, 0, 5, 12)
    initial = party_bytes(g)
    snap(g, "inscricao")
    g.walk(64)
    advance(g, lambda: g.c.read32(0x030067D8) == 0x081AAF35, 20)
    select_party(g, 6)
    advance(g, lambda: g.location() == (84, 1), 8)
    advance(g, lambda: g.c.read32(0x030067D8) == 0x08176AB5, 14)
    for _ in range(3):
        g.press(1, wait=72)
    assert g.position() == (9, 6)
    snap(g, "rodada")
    advance(g, lambda: g.location() == (84, 0) and g.unlocked(), 50, key=2)
    assert initial == party_bytes(g)
    snap(g, "volta")
    save(g)
    return dict(equipe_restaurada=True)


class Opening(Game):
    def boot(self, save):
        if save is None:
            assert self.c.start(os.fsencode(self.rom))
        else:
            super().boot(save)

    def progress(self):
        # A abertura ainda não entregou o primeiro Pokémon.
        assert self.c.read8(0x020365C4) == 0
        return dict(insignias=[], protagonista=self.var(0x405F), equipe=[], texto=self.text_speed())


def truck(g, seed, ed):
    with ZipFile(seed) as z:
        trace = json.loads(z.read(f"{ed}/18/RED/registro.json"))
    # Só reutilizamos botões da introdução. O mapa e a chegada são lidos de novo.
    for frames, key in trace["keys"]:
        g.press(key, frames, 0)
        if g.location() == (25, 40) and g.unlocked():
            break
    at(g, 25, 40, 2, 2)
    g.press(0, wait=70)
    snap(g, "caminhao")
    move(g, "LLL")
    dialog(g)
    at(g, 38, 1, 6, 6)
    snap(g, "casa")
    g.fast_text()
    # A primeira gravação inicializa a Flash. A segunda conserva as duas gerações.
    g.save_continue(g.folder / "primeiro.sav")
    dialog(g)
    at(g, 38, 1, 6, 6)
    save(g)
    return dict(novo_jogo=True)


def shoal(g):
    def check(number):
        wet = g.flag(0xB90)
        low, high = ((24, n) for n in (number, number + 4))
        at(g, *low)
        layout = g.c.read16(g.c.read32(0x030052CC) + 0x32)
        assert layout == (168 if wet else 164) + number - 46
        w, h, a, _ = g.cart.room(low)
        w2, h2, b, _ = g.cart.room(high)
        assert (w, h) == (w2, h2)
        grid = g.c.read32(0x03002618)
        stride = g.c.read32(0x03002610)
        samples = []
        for i in range(w * h):
            first, second = (unpack_from("<H", g.cart.data, base + 2 * i)[0] for base in (a, b))
            if first == second:
                continue
            x, y = i % w, i // w
            word = g.c.read16(grid + 2 * ((y + 7) * stride + x + 7))
            assert word == (second if wet else first)
            samples.append([x, y, word])
            if len(samples) == 8:
                break
        assert len(samples) == 8
        return dict(alta=wet, layout=layout, amostras=samples)

    put(g, 0, 40, 22, 20)
    snap(g, "costa")
    move(g, "N")
    outer = check(46)
    snap(g, "entrada")
    move(g, "S")
    assert field_ready(g), (g.location(), hex(g.c.read32(0x030067D8)))
    at(g, 0, 40, 22, 20)
    snap(g, "volta")
    move(g, "N")
    assert check(46) == outer
    put(g, 24, 46, 6, 3)
    move(g, "N")
    inner = check(47)
    assert inner["alta"] == outer["alta"]
    snap(g, "dentro")
    save(g)
    assert check(47) == inner
    move(g, "S")
    assert check(46) == outer and g.position() in ((6, 2), (6, 3))
    snap(g, "retorno")
    return dict(entrada=outer, interior=inner, fuso=os.environ.get("TZ"))


def perform(args, core, rom, data, name):
    ed = args.edition
    seed = IA2 / f"24-insignias/{ed.lower()}-24-insignias.sav"
    if name in CATEGORIES:
        seed = IA2 / "24-insignias/hard-24-insignias.sav"
    if name in ("palace", "pwt"):
        seed = IA2 / "pwt-gen1-equipe-regular/PWT-time-competitivo.sav"
    if name == "hoenn":
        seed = IA2 / f"qualificatoria-20/{ed.lower()}-ever-grande-qualificado.sav"
    if name == "galactic":
        seed = IA2 / f"galactic-final/{ed.lower()}-galactic-concluida.sav"
    if name in KANTO or name.startswith("enigma"):
        seed = IA6 / "normal-campeao-kanto-e-hoenn.sav"
    if name == "caminhao":
        seed = ROOT / "Aqui/alerta-visual-234/ia1/abertura/aberturas.zip"
    out = args.out / ed / name
    out.mkdir(parents=True, exist_ok=True)
    # Uma tentativa interrompida não pode aproveitar o registro de outra.
    result = out / "resultado.json"
    result.unlink(missing_ok=True)
    with TemporaryDirectory() as tmp:
        if name == "caminhao":
            g = Opening(core, rom, None, Path(tmp), FIELD)
        else:
            g = Game(core, rom, seed, Path(tmp), FIELD)
        try:
            g.inputs, g.shots, g.saves, g.output, g.cart = [], [], {}, out, Cart(data)
            # Sobretudo na recepção do PWT, o Continue pode iniciar um diálogo.
            if name != "caminhao":
                if not g.unlocked():
                    advance(g, g.unlocked, 30, key=2)
                g.fast_text()
                before = g.progress()
            if name == "caminhao":
                extra = truck(g, seed, ed)
                before = dict(insignias=[], novo_jogo=True)
            elif name.startswith("shoal"):
                extra = shoal(g)
            elif name in CATEGORIES:
                extra = contest(g, name)
                dialog(g)
                snap(g, "continue")
            elif name == "pwt":
                extra = pwt(g)
            elif name == "tenda":
                extra = tent(g, ed)
            elif name == "lost":
                g.initial_party = party_bytes(g)
                extra = dict(trechos=traverse(g, g.cart))
                snap(g, "resort")
                save(g)
            elif name == "palace":
                extra = arena(g, False)
                for _ in range(20):
                    if g.unlocked():
                        break
                    g.press(2, wait=50)
                at(g, 26, 22, 5, 7)
                move(g, "S")
                at(g, 26, 22, 5, 8)
                snap(g, "continue")
            elif name == "indigo":
                extra = indigo(g)
            elif name == "hoenn":
                extra = league(g)
            elif name == "deposito":
                extra = storage(g)
            elif name == "dotted":
                extra = dotted(g)
            else:
                extra = direct(g, name)
            assert g.unlocked() and before["insignias"] == g.progress()["insignias"]
            report = dict(edicao=ed, rom=sha256(data).hexdigest(), origem=str(seed.relative_to(ROOT)),
                          bateria=sha256(seed.read_bytes()).hexdigest(), caso=name, antes=before,
                          depois=g.progress(), controles=g.inputs, registros=g.shots,
                          baterias=g.saves, detalhes=extra)
            result.write_text(json.dumps(report, ensure_ascii=False, separators=(",", ":")) + "\n")
            print(ed, name, "OK", g.location(), g.position(), len(g.inputs), flush=True)
        except Exception:
            screenshot(core, out / "erro.png")
            print(ed, name, "ERRO", g.location(), g.position(), g.unlocked(), len(g.inputs), flush=True)
            raise
        finally:
            core.stop()


KANTO = {"tenda", "indigo", "oficina", "torre3", "torre4", "torre6", "anne1", "anne2", "capitao", "tidal"}


def main():
    if not __debug__:
        raise RuntimeError("Ative os asserts do Python")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("library", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("edition", choices=("Normal", "Hard"))
    parser.add_argument("cases", nargs="*")
    args = parser.parse_args()
    core = ctypes.CDLL(str(args.library.resolve()))
    core.image.restype = ctypes.c_void_p
    core.read32.restype = ctypes.c_uint32
    rom = ROOT / f"roms/Pokemon-Journey-Gen1-4-{args.edition}.gba"
    data = rom.read_bytes()
    manifest = json.loads((ROOT / "mods/hoenn" / LAYER / "manifest.json").read_text())
    assert sha256(data).hexdigest() == manifest[args.edition]["rom_sha256"]
    scenarios = [*ROUTES, *CATEGORIES, "caminhao", "deposito", "dotted", "lost", "hoenn",
                 "indigo", "palace", "pwt", "tenda", "shoal0", "shoal6"]
    invalid = set(args.cases).difference(scenarios)
    if invalid:
        parser.error(f"Casos desconhecidos {sorted(invalid)}")
    for name in args.cases or scenarios:
        # Deslocamentos de seis horas invertem a maré no RTC do mGBA.
        if name in ("shoal0", "shoal6"):
            os.environ["TZ"] = "UTC+" + name[-1]
            time.tzset()
        perform(args, core, rom, data, name)


if __name__ == "__main__":
    main()
