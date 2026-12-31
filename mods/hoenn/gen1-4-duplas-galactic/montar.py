"""Resultado das duas batalhas em parceria na prisão da Galactic."""
from hashlib import sha256
from pathlib import Path
from runpy import run_path
from struct import pack
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASE = HERE.parent / "gen1-4-vistas-376/manifest.json"
transform = run_path(str(HERE.parent / "gen1-4-sem-bases/montar.py"))["transform"]

# Offsets nas duas ROMs. O script da entrada já faz o fade, volta à
# soleira da prisão e reconstrói os personagens conforme VAR_0x40FE.
CHECKS = (0x3EDDF6, 0x3EDE65)
ENTRY = 0x3EDBF5
RESULT = 0x10D8A0
READ = bytes.fromhex("26 0d 80 b7 00")  # specialvar VAR_RESULT, GetBattleOutcome
WON = bytes.fromhex("21 0d 80 01 00")   # compare VAR_RESULT, B_OUTCOME_WON
CHECK = READ + WON + b"\x03"            # return
RESTORE = bytes.fromhex("25 00 00")     # special HealPlayerParty


def install(data, edition):
    return transform(data, edition, False, HERE)


def parent(data, edition):
    return transform(data, edition, True, HERE)


def ptr(offset):
    return pack("<I", 0x08000000 + offset)


def patch(data):
    # O #380 preservou o retorno de AttemptPlaceDecoration e alocou 544
    # bytes após ele. Só usar a cauda inativa que segue a mochila realocada.
    if sha256(data[0x10D67C:RESULT]).hexdigest() != "3e982106ffd3ce7dc05dcdc7ef6ee831f7cd8a4ff2d65f3b96a927ec3b013848":
        raise ValueError("Reserva da mochila divergente")
    if data[0x10D67C:0x10D680] != bytes.fromhex("00 20 70 47") or any(data[RESULT:RESULT+32]):
        raise ValueError("Área de script indisponível")
    if data[ENTRY:ENTRY+13] != bytes.fromhex("97 01 39 53 15 ff 0f 00 22 00 27 6b 02"):
        raise ValueError("Entrada da prisão divergente")
    if not data.startswith(READ + WON, 0x3EDEC5):
        raise ValueError("GetBattleOutcome de Giratina divergente")
    out = bytearray(data)
    script = CHECK + RESTORE + b"\x05" + ptr(ENTRY)
    out[RESULT:RESULT+len(script)] = script
    # call seguido de goto_if_ne. Na vitória o ponteiro prossegue para o
    # setvar original. A derrota nunca escreve a fase nem remove um rival.
    new = b"\x04" + ptr(RESULT) + b"\x06\x05" + ptr(RESULT + len(CHECK))
    old = WON + b"\x06\x05" + ptr(0x3EDC0A)
    for stage, addr in enumerate(CHECKS, 1):
        if not data.startswith(bytes.fromhex("25 29 00") + old + bytes.fromhex("16 fe 40") + pack("<H", stage), addr-3):
            raise ValueError(f"Final inesperado da dupla {stage}")
        out[addr:addr+len(old)] = new
    # visibilidade.s, dentro de JourneyGalacticObjectVisible. removeobject
    # só atua em personagens já carregados, antes de a câmera sair da entrada.
    for addr, previous, current in (
        (0x175246, "43 46 06 2b ec d8 3b 78 06 2b 23 d0 42 46 01 2a d6 d8 07 2b d4 d1 e3 e7",
                   "43 46 06 2b ec d8 3c 21 02 2b 03 d2 a4 21 01 2b 00 d0 c0 21 3a 78 1d e0"),
        (0x17529A, "43 46 00 2b b2 d1 c1 e7", "d1 40 c9 07 c2 d4 b1 e7"),
    ):
        if not data.startswith(bytes.fromhex(previous), addr):
            raise ValueError("Visibilidade na prisão divergente")
        out[addr:addr + len(bytes.fromhex(previous))] = bytes.fromhex(current)
    return bytes(out)


if __name__ == "__main__":
    build = run_path(str(ROOT / "tools/hoenn/build_gen1_4_reversible.py"))["build_pair"]
    build(Path(sys.argv[1]), Path(sys.argv[2]), BASE, patch, {})
