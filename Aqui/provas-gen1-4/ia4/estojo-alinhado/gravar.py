"""Captura o cartão a partir da bateria da foto 11, sem caminhar pelo mapa."""

import argparse
import ctypes
import json
from hashlib import sha256
from pathlib import Path
from runpy import run_path
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]

PACK = run_path(str(ROOT / "mods/hoenn/gen1-4-estojo/montar.py"))
PAGES = ("hoenn", "kanto", "extras")
FULL = (255, 255, 255)
CASES = {"completo": FULL, "parcial": (129, 72, 2), "vazio": (0, 0, 0)}
STEPS = [(256, 1), (256, 2), (256, 0), (512, 2), (4, 0)]


def origin(run):
    assert run.location() == (87, 3) and run.position() == (22, 52)
    assert run.unlocked()


def menu(run, origin=origin):
    origin(run)
    core = run.c
    run.press(8, wait=100)
    actions = [core.read8(0x0203AEA0 + i) for i in range(core.read8(0x0203AEAE))]
    player = next(
        i
        for i, a in enumerate(actions)
        if core.read32(0x09091950 + 8 * a + 4) == 0x0821E091
    )
    for _ in actions:
        pos = core.read8(0x0203AE9C)
        if pos == player:
            break
        run.press(128 if pos < player else 64, wait=15)
    assert core.read8(0x0203AE9C) == player
    run.press(1, wait=240)
    assert core.read32(0x030067D8) == 0x0822F4B9


def flags(c):
    return (
        [c.read16(0x0855F654 + 2 * i) for i in range(8)],
        list(range(0x1AB0, 0x1AB8)),
        list(range(0x1040, 0x1048)),
    )


def masks(run):
    return tuple(
        sum(int(run.flag(n)) << i for i, n in enumerate(bank)) for bank in flags(run.c)
    )


def prepare(run, expected):
    # Variações sintéticas só na RAM de uma cópia. Nunca fazemos SAVE delas.
    assert masks(run) == FULL
    if expected != FULL:
        for bank, bits in zip(flags(run.c), expected):
            for i, n in enumerate(bank):
                if not bits & (1 << i):
                    addr = run.c.read32(0x030052CC) + 0x1E30 + n // 8
                    run.c.write8(addr, run.c.read8(addr) & ~(1 << (n % 8)))
    assert masks(run) == expected


def visit(run, out, prefix, steps, origin=origin):
    from validar import capture

    before = masks(run)
    menu(run, origin)
    c = run.c
    seen = {}
    report = []
    for key, page in [(0, 0), *steps]:
        if key:
            run.press(key, wait=90)
        card = c.read32(0x0203B9D0)
        assert c.read8(card + 14) == page
        image = capture(c)
        strip = image.crop((16, 111, 224, 149)).tobytes()
        digest = sha256(strip).hexdigest()
        if page not in seen:
            image.save(out / f"{prefix}-{PAGES[page]}.png")
            seen[page] = digest
        assert digest == seen[page]
        report.append([key, page, digest])
    assert len(set(seen.values())) == 3
    run.press(2, wait=150)
    run.press(2, wait=45)
    origin(run)
    assert masks(run) == before
    return report


def recover(data, edition, target):
    """Aceita a edição integrada e os pares históricos a partir de target."""
    layers = run_path(str(ROOT / "tools/hoenn/gen1_4_downloads.py"))["LAYERS"]
    checksum = sha256(data).hexdigest()
    matched = False
    for name in reversed(layers[layers.index(target) :]):
        package = ROOT / "mods/hoenn" / name
        if not matched:
            row = json.loads((package / "manifest.json").read_bytes())[edition]
            matched = checksum == row["rom_sha256"]
            if not matched:
                continue
        if name == target:
            return data
        data = run_path(str(package / "montar.py"))["parent"](data, edition)
    raise ValueError(f"Não foi possível recuperar {target} em {edition}")


def card_pair(data, edition):
    data = recover(data, edition, "gen1-4-estojo")
    return PACK["parent"](data, edition), data


def record(core, folder, out, edition, pages=False):
    sys.path.insert(0, str(HERE.parent / "estojo"))
    from validar import Run

    name = f"Pokemon-Journey-Gen1-4-{edition}.gba"
    current = (folder / name).read_bytes()
    if pages:
        current = recover(current, edition, "gen1-4-paginas-estojo")
        module = run_path(str(ROOT / "mods/hoenn/gen1-4-paginas-estojo/montar.py"))
        old = module["parent"](current, edition)
        # Todas as nove transições, inclusive o retorno por L e Select.
        steps = [
            (key, (i * delta) % 3)
            for key, delta in ((256, 1), (512, -1), (4, 1))
            for i in (1, 2, 3)
        ]
        cases = {**CASES, "nove": (255, 1, 0), "dez": (255, 1, 128)}
    else:
        old, current = card_pair(current, edition)
        steps, cases = STEPS, CASES
    out.mkdir(parents=True, exist_ok=False)
    with ZipFile(HERE.parent / "plantas-235/provas.zip") as evidence:
        original = evidence.read(f"{edition}/lados/foto11.sav")
    result = {
        "edicao": edition,
        "antes": sha256(old).hexdigest(),
        "rom": sha256(current).hexdigest(),
        "foto11": sha256(original).hexdigest(),
        "mascaras": cases,
        "entradas": {},
    }
    with TemporaryDirectory() as temp:
        temp = Path(temp)
        base = temp / "antes.gba"
        base.write_bytes(old)
        rom = temp / name
        rom.write_bytes(current)
        source = temp / "foto11.sav"
        source.write_bytes(original)
        for label, bits in [("antes", FULL), *cases.items()]:
            run = Run(core, base if label == "antes" else rom, source, temp, 0x081A7A31)
            try:
                prepare(run, bits)
                result["entradas"][label] = visit(run, out, label, steps)
                if label == "completo":
                    result["save"] = run.save_continue(out / "cartao.sav")
                    origin(run)
                    assert masks(run) == FULL
                    result["entradas"]["continue"] = visit(run, out, "continue", steps)
            finally:
                core.stop()
    (out / "resultado.json").write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Executar sem -O")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bridge", type=Path)
    parser.add_argument("roms", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument(
        "--paginas",
        action="store_true",
        help="Comparar o cartão com as setas e a versão do #265",
    )
    args = parser.parse_args()
    core = ctypes.CDLL(str(args.bridge.resolve()))
    core.image.restype = ctypes.c_void_p
    for edition in ("Normal", "Hard"):
        record(core, args.roms.resolve(), args.out / edition, edition, args.paginas)
        print(edition, "OK", flush=True)
