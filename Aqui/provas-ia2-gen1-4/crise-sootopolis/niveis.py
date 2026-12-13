"""Compara os oito encontros com níveis próximos, usando os saves anteriores da IA 2."""

import argparse
import ctypes
import struct
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from ilhas import HARDEN, ROOT, Regional, Services

# isort: split
from jornada import ACTIVE, FIELD, PARTY, digest, roster
from seguir import DOWN, LEFT, RIGHT, UP

# arquivo, direção, insígnias, bit da vitória, treinador, nível do inicial
CASES = [
    ("Route4-before-Eren-shared.sav", LEFT, 1, 0, 1551, 10),
    ("Dewford-antes-Luffy-2-atalho.sav", UP, 2, 9, 1557, 14),
    ("campanha-sete/FieryPath-Eren2-5.sav", DOWN, 5, 3, 1552, 20),
    ("campanha-v11/Normal.zip:A/inicio/insignia-7.sav", RIGHT, 7, 7, 1558, 23),
    ("quatro-encontros/Navio-antes-Luffy3.sav", DOWN, 11, 10, 1559, 27),
    ("quatro-encontros/Rota18-antes-Eren3.sav", UP, 13, 2, 1553, 29),
    ("quatro-encontros/WaterPath-antes-Luffy4.sav", DOWN, 15, 13, 1560, 31),
    ("quatro-encontros/BerryMaster-antes-Eren4.sav", DOWN, 20, 12, 1554, 36),
]


def team(level):
    # Mesmas famílias do grupo de Hoenn. Aplicar as evoluções por nível.
    roster = [(258, 259, 16), (46, 47, 24), (316, 317, 26), (48, 49, 31), (23, 24, 22), (425, 426, 28)]
    result = []
    for i, (base, evo, minimum) in enumerate(roster[: 2 if level < 16 else 6]):
        n = level - (i % 3)
        species = evo if n >= minimum else base
        result.append((260 if i == 0 and n >= 36 else species, n))
    return result


def seed(c, value):
    # Inicialização sfc32 usada pela IA 6 em golpes-rivais/gerar.py.
    a, b, x = 0, 0, value
    for i in range(1, 17):
        a, b, x = b ^ (b >> 9), (9 * x) & 0xFFFFFFFF, (((x << 21) | (x >> 11)) + a + b + i) & 0xFFFFFFFF
    c.write8(0x02036FD5, 0)
    for j, v in enumerate((a, b, x, 17)):
        c.write32(0x03006C78 + 4 * j, v)


def prepare(g, level):
    c = g.c
    svc = Services(g)
    seed(c, 226 + level)
    svc.native(0x081C7020)
    c.write8(0x020365C4, 0)
    for sid, n in team(level):
        # Em Cerulean, as ações dos NPCs podem alterar o sorteio durante
        # a limpeza da equipe. Reiniciar a sequência antes de cada criação.
        if level == 10:
            seed(c, 226 + sid)
        assert svc.native(0x0820EAA0, sid, n, 0) == 0
    c.write8(0x02036FD5, 1)
    party = roster(c)
    assert [(p["especie"], p["nivel"]) for p in party] == team(level)
    assert all(p["ps"] == p["maximo"] for p in party)
    g.meta["equipe_sha256"] = digest(bytes(c.read8(PARTY + i) for i in range(600)))
    print("jogador", [(p["especie"], p["golpes"]) for p in party], flush=True)


def surf(g):
    # Controle isolado dos dois primeiros encontros. Só na RAM, no mesmo slot
    # de Water Gun, com 15 PP e o checksum do registro recalculado.
    c = g.c
    start, key, data = Services(g).block(PARTY, 1)
    old = sum(struct.unpack("<6H", data))
    slot = struct.unpack_from("<4H", data).index(55)
    assert data[8 + slot] == 25
    struct.pack_into("<H", data, 2 * slot, 57)
    data[8 + slot] = 15
    checksum = c.read16(PARTY + 28) + sum(struct.unpack("<6H", data)) - old
    c.write16(PARTY + 28, checksum & 65535)
    for i, (word,) in enumerate(struct.iter_unpack("<I", data)):
        c.write32(start + 4 * i, word ^ key)
    assert Services(g).block(PARTY, 1)[2] == data
    g.meta["antes_surf_sha256"] = g.meta["equipe_sha256"]
    g.meta["equipe_sha256"] = digest(bytes(c.read8(PARTY + i) for i in range(600)))


def pick(c):
    # Uma regra para as duas edições. Não insistir em Água contra Water Absorb,
    # em Normal contra Duskull nem em Protect quando há golpe direto disponível.
    moves = {c.read16(ACTIVE + 12 + 2 * i): i for i in range(4) if c.read8(ACTIVE + 37 + i)}
    target = c.read16(ACTIVE + 140)
    # Aplicar a mesma prioridade da posição de Water Gun a Surf.
    if 57 in moves:
        moves[55] = moves[57]
    priorities = {
        123: (157, 88, 422, 16),
        176: (157, 88, 422),
        468: (157, 88, 422),
        355: (247, 506, 44, 371, 352, 55, 157),
        143: (249, 36, 163),
        486: (249, 36, 163),
        443: (352, 55, 36),
        444: (352, 55, 36),
        445: (352, 55, 36),
        66: (60, 93, 16),
        338: (352, 55, 247, 506, 44, 210),
    }
    water = target in (60, 61, 62, 270, 271, 272, 393, 394, 395)
    first = (71, 422, 405, 157, 88, 36, 210, 51, 124, 16) if water else priorities.get(target, (352, 55))
    common = (
        405,
        247,
        60,
        163,
        124,
        157,
        36,
        44,
        249,
        93,
        88,
        51,
        210,
        491,
        16,
        71,
        10,
        40,
        506,
        371,
        120,
        92,
        77,
        254,
    )
    return next((moves[m] for m in first + common if m in moves), next(iter(moves.values()), 0))


def battery_bytes(source):
    if ":" in source:
        archive, filename = source.split(":")
        with ZipFile(ROOT.parent / archive) as z:
            return z.read(filename)
    return (ROOT.parent / source).read_bytes()


class Trial(Regional):
    def capture(self, name):
        if name == "duelo-luta":
            # Retomar o avanço aleatório a cada quadro após o sorteio do adversário.
            self.c.write8(0x02036FD5, 1)
        super().capture(name)


def sample(c, rom, rom_sha, output, ed, idx, roll, with_surf):
    source, button, badges, bit, trainer, level = CASES[idx]
    raw = battery_bytes(source)
    with TemporaryDirectory() as tmp:
        battery = Path(tmp) / "copia.sav"
        battery.write_bytes(raw)
        g = Trial(c, rom, battery, Path(tmp), FIELD)
        try:
            g.output = output / ed / str(trainer) / str(roll)
            g.output.mkdir(parents=True, exist_ok=True)
            g.inputs, g.steps = [], []
            g.meta = {
                "edicao": ed,
                "rom_sha256": rom_sha,
                "bateria": source,
                "bateria_sha256": digest(raw),
                "semente": roll,
            }
            g.fast_text()
            wins = g.var(0x40FF)
            g.capture("origem")
            assert g.badges() == badges and not wins & (1 << bit)
            prepare(g, level)
            if with_surf:
                surf(g)
            if bit == 7:
                g.locate((37, 32), (23, 9))
            start = g.location()
            seed(c, roll)
            for _ in range(9):
                g.walk(button)
                if g.location() != start:
                    break
            assert g.location() != start
            if bit == 10:
                for _ in range(4):
                    if not g.unlocked():
                        break
                    g.walk(DOWN)
            if bit == 0:
                # Nenhum movimento em Cerulean deve consumir o sorteio do rival.
                seed(c, roll)
            report = g.fight("duelo", move_selector=pick)
            assert report["treinador"] == trainer and g.badges() == badges
            assert g.var(0x40FF) == (wins | (1 << bit) if report["resultado"] == 1 else wins)
            g.write()
            print("fim", ed, trainer, report["resultado"], flush=True)
        except Exception:
            g.photo("falha")
            g.write()
            raise
        finally:
            c.stop()


def main():
    if not __debug__:
        raise RuntimeError("Execute sem -O")
    p = argparse.ArgumentParser()
    p.add_argument("--roms", type=Path, default=ROOT.parents[2] / "roms")
    p.add_argument("--surf", action="store_true")
    p.add_argument("edition", choices=list(HARDEN))
    p.add_argument("bridge", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("roll", type=int)
    p.add_argument("cases", nargs="*", type=int)
    args = p.parse_args()
    rom = args.roms.resolve() / f"Pokemon-Journey-Gen1-4-{args.edition}.gba"
    published = {
        name: sha
        for sha, name in (line.split() for line in (rom.parent / "SHA256SUMS").read_text().splitlines())
    }
    assert digest(rom.read_bytes()) == published[rom.name] == HARDEN[args.edition]["rom_sha256"]
    c = ctypes.CDLL(str(args.bridge.resolve()))
    c.read32.restype = ctypes.c_uint32
    c.image.restype = ctypes.c_void_p
    output = args.output / "surf" if args.surf else args.output
    count = 2 if args.surf else len(CASES)
    for idx in args.cases or range(count):
        assert 0 <= idx < count
        sample(c, rom, published[rom.name], output, args.edition, idx, args.roll, args.surf)


if __name__ == "__main__":
    main()
