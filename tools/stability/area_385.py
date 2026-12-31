"""Verificar os marcadores restantes da triagem nas duas edições finais."""

from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from habitats_385 import DELTA, ROOT, numbers, prepare, set_phase, survey
from run import Session

# Pares válidos fora do retângulo conservador de habitats_385.
# Mapa, x, y e direção do primeiro passo.
DIVE = (
    (0x0034, 72, 46, "S"),
    (0x0036, 23, 15, "S"),
    (0x0037, 8, 27, "S"),
    (0x0038, 21, 17, "S"),
    (0x1845, 10, 6, "S"),
    (0x530A, 1, 12, "S"),
    (0x530C, 1, 12, "S"),
    (0x530E, 1, 12, "S"),
    (0x5310, 22, 39, "S"),
    (0x5312, 22, 39, "S"),
)
SURF = (
    (0x5A57, 0, 5, "S"),
    (0x5B1D, 4, 0, "L"),
    (0x5B1E, 5, 0, "L"),
    (0x5B41, 0, 3, "S"),
    (0x5B44, 3, 1, "L"),
    (0x5B53, 3, 0, "L"),
    (0x5C47, 0, 2, "S"),
    (0x5C50, 3, 0, "L"),
    (0x5D01, 1, 1, "L"),
    (0x5D36, 0, 3, "S"),
    (0x5D5B, 3, 0, "L"),
    (0x5D5E, 3, 0, "L"),
    (0x5E1F, 6, 1, "L"),
    (0x5E4A, 8, 0, "L"),
    (0x5F49, 1, 1, "L"),
    (0x5F58, 6, 1, "L"),
    (0x5F5D, 5, 0, "L"),
    (0x5F61, 17, 0, "L"),
    (0x6004, 8, 1, "L"),
)
CROSSING = [92, 54, 0, 1]
ACCESS = [("LO", [92, 26, 36, 51]), ("OL", [92, 55, 0, 1]), ("NS", [92, 57, 15, 0])]


def exercise(s, plan):
    sys.path.insert(0, str(ROOT / "mods/hoenn/gen1-4-dewford-ivs"))
    from test_services import Services

    native = Services(s.g).native
    wanted = defaultdict(set)
    for n, key, *_ in plan["review"]:
        wanted[key].add(n)

    def samples(mid):
        # Chamar as rotinas do jogo com o mapa carregado. Não forçar espécies.
        assert native(0x08171074, mid) == plan["owner"](mid)
        targets = wanted.pop(numbers(mid))
        result = []
        s.seed_rng()
        for method in (1, 3):
            bands = plan["phases"](mid, method)
            for phase in range(3):
                needed = {n for n in targets if phase in bands.get(n, ())}
                if not needed:
                    continue
                set_phase(s, phase)
                assert native(0x081799CC) == phase and native(0x08179D3C, method)
                for i in range(1024):
                    sid = native(0x08179A78, 1, method)
                    n = plan["dex"][sid]
                    if n in needed:
                        result.append([n, method, phase, i + 1])
                        needed.remove(n)
                        targets.remove(n)
                    if not needed:
                        break
                assert not needed, (mid, method, phase, needed)
        assert not targets, (mid, targets)
        return result

    def read(row, diving=False):
        avatar = s.read8(0x02001560)
        assert avatar & (16 if diving else 8)
        return [row["position"], avatar]

    lanes = []
    for mid, x, y, key in DIVE + SURF:
        diving = (mid, x, y, key) in DIVE
        start = [*divmod(mid, 256), x, y]
        rows = [read(prepare(s, start, not diving), diving)]
        dx, dy = DELTA[key]
        s.move(key)
        rows.append(
            read(s.verify(start[:2] + [x + dx, y + dy], surf=not diving), diving)
        )
        s.move("O" if key == "L" else "N")
        rows.append(read(s.verify(start, surf=not diving), diving))
        lanes.append([mid, rows, samples(mid)])

    for keys, origin in ACCESS:
        rows = [read(prepare(s, origin, True))]
        s.move(keys[0])
        rows.append(read(s.verify(CROSSING)))
        rolls = samples(0x5C36) if keys == "LO" else []
        s.move(keys[1])
        rows.append(read(s.verify(origin)))
        lanes.append([0x5C36, rows, rolls])
    assert not wanted
    blocked = []
    for x, direction in ((8, "O"), (10, "L")):
        start = [36, 0, x, 16]
        rows = [prepare(s, start, False)["position"]]
        for key in ("S", direction):
            s.move(key)
            rows.append(s.verify(start, surf=False)["position"])
        blocked.append(rows)
    return dict(lanes=lanes, navel=blocked)


def run(lib, ed, dest):
    rom = ROOT / f"roms/Pokemon-Journey-Gen1-4-{ed}.gba"
    seed = ROOT / f"Aqui/provas-ia2-gen1-4/24-insignias/{ed.lower()}-24-insignias.sav"
    raw = rom.read_bytes()
    plan = survey(raw)
    with TemporaryDirectory() as tmp:
        s = Session(lib, rom, seed, Path(tmp), dest / ed)
        try:
            result = exercise(s, plan)
        finally:
            s.c.stop()
    result["rom"] = sha256(raw).hexdigest()
    (dest / ed / "margens.json").write_text(
        json.dumps(result, separators=(",", ":")) + "\n"
    )
    print(ed, sum(len(rolls) for _, _, rolls in result["lanes"]), "destinos conferidos")


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 4 or sys.argv[2] not in ("Normal", "Hard"):
        raise SystemExit(
            "python3 tools/stability/area_385.py mgba.so Normal|Hard pasta"
        )
    run(Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3]))
