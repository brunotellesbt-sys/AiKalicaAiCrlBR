"""Recuperar a identidade do rival, substituir a chamada e respeitar as vitórias antigas."""
from pathlib import Path
from struct import unpack_from
from subprocess import check_output, run
from tempfile import TemporaryDirectory

from build_gen1_4_good_rod import EventScripts, RESULT, address, half, pointer, map_header
from build_gen1_4_third_rival import SITES, BASE, GCC_FLAGS
from build_gen1_4_third_rival_gates import thumb_bl

START, END = 0x4EB600, 0x4EC138  # O próprio bloco de quatro atendentes do #243.
INFO, BATTLE = 0x4E813D, 0x4E828D
NAMES = ("VERMILION", "SLATEPORT", "ONE ISLAND", "LAVENDER PORT")
HINTS = ("West side of the pier exit.", "City exit of the terminal.",
         "End of the TREASURE BEACH\nwalkway.", " shipyard,\nby the terminal entrance.")


def compile_rival():
    with TemporaryDirectory() as tmp:
        elf, binary = Path(tmp)/"rival.elf", Path(tmp)/"rival.bin"
        run(["arm-none-eabi-gcc", *GCC_FLAGS, "-Os", "-Wl,--build-id=none", "-Wl,-e,gate",
             f"-Wl,-Ttext={BASE + START:#x}", Path(__file__).with_name("rival.c"), "-o", elf], check=True)
        run(["arm-none-eabi-objcopy", "-O", "binary", "-j", ".text", "-j", ".rodata", elf, binary],
            check=True)
        symbols = {}
        for line in check_output(["arm-none-eabi-nm", elf], text=True).splitlines():
            value, kind, name = line.split()
            if kind == "T":
                symbols[name] = int(value, 16) - BASE
        return binary.read_bytes(), symbols


def scripts(start, check, locals_):
    s = EventScripts(start)
    s.label("gym")
    s.raw("69")
    for i in range(4):
        s.eq(RESULT, i+1, f"dest{i}")
    s.jump("05", "free")
    for i in range(4):
        s.label(f"dest{i}")
        s.message("badge")
        s.message(f"port{i}")
        s.message(f"spot{i}")
        s.jump("05", "free")
    s.label("free")
    s.raw("6b 02")
    for i, local in enumerate(locals_):
        s.label(f"meet{i}")
        s.raw("6a 5a")
        s.jump("23", check | 1)
        s.eq(RESULT, 0, "end")
        s.jump("23", INFO)  # Nome do rival selecionado pelo jogo.
        s.eq(RESULT, 5, "end")
        s.eq(RESULT, 4, "end")
        s.jump("0f 00", f"ask{i}")
        s.raw("09 05 68")
        s.eq(RESULT, 0, "later")
        s.jump("23", BATTLE)
        s.eq(RESULT, 0, "later")
        s.raw("27")
        s.eq(RESULT, 5, "later")
        s.eq(RESULT, 4, f"last{i}")
        s.message("win")
        s.jump("05", f"leave{i}")
        s.label(f"last{i}")
        s.message("done")
        s.label(f"leave{i}")
        s.raw(b"\x53" + half(local))
        s.jump("05", "end")
    s.label("later")
    s.message("stay")
    s.label("end")
    s.raw("11 ff a8 b4 03 02 6c 02")
    s.text("badge", "Beat your rival before\nyour next BADGE.")
    s.text("win", "You got me this time!\nKeep earning those BADGES!")
    s.text("done", "Four matches, four wins!\nSee you at the tournament!")
    s.text("stay", "Take your time.\nI will wait right here.")
    for i, name in enumerate(NAMES):
        s.text(f"port{i}", "WORLD PORTS\n" + name)
        if i == 3:
            s.label("spot3")
            s.raw("cc c9 cf ce bf 00 a2 a3")  # ROUTE 12
            s.text("shipyard", HINTS[i])
        else:
            s.text(f"spot{i}", HINTS[i])
        s.label(f"ask{i}")
        s.raw("fd 02 fe")
        s.text(f"question{i}", ("Ready for our first match?", "Ready for a rematch?",
                                "Want to see my new team?", "One last match. Ready?")[i])
    return s


def patch_rival(buf, compiled):
    code, symbols = compiled
    entries, locals_ = [], []
    for _, mid, xy, _, _ in SITES:
        events = pointer(buf, map_header(buf, mid)+4)
        first = pointer(buf, events+4)
        obj, = (p for p in range(first, first+buf[events]*24, 24) if buf[p+1:p+3] == half(0x3efd))
        entry = pointer(buf, obj+16)
        assert unpack_from("<hh", buf, obj+4) == xy
        assert buf[entry] == 5 and START <= pointer(buf, entry+1) < END
        entries.append(entry)
        locals_.append(buf[obj])
    s = scripts(START+len(code), symbols["check"], locals_)
    data = code + s.resolve()
    if len(data) > END-START:
        raise ValueError("O código excede o bloco dos atendentes")
    buf[START:END] = data.ljust(END-START, b"\0")
    for i, entry in enumerate(entries):
        buf[entry+1:entry+5] = address(s.labels[f"meet{i}"])
    # Manter os ponteiros dos saves e o leitor nativo do gráfico do rival.
    assert buf[0x4E8454:0x4E8458] == thumb_bl(0x4E8454, START)
    buf[0x4E8454:0x4E8458] = thumb_bl(0x4E8454, 0x4E8468)
    # Gate recebe a linha do ginásio tanto na porta como na escada e no líder.
    assert buf[0x4EB02C:0x4EB034] == address(0x4EB3DC) + bytes.fromhex("f8b50600")
    buf[0x4EB02C:0x4EB038] = address(s.labels["gym"]) + bytes.fromhex("004b1847") + address(symbols["gate"] | 1)
    # Consultar a condição antes de criar o objeto, inclusive ao rolar a câmera.
    for site in (0x12A0AC, 0x12781E):
        assert buf[site:site+6] == b"\x18\x88" + thumb_bl(site+2, 0x11EA68)
        buf[site:site+6] = b"\x18\x00" + thumb_bl(site+2, symbols["hidden"])
