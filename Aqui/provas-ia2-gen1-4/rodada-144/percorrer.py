"""Exercise reciprocal doors and borders of the IA 2 roster on the public Gen 1–4 ROMs."""

import argparse
import csv
import ctypes
from hashlib import sha256
import json
from pathlib import Path
import struct
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SEAMS = ROOT / "Aqui/provas-gen1-4/ia3/fechamento"
sys.path[:0] = [str(SEAMS), str(ROOT / "tools/hoenn"), str(ROOT / "mods/hoenn/porygon-prayer")]
from auditar_rom import index
from test_native import Run
from validate_atlas_candidate_batteries_native import save_menu

GROUPS = 0x1516C90
FIELD = 0x081A7A31
SEEDS = {
    "Kanto": ROOT / "Aqui/ia6-kanto/saves/normal-insignia-de-brock.sav",
    "Hoenn": ROOT / "Aqui/provas-ia2-gen1-4/Rustboro-Stone-Hard.sav",
}
DIRECTIONS = [(0, -1, 64), (0, 1, 128), (-1, 0, 32), (1, 0, 16)]
REVERSE = {64: 128, 128: 64, 32: 16, 16: 32}
MENU = dict(
    sCurrentStartMenuActions=0x0203AEA0,
    sNumStartMenuActions=0x0203AEAE,
    sStartMenuCursorPos=0x0203AE9C,
    sSaveDialogCallback=0x0203AE94,
    SaveOverwriteInputCallback=0x0821E9C0,
    SaveReturnSuccessCallback=0x0821DB14,
    sLockFieldControls=0x030017CC,
)


def table(path):
    with path.open() as f:
        return list(csv.DictReader(f, delimiter="\t"))


def digest(raw):
    return sha256(raw).hexdigest()


def nearby(first, second):
    return sum(abs(a - b) for a, b in zip(first, second, strict=True)) <= 1


class Field(Run):
    def unlocked(self):
        return super().unlocked() and not self.c.read8(MENU["sLockFieldControls"])

    def position(self):
        obj = 0x02001590 + 36 * self.c.read8(0x02001560 + 5)
        return self.c.read16(obj + 16) - 7, self.c.read16(obj + 18) - 7

    def text_speed(self):
        return self.c.read8(self.c.read32(0x030052D0) + 30) & 7

    def fast_text(self):
        if self.text_speed() == 2:
            return
        self.press(8, wait=90)
        rows = [
            self.c.read8(MENU["sCurrentStartMenuActions"] + i)
            for i in range(self.c.read8(MENU["sNumStartMenuActions"]))
        ]
        (option,) = [
            i
            for i, action in enumerate(rows)
            if self.c.read32(0x09091950 + 8 * action + 4) & ~1 == 0x0821E148
        ]
        for _ in rows:
            if self.c.read8(MENU["sStartMenuCursorPos"]) == option:
                break
            self.press(128)
        self.press(1, wait=120)
        (task,) = [
            a
            for a in range(0x03006D3C, 0x03006D3C + 640, 40)
            if self.c.read8(a + 4) and self.c.read32(a) & ~1 == 0x081A3068
        ]
        for _ in range(4):
            if self.c.read16(task + 10) == 2:
                break
            self.press(16)
        self.press(2, wait=120)
        self.press(2, wait=90)
        assert self.text_speed() == 2 and self.unlocked()

    def progress(self):
        masks = [sum(1 << i for i in range(8) if self.flag(base + i)) for base in (0xB5D, 0x1AB0, 0x1040)]
        party = []
        count = self.c.read8(0x020365C4)
        assert 1 <= count <= 6
        for i in range(count):
            mon = 0x020365CC + 100 * i
            party.append([self.c.read32(mon), self.c.read32(mon + 4), self.c.read8(mon + 84)])
        return dict(insignias=masks, protagonista=self.var(0x405F), equipe=party, texto=self.text_speed())

    def move(self, key):
        self.c.frames(12, key)
        self.c.frames(130, 0)

    def save_return(self, path):
        save_menu(dict(lib=self.c, s=MENU, step=lambda n: self.c.frames(n, 0), press=self.press), path)
        self.c.stop()
        self.boot(path)
        return digest(path.read_bytes())


class World:
    def __init__(self, rom):
        self.rom = rom
        registry = table(SEAMS / "registro.tsv")
        self.data = index(rom, registry, GROUPS)
        self.names = {(int(r["grupo"]), int(r["numero"])): r["mapa"] for r in registry}
        self.grids = {}

        def ptr(at):
            return struct.unpack_from("<I", rom, at)[0] - 0x08000000

        for g, n in self.names:
            layout = ptr(ptr(ptr(GROUPS + 4 * g) + 4 * n))
            width, height = struct.unpack_from("<II", rom, layout)
            self.grids[g, n] = width, height, ptr(layout + 12)

    def walkable(self, loc, x, y):
        width, height, grid = self.grids[loc]
        if not (0 <= x < width and 0 <= y < height):
            return False
        (word,) = struct.unpack_from("<H", self.rom, grid + 2 * (y * width + x))
        return not word & 0xC00 and word >> 12 != 1

    def doors(self, loc):
        cases = []
        for i, (x, y, _, number, dn, dg) in enumerate(self.data[loc][2]):
            dest = dg, dn
            if dest == loc or dest not in self.data or number >= len(self.data[dest][2]):
                continue
            tx, ty, _, back, bn, bg = self.data[dest][2][number]
            if (bg, bn, back) != (*loc, i):
                continue
            name = self.names[dest]
            rank = 0 if "PokemonCenter_1F" in name else 1 if "House" in name else 2
            for dx, dy, key in DIRECTIONS:
                start = x - dx, y - dy
                if self.walkable(loc, *start):
                    cases.append(
                        (
                            rank,
                            dict(
                                tipo="porta",
                                partida=start,
                                tecla=key,
                                alvo=(x, y),
                                destino=dest,
                                entrada=(tx, ty),
                            ),
                        )
                    )
        return [case for _, case in sorted(cases, key=lambda pair: pair[0])]

    def borders(self, loc):
        w, h, _ = self.grids[loc]
        cases = []
        for direction, offset, g, n in self.data[loc][1]:
            dest = g, n
            if direction not in (1, 2, 3, 4) or dest not in self.grids:
                continue
            nw, nh, _ = self.grids[dest]
            for p in range(w if direction <= 2 else h):
                if direction == 1:
                    start, end, key = (p, h - 1), (p - offset, 0), 128
                elif direction == 2:
                    start, end, key = (p, 0), (p - offset, nh - 1), 64
                elif direction == 3:
                    start, end, key = (0, p), (nw - 1, p - offset), 32
                else:
                    start, end, key = (w - 1, p), (0, p - offset), 16
                if self.walkable(loc, *start) and self.walkable(dest, *end):
                    cases.append(
                        dict(tipo="divisa", partida=start, tecla=key, alvo=start, destino=dest, entrada=end)
                    )
        return cases


def trip(run, loc, case):
    dest, entry, key = case["destino"], case["entrada"], case["tecla"]
    run.warp(loc, *case["partida"])
    run.move(key)
    # An arrow mat needs another outward input after stepping onto the tile.
    if case["tipo"] == "porta" and run.location() == loc and run.position() == case["alvo"]:
        run.move(key)
    if run.location() != dest or not nearby(run.position(), entry) or not run.unlocked():
        return None
    arrival = run.position()
    if case["tipo"] == "divisa":
        if arrival != entry:
            return None
        back = REVERSE[key]
    else:
        delta = entry[0] - arrival[0], entry[1] - arrival[1]
        back = next((k for dx, dy, k in DIRECTIONS if (dx, dy) == delta), 128)
    run.move(back)
    if case["tipo"] == "porta" and run.location() == dest and run.position() == entry:
        run.move(back)
    if run.location() == dest and run.unlocked():
        x, y = run.position()
        for dx, dy, k in DIRECTIONS:
            if (x + dx, y + dy) == entry:
                run.move(k)
                break
    if run.location() == loc and nearby(run.position(), case["alvo"]) and run.unlocked():
        return dict(**case, chegada=arrival, retorno=run.position())
    return None


def exercise(edition, rom_path, library, out, origin, subset, base="publica"):
    raw = rom_path.read_bytes()
    rom_hash = digest(raw)
    if base == "four-island":
        manifest = ROOT / "mods/hoenn/gen1-4-four-island/validation.json"
        expected = json.loads(manifest.read_bytes())[edition]["rom_sha256"]
    else:
        manifest = ROOT / "mods/hoenn/gen1-4-atlas-campaign" / (edition + "-native.json")
        expected = json.loads(manifest.read_bytes())["rom_sha256"]
    assert rom_hash == expected
    world = World(raw)
    seed = SEEDS[origin]
    core = ctypes.CDLL(str(library))
    core.image.restype = ctypes.c_void_p
    core.read32.restype = ctypes.c_uint32
    rows = table(HERE / "mapas.tsv")
    if subset:
        rows = [r for r in rows if r["map_id"] in subset]
        assert len(rows) == len(set(subset))
    out.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory() as tmp:
        run = Field(core, rom_path, seed, Path(tmp), FIELD)
        try:
            run.fast_text()
            progress = run.progress()
            start = ctypes.create_string_buffer(core.checkpoint_size())
            assert core.save_checkpoint(start)
            for r in rows:
                map_id = r["map_id"]
                loc = int(r["grupo"]), int(r["numero"])
                assert world.names[loc] == r["mapa"]
                result = dict(
                    edicao=edition,
                    rom_sha256=rom_hash,
                    origem=origin,
                    bateria=str(seed.relative_to(ROOT)),
                    bateria_sha256=digest(seed.read_bytes()),
                    map_id=map_id,
                    mapa=r["mapa"],
                    grupo_numero=loc,
                    progresso=progress,
                    tentativas=0,
                    estado="sem percurso confirmado",
                )
                for case in world.doors(loc)[:12] + world.borders(loc)[:20]:
                    assert core.load_checkpoint(start)
                    result["tentativas"] += 1
                    try:
                        proof = trip(run, loc, case)
                    except AssertionError:
                        continue
                    if proof is None:
                        continue
                    assert run.progress() == progress
                    result.update(estado="ida e volta", percurso=proof)
                    try:
                        saved = run.save_return(out / (map_id + ".sav"))
                        assert (
                            run.progress() == progress
                            and run.position() == proof["retorno"]
                            and run.location() == loc
                        )
                    except AssertionError as error:
                        result["retomada_pendente"] = (
                            str(error) or "Conferir a posição e o estado após Continue"
                        )
                        break
                    result.update(
                        estado="ida, volta e Continue", depois_continue=run.position(), save_sha256=saved
                    )
                    break
                (out / (map_id + ".json")).write_text(
                    json.dumps(result, indent=2, ensure_ascii=False) + "\n"
                )
                print(edition, map_id, result["estado"], flush=True)
        finally:
            core.stop()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("edition", choices=("Normal", "Hard"))
    for key in ("rom_path", "library", "out"):
        parser.add_argument(key, type=lambda value: Path(value).resolve())
    parser.add_argument("--base", choices=["publica", "four-island"], default="publica")
    parser.add_argument("--origin", choices=SEEDS)
    parser.add_argument("--map", action="append", dest="subset")
    args = vars(parser.parse_args())
    args["origin"] = args["origin"] or ("Kanto" if args["edition"] == "Normal" else "Hoenn")
    exercise(**args)
