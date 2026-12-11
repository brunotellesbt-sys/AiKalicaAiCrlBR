"""Percorre as salas pelos eventos nativos a partir da recepção ou do acesso indicado."""

import argparse
import ctypes
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(HERE.parent / "rodada-144"), str(HERE.parent / "acessos-dirigidos")]
from repetir import expected_rom, screenshot
from percorrer import digest, Field, FIELD
from campo import place_outside
from verificar import validate_save

CATEGORIES = {"COOL": 37, "BEAUTY": 35, "CUTE": 39, "SMART": 38, "TOUGH": 36}
LOBBY = (13, 4)


class Game(Field):
    def press(self, key, hold=2, wait=42):
        self.inputs.append([key, hold, wait])
        super().press(key, hold, wait)

    def walk(self, key):
        self.press(key, 12, 130)

    def photo(self, label):
        filename = label + ".png"
        screenshot(self.c, self.output / filename)
        return dict(
            arquivo=filename,
            grupo_numero=list(self.location()),
            xy=list(self.position()),
            entrada=len(self.inputs),
        )

    def cold(self, tag):
        save = self.output / (tag + ".sav")
        loc = self.location()
        pos = self.position()
        progress = self.progress()
        fingerprint = self.save_return(save)
        assert self.location() == loc and self.position() == pos and self.progress() == progress
        record = dict(
            map_id=tag,
            grupo_numero=list(loc),
            depois_continue=list(pos),
            progresso=progress,
            save_sha256=fingerprint,
        )
        validate_save(save.read_bytes(), record)
        return dict(**record, arquivo=save.name)


def contest(g, category):
    place_outside(g, LOBBY, 14, 4)
    g.walk(64)
    # Same campaign battery in both editions. At this point the receptionist
    # has offered the Pokéblock Case, then entry, rank and the five categories.
    for i in range(13):
        g.press(1, 2, 72)
    picture = g.photo("inscricao")
    for _ in range(list(CATEGORIES).index(category)):
        g.press(128, 2, 38)
    g.press(1, 2, 72)
    target = (25, CATEGORIES[category])
    for _ in range(35):
        if g.location() == target:
            break
        g.press(1, 2, 72)
    assert g.location() == target, (category, g.location())
    arrival = g.photo("entrada")
    play = None
    for n in range(1300):
        if g.location() == LOBBY and g.unlocked():
            break
        if n == 180:
            play = g.photo("competicao")
        g.press(1, 2, 72)
    assert play and g.location() == LOBBY and g.unlocked() and g.flag(0x155), (
        category,
        n,
        g.location(),
        g.position(),
    )
    return dict(
        mapas=["MAP_CONTEST_HALL_" + category],
        controles_de_competicao=n,
        pontos=[picture, arrival, play, g.photo("volta")],
        save=g.cold("apos-concurso"),
    )


def advance(g, condition, limit, key=1):
    for _ in range(limit):
        if condition():
            return
        g.press(key, wait=72)
    raise AssertionError(("Evento não atingido", g.location(), g.position(), hex(g.c.read32(0x030067D8))))


def select_party(g, size):
    # The lobby uses the native Frontier party menu. The cursor moves to
    # CONFIRM as soon as the required number of party members has entered.
    assert g.c.read32(0x030067D8) == 0x081AAF35
    for slot in range(size):
        if slot:
            g.press(16 if slot == 1 else 128, wait=72)
        g.press(1, wait=72)
        g.press(1, wait=72)
    g.press(1, wait=72)


def party_bytes(g):
    return bytes(g.c.read8(0x020365CC + i) for i in range(600))


def arena(g, pwt):
    origin = (84, 0) if pwt else (26, 22)
    target = (84, 1) if pwt else (26, 24)
    place_outside(g, origin, 5, 12 if pwt else 8)
    g.walk(64)
    initial = party_bytes(g)
    progress = g.progress()
    advance(g, lambda: g.c.read32(0x030067D8) == 0x081AAF35, 20)
    photos = [g.photo("inscricao")]
    select_party(g, 6 if pwt else 3)
    if pwt:
        advance(g, lambda: g.location() == target, 8)
        # Wait for the scorecard, dismiss it, then stop at the round prompt.
        advance(g, lambda: g.c.read32(0x030067D8) == 0x08176AB5, 14)
        g.press(1, wait=72)
        g.press(1, wait=72)
        g.press(1, wait=72)
        actors = [0x02001590 + 36 * i for i in range(16)]
        (opponent,) = [
            a
            for a in actors
            if g.c.read8(a) & 1
            and g.c.read8(a + 8) == 14
            and (g.c.read8(a + 10), g.c.read8(a + 9)) == target
        ]
        dest = [g.c.read16(opponent + j) - 7 for j in (16, 18)]
        start = [g.c.read16(opponent + j) - 7 for j in (12, 14)]
        assert g.position() == (9, 6) and start == [17, 6] and dest == [13, 6], (g.position(), start, dest)
        photos.append(g.photo("rodada"))
        g.press(2, wait=72)
        maps = ["MAP_JOURNEY_PWT_ARENA"]
        details = dict(adversario_partida=start, adversario_chegada=dest)
    else:
        advance(g, lambda: g.location() == (26, 23), 24)
        photos.append(g.photo("corredor"))
        advance(g, lambda: g.location() == target, 15)
        g.press(1, wait=72)
        photos.append(g.photo("sala"))
        advance(
            g, lambda: g.c.read32(0x030067D8) == 0x080853FD and g.c.read32(0x030024FC) == 0x0805ED8D, 45
        )
        photos.append(g.photo("batalha"))
        g.press(16, wait=12)
        g.press(128, wait=12)
        assert g.c.read8(0x02000360) == 3, g.c.read8(0x02000360)
        g.press(1, wait=72)
        g.press(64, wait=18)  # The forfeit prompt initially highlights NO.
        advance(g, lambda: g.c.read8(0x02000148) == 9, 15)
        maps = [
            "MAP_BATTLE_FRONTIER_BATTLE_PALACE_CORRIDOR",
            "MAP_BATTLE_FRONTIER_BATTLE_PALACE_BATTLE_ROOM",
        ]
        details = dict(desfecho_batalha=9)
    advance(g, lambda: g.location() == origin and g.unlocked(), 50)
    assert progress == g.progress() and initial == party_bytes(g)
    photos.append(g.photo("volta"))
    return dict(
        mapas=maps,
        pontos=photos,
        equipe_restaurada_sha256=digest(initial),
        **details,
        save=g.cold("apos-arena"),
    )


def league(g):
    from batalha import finish_battle
    import os

    class ChampionBattle:
        # The map script keeps the controls locked between the victory and
        # the ceremony. The battle driver stops on return to the field.
        def __init__(self):
            self.c = g.c
            self.press = g.press
            self.initial_party = party_bytes(g)

        def unlocked(self):
            return self.c.read32(0x030067D8) == FIELD

    assert not g.flag(0xB5A)
    place_outside(g, (16, 8), 5, 3)
    g.walk(64)
    assert g.location() == (16, 4), (g.location(), g.position())
    g.press(0, wait=150)
    photos = [g.photo("wallace")]
    advance(g, lambda: g.c.read32(0x030067D8) == 0x080853FD and g.c.read32(0x030024FC) == 0x0805ED8D, 55)
    photos.append(g.photo("batalha"))
    finish_battle(ChampionBattle())
    advance(g, lambda: g.location() == (16, 11), 130)
    g.press(0, wait=180)
    photos.append(g.photo("hall"))
    advance(g, lambda: g.flag(0xB5A), 45)
    ceremony_progress = g.progress()
    ceremony_position = list(g.position())
    # The game writes its own Hall of Fame battery during the registration.
    # Let the ceremony complete before disconnecting the core and using Continue.
    for _ in range(80):
        g.press(1, wait=72)
    save = g.output / "hall-da-fama.sav"
    assert g.c.export_save(os.fsencode(save))
    stored = dict(
        map_id="MAP_EVER_GRANDE_CITY_HALL_OF_FAME",
        grupo_numero=[16, 11],
        depois_continue=ceremony_position,
        progresso=ceremony_progress,
        save_sha256=digest(save.read_bytes()),
    )
    validate_save(save.read_bytes(), stored)
    g.c.stop()
    g.boot(save)
    assert g.location() == (1, 1) and g.flag(0xB5A) and g.progress() == ceremony_progress, (
        g.location(),
        g.progress(),
        ceremony_progress,
    )
    stored["coordenada_gravada"] = stored.pop("depois_continue")
    photos.append(g.photo("continue"))
    return dict(
        mapas=["MAP_EVER_GRANDE_CITY_CHAMPIONS_ROOM", "MAP_EVER_GRANDE_CITY_HALL_OF_FAME"],
        pontos=photos,
        equipe_reforcada=True,
        titulo_apos_continue=True,
        retorno_continue=list(g.location()),
        save=dict(**stored, arquivo=save.name),
    )


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("edition", choices=("Normal", "Hard"))
    p.add_argument("version", choices=("publica", "corrigida"))
    p.add_argument("scenario", choices=[*CATEGORIES, "PWT", "PALACE", "LIGA"])
    for key in ("rom", "bridge", "output"):
        p.add_argument(key, type=lambda v: Path(v).resolve())
    a = p.parse_args()
    sha = digest(a.rom.read_bytes())
    assert sha == expected_rom(a.edition, a.version)
    seed = HERE.parent / "24-insignias/hard-24-insignias.sav"
    if a.scenario in {"PALACE", "PWT"}:
        seed = HERE.parent / "pwt-gen1-equipe-regular/PWT-time-competitivo.sav"
    if a.scenario == "LIGA":
        seed = HERE.parent / "qualificatoria-20" / (a.edition.lower() + "-ever-grande-qualificado.sav")
    core = ctypes.CDLL(str(a.bridge))
    core.image.restype = ctypes.c_void_p
    core.read32.restype = ctypes.c_uint32
    a.output.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory() as tmp:
        g = Game(core, a.rom, seed, Path(tmp), FIELD)
        try:
            g.inputs = []
            g.output = a.output
            g.fast_text()
            if a.scenario in CATEGORIES:
                report = contest(g, a.scenario)
            elif a.scenario == "LIGA":
                report = league(g)
            else:
                report = arena(g, a.scenario == "PWT")
            report.update(
                edicao=a.edition,
                versao=a.version,
                rom_sha256=sha,
                cenario=a.scenario,
                bateria=str(seed.relative_to(ROOT)),
                bateria_sha256=digest(seed.read_bytes()),
                entradas=g.inputs,
            )
            (a.output / "resultado.json").write_text(
                json.dumps(report, ensure_ascii=False, indent=2) + "\n"
            )
            print(a.edition, a.version, a.scenario, len(g.inputs), flush=True)
        finally:
            core.stop()


if __name__ == "__main__":
    main()
