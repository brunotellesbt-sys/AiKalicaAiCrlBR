"""Repelentes dos mercados e repetição do mesmo item no campo, sobre o #291."""

import csv
import json
from pathlib import Path
from struct import pack
from subprocess import run
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "tools/hoenn"))
from build_gen1_4_good_rod import EventScripts, RESULT, address, half, sha, bps, apply

PARENT = HERE.parent / "gen1-4-encontros/manifest.json"
PRICES = {114: 400, 115: 700, 116: 900}
BASE = 0x89379C
SPACE = 0x472000
LAST = 0x40DF
STEPS = 0x4021
STOCK = SPACE + 0x100
END = 0x472600


def call(pos, dest):
    offset = dest - pos - 4
    if offset % 2 or not -(1 << 22) <= offset < (1 << 22):
        raise ValueError("Salto Thumb fora do alcance")
    return half(0xF000 | ((offset >> 12) & 2047), 0xF800 | ((offset >> 1) & 2047))


def compile_hook():
    with TemporaryDirectory() as work:
        run(
            [
                "arm-none-eabi-as",
                "-mthumb",
                "--defsym",
                f"ultima={LAST}",
                str(HERE / "lembrar.s"),
                "-o",
                "lembrar.o",
            ],
            cwd=work,
            check=True,
        )
        run(
            ["arm-none-eabi-objcopy", "-j", ".text", "-O", "binary", "lembrar.o", "lembrar.bin"],
            cwd=work,
            check=True,
        )
        return (Path(work) / "lembrar.bin").read_bytes()


def prompt(start):
    s = EventScripts(start)
    # O sinal identifica Lure. Baterias do #291 e anteriores não guardam o tipo.
    s.eq(STEPS, 0, "repel")
    s.jump("05", 0x3BD271)
    s.label("repel")
    for item in PRICES:
        s.eq(LAST, item, "check")
    s.jump("05", 0x3BD271)
    s.label("check")
    s.raw("6a")  # lock
    s.raw(b"\x80\x00" + half(LAST))  # bufferitemname
    s.raw(b"\x47" + half(LAST, 1))  # checkitem, quantidade na bolsa
    s.eq(RESULT, 0, "empty")
    s.jump("0f 00", 0x3BD351)  # {STR_VAR_1}'s effect wore off! / Use another?
    s.raw("09 05")  # MSGBOX_YESNO
    s.eq(RESULT, 1, "yes")
    s.raw(b"\x16" + half(LAST, 0))
    s.jump("05", "end")
    s.label("yes")
    s.raw(b"\x19" + half(0x8004, LAST))
    # O script nativo religa o contador, toca o som e consome uma unidade.
    s.jump("04", 0x3BD2B5)
    s.label("end")
    s.raw("68 6b 02")
    s.label("empty")
    s.raw(b"\x16" + half(LAST, 0))
    s.jump("05", 0x3BD2A3)  # Apenas o aviso de término
    return s.resolve()


def shops():
    with (HERE / "lojas.tsv").open() as source:
        for row in csv.DictReader(source, delimiter="\t"):
            yield int(row["ponteiro"], 16), int(row["estoque"], 16), row["loja"], list(
                map(int, row["itens_originais"].split(","))
            )


def updated(items):
    # Manter a ordem relativa dos demais itens e agrupar os três repelentes.
    result = [i for i in items if i not in PRICES]
    at = next((j for j, i in enumerate(items) if i in PRICES), len(result))
    result[at:at] = PRICES
    return result


def prepare(source, ed, hook):
    if sha(source) != json.loads(PARENT.read_bytes())[ed]["rom_sha256"]:
        raise ValueError(ed)
    out = bytearray(source)

    def change(at, original, replacement):
        if len(original) != len(replacement) or source[at : at + len(original)] != original:
            raise ValueError(hex(at))
        out[at : at + len(original)] = replacement

    if any(source[SPACE:END]):
        raise ValueError("Espaço ocupado")
    for item, price in PRICES.items():
        pos = BASE + 48 * item
        if any(source[pos + 44 : pos + 48]):
            raise ValueError("Regra dinâmica de mercadoria")
        change(pos, pack("<I", price), pack("<I", price // 2))
    stock = bytearray()
    for pos, old, name, items in shops():
        orig = half(*items, 0)
        if source[pos - 1] != 0x86 or source[old : old + len(orig)] != orig:
            raise ValueError(name)
        new = updated(items)
        if new != items:
            while len(stock) % 4:
                stock.append(0)
            change(pos, address(old), address(STOCK + len(stock)))
            stock.extend(half(*new, 0))
    event = prompt(SPACE + 0x40)
    if len(hook) > 64 or len(event) > 0xC0 or len(stock) > END - STOCK:
        raise ValueError("Limite da reserva")
    for pos, body in [(SPACE, hook), (SPACE + 0x40, event), (STOCK, stock)]:
        change(pos, bytes(len(body)), body)
    change(0x16EA4C, call(0x16EA4C, 0x168B48), call(0x16EA4C, SPACE))
    change(0x24C9C4, address(0x3BD271), address(SPACE + 0x40))
    return bytes(out)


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


def build(base, dest):
    dest.mkdir(exist_ok=True, parents=True)
    meta = {}
    hook = compile_hook()
    for ed in ("Normal", "Hard"):
        name = f"Pokemon-Journey-Gen1-4-{ed}.gba"
        raw = (base / name).read_bytes()
        data = prepare(raw, ed, hook)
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
