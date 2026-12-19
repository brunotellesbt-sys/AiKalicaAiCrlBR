"""Entrega em casa e tela Fire Emerald para as duas campanhas após o #293."""

import json
import sys
from pathlib import Path
from struct import unpack_from

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "tools/hoenn"))
from build_gen1_4_good_rod import (
    EventScripts,
    RESULT,
    FAMILY_HOME,
    FAMILY_HOMES,
    map_header,
    pointer,
    address,
    half,
    sha,
    bps,
    apply,
)

TITLE = 0x472800

PARENT = HERE.parent / "gen1-4-portos-vara/manifest.json"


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

    # Fim da visita do professor. Restaurar o fade e a saída da cena sem
    # chamar nenhum doador, mesmo nas casas com pai cadastrado originalmente.
    change(0x3E887A, bytes.fromhex("05 5a f0 46 08"), bytes.fromhex("28 10 00 97 00"))
    change(0x46F05F, b"\x04" + address(0x46F137), bytes(5))

    # Mantém a ordem dos HMs de cada membro da família e o bloqueio da
    # vara antes do inicial. O retorno de JourneyFamilyInfo identifica o pai
    # cadastrado (2), a mãe (1) ou um irmão. Só Littleroot não tem o pai.
    s = EventScripts(0x46F100)
    s.raw("6a 5a 25 7f 02")
    s.eq(RESULT, 2, "dad")
    s.eq(RESULT, 1, "mom")
    s.jump("05", 0x3E8706)
    s.label("dad")
    s.jump("04", 0x4EA03E)
    s.jump("05", "resume")
    s.label("mom")
    s.eq(FAMILY_HOME, 17, "littleroot")
    s.jump("05", 0x3E8706)
    s.label("littleroot")
    s.jump("04", 0x46F202)
    s.label("resume")
    s.raw("25 7f 02")
    s.jump("05", 0x3E8706)

    # Em Pallet o pai também está na sala. No laboratório só há uma dica.
    s.label("oak")
    s.jump("04", 0x4EA000)
    s.eq(RESULT, 1, "end")
    s.message("hint")
    s.label("end")
    s.raw("03")
    s.text("hint", "Go see your dad at home.\nHe has a gift for you.")
    change(0x46F09D, b"\x04" + address(0x46F0AE), b"\x04" + address(s.labels["oak"]))
    change(0x46F100, source[0x46F100:0x46F202], s.resolve().ljust(0x102, b"\0"))

    # Os outros pais foram incluídos nos eventos do mapa e não constam
    # na contagem de parentes da tabela de HMs. Pallet já verifica a origem.
    change(0x4EA0AC, b"\x05" + address(0x4EA0B1), b"\x04" + address(0x4EA03E))
    guards = EventScripts(0x472600)
    for home, slot in extra_fathers(source):
        dest = guards.start + len(guards.data)
        guards.eq(FAMILY_HOME, home, 0x4EA0AA)
        guards.jump("05", 0x4EA0E7)
        change(slot, address(0x4EA0AA), address(dest))
    change(guards.start, bytes(len(guards.data)), guards.resolve())

    # Norman não entrega presentes da casa durante a visita ao ginásio.
    change(0x4EA117, b"\x04" + address(0x4EA0F4), b"\x05" + address(0x4EA11C))
    change(0x4EA123, b"\x04" + address(0x4EA0F4), b"\x05" + address(0x4EA128))

    # Usar uma abertura, inclusive ao voltar do menu. A rotina de entrada
    # nativa continua responsável por A, START e os atalhos de manutenção.
    change(0x225B4A, half(0xD10A), half(0x46C0))
    change(0x225DEC, address(0x22534D), address(TITLE + 1))
    change(0x225398, half(0xD156), half(0x46C0))  # SELECT sozinho não troca de jogo
    change(0x2253E4, half(0x2100), half(0xE01F))  # não rolar o fundo de Emerald
    payload = (HERE / "titulo.bin").read_bytes()
    if not 0 < len(payload) <= 0x47BAAC - TITLE:
        raise ValueError("Verificar reserva do título")
    change(TITLE, bytes(len(payload)), payload)
    return bytes(out)


def extra_fathers(rom):
    for home in range(2, 32):
        _, room, _, _, people, second, third = unpack_from("<4H3Bx", rom, FAMILY_HOMES + 12 * (home - 1))
        if home == 17 or 2 in (second, third):
            continue
        events = pointer(rom, map_header(rom, room) + 4)
        objects = pointer(rom, events + 4)
        obj = objects + 24 * (rom[events] - 1)
        if rom[events] != people + 3 or unpack_from("<H", rom, obj + 1)[0] != (
            0x104 if home < 17 else 0x13
        ):
            raise ValueError(f"Conferir pai na casa {home}")
        yield home, obj + 16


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
