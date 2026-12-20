"""Entrega em família e dois circuitos independentes de sete batalhas."""

from pathlib import Path
from struct import pack, pack_into, unpack_from
import subprocess, shutil
from tempfile import TemporaryDirectory

from build_gen1_4_good_rod import (
    EventScripts,
    address,
    half,
    pointer,
    map_header,
    RESULT,
)
from build_gen1_4_third_rival import GCC_FLAGS, create_party, encode_name

HERE = Path(__file__).resolve().parent
CODE = 0x519000
SCRIPT = 0x519500
END = 0x51B000
SHOPS = (0x0A01, 0x2906)
# Vendedor e seis ciclistas. As portas e o acesso ao balcão ficam livres.
POSITIONS = (
    ((2, 5), (2, 7), (5, 7), (5, 5), (7, 5), (9, 7), (9, 4)),
    ((9, 3), (3, 6), (3, 8), (5, 5), (7, 4), (7, 7), (9, 7)),
)
TEAMS = (
    ("NILO", (315, 286, 272)),
    ("LIA", (310, 101, 26)),
    ("RAUL", (324, 219, 257)),
    ("BIA", (277, 279, 227)),
    ("CAIO", (344, 28, 330)),
    ("LUZ", (302, 354, 359)),
    ("RYDEL", (291, 306, 350, 376)),
    ("RUI", (20, 22, 85)),
    ("MAYA", (70, 45, 114)),
    ("GIL", (57, 106, 62)),
    ("EVA", (87, 91, 131)),
    ("IVO", (110, 89, 42)),
    ("ANA", (64, 97, 121)),
    ("BENTO", (59, 134, 125, 143)),
)


# Espécies com índices alterados são conferidas contra a tabela da campanha.
def compile_code():
    with TemporaryDirectory() as temp:
        elf = Path(temp) / "ciclo.elf"
        gcc = "arm-none-eabi-gcc"
        linker = Path(shutil.which("arm-none-eabi-ld")).parent
        subprocess.run(
            [
                gcc,
                f"-B{linker}/",
                *GCC_FLAGS,
                "-Os",
                "-Wl,--build-id=none",
                "-Wl,-e,Info",
                f"-Wl,-Ttext={CODE + 0x8000000:#x}",
                str(HERE / "circuito.c"),
                "-o",
                elf,
            ],
            check=True,
        )
        out = elf.with_suffix(".bin")
        subprocess.run(
            [
                "arm-none-eabi-objcopy",
                "-O",
                "binary",
                "-j",
                ".text",
                "-j",
                ".rodata",
                elf,
                out,
            ],
            check=True,
        )
        symbols = {
            n: int(a, 16) - 0x8000000
            for a, t, n in (
                line.split()
                for line in subprocess.check_output(
                    ["arm-none-eabi-nm", elf], text=True
                ).splitlines()
            )
            if t == "T"
        }
        return out.read_bytes(), symbols


class Script(EventScripts):
    def text(self, key, text):
        self.label(key)
        # Conjunto internacional do cartucho.
        chars = dict(
            zip(
                " !?.,:|~éêáçíóúâ",
                [
                    0,
                    0xAB,
                    0xAC,
                    0xAD,
                    0xB8,
                    0xF0,
                    0xFE,
                    0xFB,
                    0x1B,
                    0x1C,
                    0x17,
                    0x19,
                    0x6F,
                    0x23,
                    0x27,
                    0x68,
                ],
                strict=True,
            )
        )
        for start, base, count in [("0", 0xA1, 10), ("A", 0xBB, 26), ("a", 0xD5, 26)]:
            chars.update({chr(ord(start) + i): base + i for i in range(count)})
        self.raw(bytes(chars[x] for x in text) + b"\xff")

    def give(self, item, count):
        self.raw(
            b"\x1a" + half(0x8000, item) + b"\x1a" + half(0x8001, count) + b"\x09\x00"
        )

    def ask(self, text):
        self.jump("0f 00", text)
        self.raw("09 05 68")
        self.eq(RESULT, 0, "bye")


def scripts(s, symbols):
    def call(name):
        s.jump("23", symbols[name] | 1)

    # Só os responsáveis das residências chamam a rotina. A conversa continua
    # nos scripts dos parentes para preservar presentes e HMs de cada origem.
    for person, role in [("dad", "DAD"), ("mom", "MOM")]:
        s.label(person)
        s.raw("2b 56 0b")
        s.jump("06 00", person + "_early")
        s.jump("04", 0x4EA000)  # vara na bolsa, no PC ou flags dos dois pescadores
        s.eq(RESULT, 1, person + "_check")
        s.message(person + "_rod")
        s.give(710, 1)
        s.eq(RESULT, 0, person + "_retry")
        s.raw("29 e3 00 29 73 11")
        s.label(person + "_check")
        s.jump("04", 0x3E8CB6)  # Journey_TravellingBikeOwned, inclui o PC
        s.eq(RESULT, 1, person + "_end")
        s.message(person + "_bike")
        s.give(707, 1)
        s.eq(RESULT, 0, person + "_retry")
        s.raw("16 fb 40 01 00")
        s.label(person + "_end")
        s.raw("03")
        s.label(person + "_retry")
        s.message(person + "_bag")
        s.raw("03")
        s.label(person + "_early")
        s.message(person + "_wait")
        s.raw("03")
        s.text(person + "_wait", role + ": Volte aqui depois de|escolher seu parceiro!")
        s.text(person + "_rod", role + ": Trouxe uma GOOD ROD.|Vamos pescar na volta?")
        s.text(person + "_bike", role + ": Esta MACH BIKE é sua!|Use na Cycling Road.")
        s.text(
            person + "_bag",
            role + ": Libere espaço na bolsa.|Vou guardar seu presente.",
        )
    s.text("farewell", "DAD: Volte para me contar|como foi a viagem!")
    # 0x8008 ainda contém o parentesco no encerramento depois dos HMs.
    s.text("intro", "DAD: Tenho mais uma coisa|para sua viagem.")
    s.label("role")
    s.eq(0x8008, 2, "dad_done")
    s.jump("0f 00", 0x3E89D4)
    s.raw("09 04 6c 02")
    s.label("dad_done")
    s.message("farewell")
    s.raw("6c 02")
    s.label("talk")
    s.raw("6a 5a")
    s.label("status")
    call("Info")
    for i, key in enumerate(
        (
            "locked",
            "complete",
            "reward",
            "to_shop",
            "ask",
            "beaten",
            "waiting",
            "weak",
            "boss",
        )
    ):
        s.eq(RESULT, i, key)
    s.ask("race_text")
    s.jump("05", "race")
    s.label("ask")
    s.ask("invite")
    call("Accept")
    s.jump("05", "status")
    s.label("boss")
    s.ask("boss_text")
    s.label("race")
    call("Race")
    s.eq(RESULT, 0, "weak")
    s.raw("27")
    s.eq(RESULT, 3, "reward")
    s.eq(RESULT, 2, "to_shop")
    s.eq(RESULT, 1, "won")
    s.jump("05", "bye")
    s.label("reward")
    s.message("prize")
    s.give(144, 5)
    s.eq(RESULT, 0, "full")
    call("Paid")
    s.jump("05", "bye")
    for key in (
        "locked",
        "complete",
        "to_shop",
        "beaten",
        "waiting",
        "weak",
        "full",
        "won",
    ):
        s.label(key)
        s.message(key + "_text")
        s.jump("05", "bye")
    s.label("bye")
    s.raw("6c 02")
    for key, line in {
        "locked_text": "Casa dos Ciclistas|Volte com 6 insígnias!",
        "invite": "Vença os seis ciclistas e|depois o vendedor.~O prêmio é de 5 STAR PIECES.|Aceita o desafio?",
        "race_text": "Vamos tirar a prova?|Batalha comigo?",
        "boss_text": "VENDEDOR: Seis vitórias!|Agora é a minha vez. Vamos?",
        "won_text": "Boa corrida! Procure os|outros ciclistas da casa.",
        "beaten_text": "Já perdi para você.|Boa sorte na próxima!",
        "waiting_text": "VENDEDOR: Vença os seis|ciclistas e volte aqui.",
        "to_shop_text": "Você venceu os seis!|Fale com o vendedor.",
        "prize": "VENDEDOR: Você venceu!|Leve estas 5 STAR PIECES.",
        "full_text": "VENDEDOR: Sua bolsa lotou.|Volte para pegar o prêmio.",
        "weak_text": "Recupere seu time antes|de entrar na disputa.",
        "complete_text": "Você venceu o circuito|e já recebeu seu prêmio!",
    }.items():
        s.text(key, line)
    return s.resolve()


def install(data, hard, runtime):
    code, symbols = runtime
    out = bytearray(data)

    def change(p, old, new):
        if len(old) != len(new) or out[p : p + len(old)] != old:
            raise ValueError(f"Base divergente em {p:#x}")
        out[p : p + len(old)] = new

    def blank(pos, blob):
        change(pos, bytes(len(blob)), blob)

    if CODE + len(code) > SCRIPT:
        raise ValueError("Código grande")
    blank(CODE, code)
    change(0x11214C, address(0x4ED3ED), address(symbols["Bank"] | 1))
    s = Script(SCRIPT)
    blob = scripts(s, symbols)
    blank(SCRIPT, blob)
    for at in (0x46F121, 0x4EA0AD):
        change(at, address(0x4EA03E), address(s.labels["dad"]))
    change(0x46F13B, address(0x46F202), address(s.labels["mom"]))
    change(0x4EA0B3, address(0x4EA1C6), address(s.labels["farewell"]))
    change(0x3E879A, address(0x3E8931), address(s.labels["intro"]))
    change(
        0x3E8772,
        b"\x0f\x00" + address(0x3E89D4),
        b"\x05" + address(s.labels["role"]) + b"\0",
    )
    at = SCRIPT + ((len(blob) + 3) & ~3)

    def add(blob):
        nonlocal at
        pos = at
        at += (len(blob) + 3) & ~3
        if at > END:
            raise ValueError("Reserva esgotada")
        blank(pos, blob)
        return pos

    for i, (name, mons) in enumerate(TEAMS):
        boss = i % 7 == 6
        female = i % 7 in (1, 3, 5)
        party = create_party(0, mons, hard)
        for j in range(len(mons)):
            party[36 * j + 26] = 30 + (i % 7) // 2 + j + int(boss) * 2 + int(hard) * 2
        rec = bytearray(52)
        pack_into("<III", rec, 0, 7, 0, 0x8000000 + add(party))
        rec[28] = 40
        rec[29] = int(female) << 5
        pack_into("<HH", rec, 30, (len(mons) << 3), 67 + int(female))
        encoded = encode_name(name)
        rec[34 : 34 + len(encoded)] = encoded
        blank(0x4DBC78 + 52 * ((819, 1660)[i // 7] + i % 7), rec)
    for idx, mid in enumerate(SHOPS):
        header = map_header(data, mid)
        orig = pointer(data, header + 4)
        events = bytearray(data[orig : orig + 20])
        objects = pointer(data, orig + 4)
        rows = bytearray()
        for i, (x, y) in enumerate(POSITIONS[idx]):
            sprite = (
                unpack_from("<H", data, objects + 1)[0] if i == 0 else 56 + (i - 1) % 2
            )
            rows.extend(
                pack(
                    "<BHBhhBBBxHHIHxx",
                    i + 1,
                    sprite,
                    0,
                    x,
                    y,
                    3,
                    8,
                    0,
                    0,
                    0,
                    0x8000000 + s.labels["talk"],
                    0,
                )
            )
        events[0] = 7
        events[4:8] = address(add(rows))
        change(header + 4, address(orig), address(add(events)))
    return bytes(out)
