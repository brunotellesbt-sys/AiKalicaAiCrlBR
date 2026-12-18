"""Abertura da Gen 1–4 sobre a mata de Celadon (#287)."""

import json
import sys
from pathlib import Path
from struct import pack

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "tools/hoenn"))
from build_gen1_4_good_rod import EventScripts, RESULT, address, half, sha, bps, apply

PARENT = HERE.parent / "gen1-4-mata-celadon/manifest.json"
SPACE = 0x46F000
AVATARS = 0x108AB4C
MENU = 0x1089D2C + 8 * 0xC1
CASE = 0x56EC58
BAG = 0x56E7C8
HANDOUT = 0x4EA03E
OFFER = 0x4EA057
RECEIVE = 0x4EA060


def transform(source, edition, inverse):
    info = json.loads((HERE / "manifest.json").read_bytes())[edition]
    name = edition + ("-volta" if inverse else "")
    patch = (HERE / (name + ".bps")).read_bytes()
    src, dst = ("rom", "parent") if inverse else ("parent", "rom")
    for data, key in [(source, src), (patch, name)]:
        if sha(data) != info[key + "_sha256"]:
            raise ValueError(f"Origem divergente em {edition}, {key}")
    out = apply(patch, source)
    if sha(out) != info[dst + "_sha256"]:
        raise ValueError(f"Resultado divergente em {edition}")
    return out


def install(data, edition):
    return transform(data, edition, False)


def parent(data, edition):
    return transform(data, edition, True)


def prepare(source, ed):
    if sha(source) != json.loads(PARENT.read_bytes())[ed]["rom_sha256"]:
        raise ValueError(f"Confira a base de {ed}")
    out = bytearray(source)

    def change(pos, expected, replacement):
        if len(expected) != len(replacement) or source[pos : pos + len(expected)] != expected:
            raise ValueError(f"Dados inesperados em {pos:#x}")
        out[pos : pos + len(expected)] = replacement

    # O nome e a pergunta BOY/GIRL continuam no discurso do professor.
    # O menu do caminhão recebe dois textos nos buffers STR_VAR_1 e STR_VAR_2.
    s = EventScripts(SPACE)
    s.label("actors")
    s.raw(pack("<IIII", 0x0203B4A8, 0, 0x0203B3A8, 0))
    s.label("select")
    s.raw("a0")  # checkplayergender
    s.eq(RESULT, 1, "girls")
    for gender in (0, 1):
        if gender:
            s.label("girls")
        for index in (0, 1):
            at = AVATARS + (2 * index + gender) * 8
            s.raw(bytes([0x85, index]) + source[at : at + 4])
        if not gender:
            s.jump("05", "show")
    s.label("show")
    s.raw("6f 00 00 c1 01")
    s.eq(RESULT, 0, "kanto")
    s.raw("a0 17 0d 80 02 00")  # Brendan ou May
    s.jump("05", 0x3E94C9)
    s.label("kanto")
    s.raw("a0")  # Red ou Leaf
    s.jump("05", 0x3E94C9)
    change(MENU, address(AVATARS) + half(4, 0), address(SPACE) + half(2, 0))
    change(0x3E94C4, bytes.fromhex("6f 00 00 c1 01"), b"\x05" + address(s.labels["select"]))

    # Oak usa o mesmo descritor de Birch, incluindo a paleta e a animação.
    change(CASE, address(0x56550C), source[BAG : BAG + 4])

    # Depois que o professor sai, o pai oferece a vara sem exigir que o
    # jogador encontre o NPC. A rotina antiga continua disponível para repetir
    # a tentativa e cuida da mochila, PC, flags dos pescadores e bolsa cheia.
    s.label("house")
    s.raw("28 10 00 97 00")  # delay 16, fadescreen FADE_FROM_BLACK
    s.jump("04", HANDOUT)
    s.raw("6b 02")
    change(0x3E887A, bytes.fromhex("28 10 00 97 00"), b"\x05" + address(s.labels["house"]))
    change(OFFER, b"\x0f\x00" + address(0x4EA160), b"\x0f\x00" + address(SPACE + len(s.data)))
    s.raw("be bb be f0 00")  # DAD:
    s.text("gift", "Take this GOOD ROD.\nTry fishing on your journey!")

    # Pallet chega aqui depois de receber o inicial, com ou sem apelido.
    # Restaurar a comparação que escolhe o movimento do rival.
    s.label("pallet")
    s.raw("68")
    s.jump("04", "lab")
    s.raw("21 01 40 00 00")
    s.raw("03")
    change(
        0x3525B4,
        bytes.fromhex("68 21 01 40 00 00"),
        b"\x04" + address(s.labels["pallet"]) + b"\x00",
    )
    # Littleroot conclui a conversa após o resgate de Birch na Rota 101.
    s.label("littleroot")
    s.raw("16 84 40 03 00 68")
    change(0x2B39E3, bytes.fromhex("16 84 40 03 00"), b"\x04" + address(s.labels["littleroot"]))
    s.label("lab")
    s.jump("04", 0x4EA000)
    s.eq(RESULT, 1, "done")
    s.message("parcel")
    s.jump("04", RECEIVE)
    s.label("done")
    s.raw("03")
    s.text("parcel", "DAD sent you a GOOD ROD!\nTake it on your journey.")
    payload = s.resolve()
    if len(payload) > 0x400 or source[RECEIVE : RECEIVE + 5] != bytes.fromhex("1a 00 80 c6 02"):
        raise ValueError("Conferir reserva e entrega")
    change(SPACE, bytes(len(payload)), payload)
    return bytes(out)


def build(base, dest):
    dest.mkdir(exist_ok=True, parents=True)
    meta = {}
    for ed in ("Normal", "Hard"):
        name = f"Pokemon-Journey-Gen1-4-{ed}.gba"
        raw = (base / name).read_bytes()
        data = prepare(raw, ed)
        (dest / name).write_bytes(data)
        row = meta[ed] = dict(parent_sha256=sha(raw), rom_sha256=sha(data))
        for label, src, dst in [(ed, raw, data), (ed + "-volta", data, raw)]:
            delta = bps(src, dst)
            if apply(delta, src) != dst:
                raise ValueError(label)
            (dest / (label + ".bps")).write_bytes(delta)
            row[label + "_sha256"] = sha(delta)
        print(ed, sha(data), flush=True)
    (dest / "manifest.json").write_text(json.dumps(meta, indent=2) + "\n")


if __name__ == "__main__":
    build(*map(Path, sys.argv[1:]))
