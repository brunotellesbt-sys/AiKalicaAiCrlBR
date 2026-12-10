"""Open the eight encounters affected by the proposed moves, before and after the regional gate."""

import argparse
import ctypes
import hashlib
import json
import tempfile
from pathlib import Path

from percursos import BASE, ROOT, Cartridge, Run, place, read_symbols, rows

PRIORITIES = {150, 151, 385, 386, 485, 488, 491, 492}
BATTLE = 0x080853FD
FIELD = 0x081A7A31


def check(core, cart, rom, save, folder, room, eligible):
    run = Run(core, rom, save, folder, field_callback=FIELD)
    try:
        regional = [sum(run.flag(start + i) for i in range(8)) for start in (0xB5D, 0x1AB0)]
        assert regional == ([8, 8] if eligible else [7, 8])
        map_id = cart.map_ids[cart.symbols[room["room"]]]
        x, y = room["position"]
        place(run, map_id, (x, y + 1))
        run.press(64, 2, 13)
        run.press(1, wait=67)
        assert not run.unlocked()
        if not eligible:
            start = cart.symbols["JourneySanctuary_LockedText"] - BASE
            text = cart.rom[start : cart.rom.index(b"\xff", start) + 1]
            assert bytes(core.read8(0x0203AEC0 + i) for i in range(len(text))) == text
            run.press(1, wait=80)
            assert run.unlocked() and core.read16(0x02001506) == 0
            return dict(hoenn=regional[0], kanto=regional[1], resultado="mensagem de bloqueio")
        for _ in range(15):
            if core.read32(0x030067D8) == BATTLE:
                break
            run.press(1, wait=60)
        assert core.read32(0x030067D8) == BATTLE
        # First wild opponent in gParties[B_TRAINER_1], growth block selected by personality.
        opponent = 0x020365CC + 6 * 100
        pid = core.read32(opponent) & 0xFFFFFFFF
        growth = core.read8(0x08AAEE30 + pid % 24)
        species = (core.read32(opponent + 32 + 12 * growth) ^ pid ^ core.read32(opponent + 4)) & 0x7FF
        off = cart.symbols[room["script"]] - BASE
        expected = int.from_bytes(cart.rom[off + 5 : off + 7], "little")
        assert species == expected, (room["room"], species, expected)
        return dict(
            hoenn=regional[0], kanto=regional[1], resultado="batalha iniciada", especie_interna=species
        )
    finally:
        core.stop()


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("edition", choices=["Normal", "Hard"])
    for name in ("rom", "symbols", "library", "output"):
        p.add_argument(name, type=Path)
    a = p.parse_args()
    core = ctypes.CDLL(str(a.library.resolve()))
    cart = Cartridge(a.rom, a.edition, read_symbols(a.symbols))
    cases = []
    saves = [
        ROOT / f"Aqui/provas-ia2-gen1-4/24-insignias/{a.edition.lower()}-{stage}.sav"
        for stage in ("23-norman", "24-insignias")
    ]
    with tempfile.TemporaryDirectory() as temp:
        for room in rows():
            if room["national_dex"] in PRIORITIES:
                print(a.edition, room["national_dex"], flush=True)
                before, after = [
                    check(core, cart, a.rom, save, Path(temp), room, bool(i))
                    for i, save in enumerate(saves)
                ]
                cases.append(dict(dex=room["national_dex"], antes=before, depois=after))
    data = dict(
        edicao=a.edition,
        rom_sha256=hashlib.sha256(cart.rom).hexdigest(),
        saves={p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in saves},
        casos=cases,
    )
    a.output.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")
