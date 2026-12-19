"""Petalburg e Lilycove sobre o par Gen 1–4 sem ledges."""

from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from struct import pack, pack_into
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASE = HERE.parent / "gen1-4-fire-emerald"
common = HERE.parent / "gen1-4-sem-bases"
patches = run_path(str(common / "montar.py"))
text = run_path(str(common / "conteudo.py"))
put, ref = text["put"], text["ref"]
CODE = 0x4EAC00


def install(data, edition):
    return patches["transform"](data, edition, False, HERE)


def parent(data, edition):
    return patches["transform"](data, edition, True, HERE)


def encode(line):
    chars = {":": 0xF0, ",": 0xB8, "~": 0xFB, **{str(i): 0xA1 + i for i in range(10)}}
    return (
        b"".join(
            bytes([chars[c]]) if c in chars else text["encode"](c)[:-1] for c in line
        )
        + b"\xff"
    )


def assemble():
    with TemporaryDirectory() as tmp:
        obj = Path(tmp) / "wally.o"
        out = obj.with_suffix(".bin")
        subprocess.run(["arm-none-eabi-as", HERE / "wally.s", "-o", obj], check=True)
        subprocess.run(
            ["arm-none-eabi-objcopy", "-O", "binary", "-j", ".text", obj, out],
            check=True,
        )
        return out.read_bytes()


def encounters(buf, code):
    if len(code) > 0x400 or any(buf[CODE : CODE + len(code)]):
        raise ValueError("Reserva de equipes ocupada")
    buf[CODE : CODE + len(code)] = code
    for site in (0x170C30, 0x170BEE, 0x170D06, 0x170FB8):
        target = CODE if site == 0x170C30 else CODE + 0x80
        buf[site : site + 4] = patches["call"](target, site)

    buf[0x1C931C:0x1C9320] = patches["call"](CODE + 0x180, 0x1C931C)
    # A edição 1–4 não usa o segundo registro de líder de Lilycove.
    # Manter os limites de nível originais e o gerador nativo de golpes.
    for number, kind, party in ((1761, 0x20, 0x527314), (1768, 0x32, 0x526D2C)):
        trainer = 0x4DBC78 + (1903 + number) * 52
        if (
            buf[trainer + 8 : trainer + 12] != ref(party)
            or sum(
                buf[i : i + 4] == ref(party)
                for i in range(0x4DBC80, 0x4DBC80 + 3806 * 52, 52)
            )
            != 1
        ):
            raise ValueError("Equipe compartilhada")
        pack_into("<BBHH", buf, trainer + 28, kind, 0, 6 << 3, 7)
        put(buf, trainer + 34, trainer + 46, encode("WALLY"))

    # VAR_OBJ_GFX_ID_0 é carregada tanto na entrada quanto na conversa.
    buf[0x1749F2:0x1749FA] = bytes.fromhex("87 21 c0 46 c0 46 c0 46")
    put(buf, 0x4F3E48, 0x4F3E5A, encode("WALLY  LILYCOVE"))

    # Preservar a chegada de Wally pelas quatro direções. Trainerbattle
    # continua somente após a vitória. Uma derrota deixa o desafio aberto.
    start = 0x2BE856
    battle = bytearray(buf[0x3F3717:0x3F3745])
    win = start + len(battle)
    pack_into("<H", battle, 3, 1768)
    battle[5:17] = ref(0x2BF705) + ref(0x2BF764) + ref(win)
    battle[42:46] = ref(win)
    # Esconder o ator na cidade e pular o estado 2 (captura).
    # Reentrar no ginásio em 4,108 para a despedida.
    after = bytes.fromhex("""
        53 0a 00 29 d8 02 29 79 03 25 d6 00
        29 d6 02 2a 62 03 16 57 40 03 00
        16 85 40 01 00 39 08 01 ff 04 00 6c 00 27 6b 02
    """)
    put(buf, start, 0x2BE9A9, battle + after)
    # Em vez de repetir a flag da cidade, remover o ator do ginásio.
    assert buf[0x2BE726:0x2BE729] == bytes.fromhex("29 d6 02")
    buf[0x2BE726:0x2BE729] = bytes.fromhex("29 62 03")
    put(buf, 0x2BF705, 0x2BF986)
    put(
        buf,
        0x2BF705,
        0x2BF764,
        encode("WALLY: I train with my team/every day. Can we battle?"),
    )
    put(buf, 0x2BF764, 0x2BF82C, encode("I still have a lot to learn!"))


def dialogue(buf, symbols):
    def write(a, data):
        put(buf, a, a + symbols[a][1], data)

    for a, msg in {
        0x3F3810: "WALLY: Welcome to LILYCOVE!/Meet my FAIRY team!",
        0x3F3849: "You earned my respect/and the CHARM BADGE!",
        0x412B96: "WALLY GYM",
        0x2BF5F6: "NORMAN: Welcome to PETALBURG GYM!~A visiting TRAINER is looking/for a sparring partner.",
        0x2BF986: "NORMAN: Good match!",
        0x2BF9A0: "WALLY: Thanks for the battle!~My team and I will keep training/at my GYM in LILYCOVE CITY.",
        0x2BFA94: "NORMAN: My doors are open./You can challenge me now!",
        0x2BFACE: "NORMAN: Travel at your own pace./Choose any GYM in HOENN.",
        0x2BFBC8: "NORMAN: You won in RUSTBORO!/Keep training with your team.",
        0x2BFCA1: "NORMAN: Your BADGES tell me/how far you have come.",
        0x2BFCFF: "NORMAN: You are ready to battle./Show me what you have learned!",
        0x2BFF60: "NORMAN: Losing a GYM battle/is never easy.~As your father, I am proud/of how far you have come.",
        0x2B1781: "MOM: Look! PETALBURG GYM!/Is NORMAN on TV?",
        0x2B17B6: "MOM: Oh, we missed NORMAN!/Too bad.",
        0x2B1938: "MOM: You won a BADGE from NORMAN?~I have a gift for you, too!",
        0x2B1D7E: "MOM: NORMAN is always so busy./I wish he could stay longer.",
        0x3BFEAE: "NORMAN: I just received a rare/BERRY. Please take it!",
        0x3CE9BE: "NORMAN: Four GYM BADGES already!/I look forward to our battle.",
        0x3CECCF: "NORMAN: Amazing!/How high will you soar?",
        0x3E8931: "NORMAN: Take this gift/with you!",
    }.items():
        write(a, encode(msg))
    write(0x2BFDC7, b"\xfd\x01" + encode(" got the BALANCE BADGE/from NORMAN!"))
    # Manter os controles de linha, as variáveis e o texto original ao
    # redor das falas de Norman. Abreviar só onde o nome exige mais espaço.
    for a, old, new in (
        (0x2A5C84, "Oh, ", ""),
        (0x2A5DB1, "DAD ", ""),
        (0x2B160B, "new ", ""),
        (0x2B17FA, "Oh, yes./", ""),
        (0x2B1BD3, "Oh, yes, ", ""),
        (0x2B1CC3, "Hm, a", "A"),
        (0x2BFDEF, "all your", "your"),
        (0x2BFEB9, "It might be able to", "It can"),
        (0x2C007C, "you should go visit", "please visit"),
        (0x2C0128, "honestly ", ""),
        (0x2C1107, "a feeling that", "a feeling"),
        (0x2C125C, ", actually", ""),
        (0x2C12AF, "a feeling that", "a feeling"),
        (0x3CE88A, "that goes by the odd name", "who goes by the name"),
        (0x3CE906, "very ", ""),
        (0x3CEA54, "every so often", "often"),
        (0x3CEAEA, "Oh, ", ""),
        (0x3CEB78, "right ", ""),
        (0x3CEBDA, "Okay!/", ""),
        (0x3CEC40, "This time, ", ""),
    ):
        raw = bytes(buf[a : a + symbols[a][1]])
        assert encode(old)[:-1] in raw
        raw = raw.replace(encode(old)[:-1], encode(new)[:-1], 1)
        write(a, raw.replace(encode("DAD")[:-1], encode("NORMAN")[:-1]))
    put(buf, 0x2BF82C, 0x2BF83C, encode("NORMAN"))
    buf[0x1076D24:0x1076D28] = ref(0x2BF82C)
    assert buf[0x23C6D8:0x23C6DC] == ref(0x10964B4)
    buf[0x23C6D8:0x23C6DC] = ref(0x2BF82C)
    write(0x10980B8, encode("NORMAN: This is not the time/to use that!"))


def build(base, output):
    sys.path.insert(0, str(ROOT / "tools/porymap"))
    from aplicar_edicoes import patch
    import migrar
    from campanha import Campaign

    museum = run_path(str(HERE / "museu.py"))
    coast = run_path(str(HERE / "orlas.py"))
    script = run_path(str(HERE / "oficina.py"))
    source = migrar.pair(base)
    metadata = json.loads((BASE / "manifest.json").read_bytes())
    code, symbols = assemble(), text["index"]()
    staged = {}
    for ed, rom in source.items():
        if sha256(rom).hexdigest() != metadata[ed]["rom_sha256"]:
            raise ValueError("Usar o par de gen1-4-fire-emerald")
        buf = bytearray(rom)
        encounters(buf, code)
        dialogue(buf, symbols)
        coast["prepare"](buf, Campaign(rom))
        staged[ed] = museum["prepare"](buf, encode)
    with TemporaryDirectory() as tmp:
        original, editor, rebuilt = (
            Path(tmp) / n for n in ("origem", "porymap", "final")
        )
        migrar.export(original, source)
        migrar.export(editor, staged)
        grids = script["apply"](editor, Campaign(staged["Normal"]))
        final = {ed: patch(rom, editor, grids) for ed, rom in staged.items()}
        migrar.export(rebuilt, final)
        for name in grids:
            if (editor / name).read_bytes() != (rebuilt / name).read_bytes():
                raise ValueError(name)
        before, after = migrar.files(original), migrar.files(rebuilt)
        changes = before.keys() ^ after.keys() | {
            k
            for k in before.keys() & after.keys()
            if before[k].read_bytes() != after[k].read_bytes()
        }
        migrar.save_pair(output, source, final, changes, rebuilt)


if __name__ == "__main__":
    build(*map(Path, sys.argv[1:]))
