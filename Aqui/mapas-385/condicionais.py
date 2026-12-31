"""Retestar as portas bloqueadas da rodada geral com pré-requisitos locais."""

import ctypes
import json
import sys
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

from portas_atuais import ROOT, Cart, FireRun, audit

# portas_atuais disponibiliza os roteiros originais da IA 4.
from condicoes import CASES

# Condições registradas em ia6-kanto/interiores/matriz.tsv.
EXTRA = {
    "MAP_LITTLEROOT_TOWN_PROFESSOR_BIRCHS_LAB": [(0x40D3, 2)],
    "MAP_ROUTE110_TRICK_HOUSE_PUZZLE1": [(0x4044, 0), (0x40A7, 1)],
    "MAP_SS_TIDAL_CORRIDOR": [(0x40D4, 1)],
    "MAP_SS_TIDAL_LOWER_DECK": [(0x40D4, 1)],
    "MAP_SS_TIDAL_ROOMS": [(0x40D4, 1)],
}


def prepare(core, name):
    save = core.read32(0x030052CC)

    def var(number, value):
        core.write16(save + 0x2198 + 2 * (number - 0x4000), value)

    if name in EXTRA:
        for n, v in EXTRA[name]:
            var(n, v)
        return ", ".join(f"{n:#x} = {v}" for n, v in EXTRA[name])
    if "GYM" in name:
        # Reproduz prepare(1, 1) de gen1-4-eventos-obrigatorios/provar.py.
        for base in (0x1040, 0xB5D, 0x1AB0):
            for flag in range(base, base + 8):
                p = save + 0x1E30 + flag // 8
                core.write8(p, core.read8(p) & ~(1 << (flag % 8)))
        first = save + 0x1E30 + 0x1040 // 8
        core.write8(first, core.read8(first) | 1)
        core.write16(core.read32(0x030052D0) + 0x9A, 0x6D40)
        var(0x40FF, 1)
        var(0x40FE, 0)
        var(0x40E5, 0)
        return "uma insígnia e Eren vencido na Rota 4"
    if name not in CASES:
        return "partida de Littleroot"
    kind, number, value = CASES[name]
    if kind == "flag":
        p = save + 0x1E30 + number // 8
        core.write8(p, core.read8(p) | (1 << (number % 8)))
    else:
        var(number, value)
    return f"{kind} {number:#x} = {value}"


def run(lib, ed, dest):
    core = ctypes.CDLL(str(lib.resolve()))
    core.image.restype = ctypes.c_void_p
    core.read32.restype = ctypes.c_uint32
    rom = ROOT / f"roms/Pokemon-Journey-Gen1-4-{ed}.gba"
    seed = ROOT / f"Aqui/provas-ia2-gen1-4/24-insignias/{ed.lower()}-24-insignias.sav"
    data = rom.read_bytes()
    cart = Cart(data)
    base = json.loads((dest / f"portas-{ed}.json").read_text())
    assert base["rom"] == sha256(data).hexdigest() and base["edicao"] == ed
    assert base["bateria"] == sha256(seed.read_bytes()).hexdigest()
    other = ROOT / f"Aqui/provas-ia2-gen1-4/Littleroot-{ed}.sav"
    results = []
    for record in base["resultados"]:
        name = record["map_id"]
        if record["status"] != "pendente_de_percurso" and "GYM" not in name:
            continue
        group, number = record["indices"]
        initial = seed if name in CASES or ("GYM" in name and name != "MAP_RUSTBORO_CITY_GYM") else other
        with TemporaryDirectory() as folder:
            game = FireRun(core, rom, initial, Path(folder), 0x081A7A31)
            try:
                condition = prepare(core, name)
                row = dict(map_id=name, group=group, number=number)
                result = audit(game, cart, initial, row)
                results.append(dict(result, condicao=condition, partida=initial.name))
                print(ed, name, result["status"], flush=True)
            finally:
                core.stop()
    (dest / f"condicoes-{ed}.json").write_text(
        json.dumps(dict(base, resultados=results, littleroot=sha256(other.read_bytes()).hexdigest()))
        + "\n"
    )


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Ative as verificações de campo")
    run(Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3]))
