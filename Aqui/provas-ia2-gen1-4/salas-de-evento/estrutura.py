"""Identifica as duas entradas sem percurso usando os cabeçalhos das ROMs Gen 1–4."""

import argparse
import json
from pathlib import Path
import struct

from jogar import CATEGORIES, expected_rom
from percorrer import World, GROUPS, digest

HALL = (25, 28)
PROTOTYPE = (27, 0)


def audit(rom):
    world = World(rom)

    def pointer(at):
        return struct.unpack_from("<I", rom, at)[0] - 0x08000000

    def header(key):
        g, n = key
        return pointer(pointer(GROUPS + 4 * g) + 4 * n)

    def fixed_access(key):
        _, links, doors, _ = world.data[key]
        incoming_links = sum(
            (g, n) == key for _, edges, _, _ in world.data.values() for _, _, g, n in edges
        )
        incoming_doors = sum(
            (g, n) == key for _, _, warps, _ in world.data.values() for _, _, _, _, n, g in warps
        )
        counts = dict(
            conexoes_recebidas=incoming_links,
            portas_recebidas=incoming_doors,
            conexoes_de_saida=len(links),
            portas_de_saida=len(doors),
        )
        assert not any(counts.values()), (key, counts)
        return counts

    assert len(world.data) == 2047
    hall = header(HALL)
    # All five destinations must share the base hall's event and script pointers.
    # Decode the five setwarp + special DoContestHallWarp + waitstate + return
    # instructions referenced by the five actual category branches.
    destinations = []
    for category, n in CATEGORIES.items():
        target = header((25, n))
        assert rom[target + 4 : target + 12] == rom[hall + 4 : hall + 12]
        instruction = bytes([0x3E, 25, n, 255, 7, 0, 5, 0, 0x25, 0x2E, 1, 0x27, 3])
        assert rom.count(instruction) == 1
        offset = rom.index(instruction)
        destinations.append(dict(categoria=category, grupo_numero=[25, n], script=hex(offset)))
    # Immediately preceding the destinations, each of the five switch cases
    # compares the selector and jumps to its own verified warp handler.
    dispatch = (
        b"".join(
            bytes([0x21, 0, 0x80, i, 0, 6, 1]) + struct.pack("<I", 0x08000000 + int(d["script"], 16))
            for i, d in enumerate(destinations)
        )
        + b"\x03"
    )
    first = int(destinations[0]["script"], 16)
    assert rom[first - len(dispatch) : first] == dispatch
    route = header(PROTOTYPE)
    assert world.grids[PROTOTYPE][:2] == (1, 1) and world.data[PROTOTYPE][3] == 1
    assert rom[pointer(route + 8)] == 0 and rom[pointer(route + 4) : pointer(route + 4) + 4] == bytes(4)
    return dict(
        mapas_lidos=len(world.data),
        MAP_CONTEST_HALL=dict(
            **fixed_access(HALL),
            grupo_numero=list(HALL),
            eventos_compartilhados=hex(pointer(hall + 4)),
            scripts_compartilhados=hex(pointer(hall + 8)),
            destinos_do_balcao=destinations,
        ),
        MAP_ROUTE104_PROTOTYPE=dict(
            **fixed_access(PROTOTYPE),
            grupo_numero=list(PROTOTYPE),
            dimensoes=[1, 1],
            celulas_sem_colisao=1,
            contagens_de_eventos=[0, 0, 0, 0],
            scripts_de_mapa=[],
        ),
    )


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("edition", choices=("Normal", "Hard"))
    p.add_argument("version", choices=("publica", "corrigida"))
    p.add_argument("rom", type=Path)
    p.add_argument("output", type=Path)
    a = p.parse_args()
    rom = a.rom.read_bytes()
    sha = digest(rom)
    assert sha == expected_rom(a.edition, a.version)
    report = dict(edicao=a.edition, versao=a.version, rom_sha256=sha, **audit(rom))
    a.output.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
