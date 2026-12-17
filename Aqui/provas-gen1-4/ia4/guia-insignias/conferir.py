"""Consulta das 24 posições no cartão. Controla o mGBA com a partida parada."""

import ctypes
from hashlib import sha256
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path[:0] = [str(HERE.parent / d) for d in ("estojo-alinhado", "estojo")]
sys.path.insert(0, str(ROOT / "tools/hoenn"))
from gen1_4_downloads import rom_at_layer
from gravar import CASES, FULL, masks, menu, prepare
from validar import Run, capture


def origin(game):
    assert game.location() == (96, 8) and game.position() == (2, 30)
    assert game.unlocked()


def digest(image, box):
    return sha256(image.crop(box).tobytes()).hexdigest()[:16]


def card(game, folder, case):
    core = game.c
    before = masks(game)
    menu(game, origin)
    rows = []
    for page in range(3):
        if page:
            game.press(256 if page == 1 else 4, wait=42)
        address = core.read32(0x0203B9D0)
        assert core.read8(address + 14) == page
        # O relógio pisca e limpa uma linha de fundo em y=111.
        strip = (16, 112, 224, 136)
        frame = capture(core)
        if case == "parcial" and not page:
            frame.save(folder / "entrada.png")
        header = digest(frame, strip)
        slots = {}
        # Volta nos dois sentidos. Ao entrar, esquerda deve começar no oitavo.
        for key, slot in [
            (32, 8),
            *[(16, i) for i in range(1, 9)],
            (16, 1),
            *[(32, i) for i in range(8, 0, -1)],
        ]:
            game.press(key, wait=26)
            assert core.read8(address + 14) == (slot << 2) | page
            frame = capture(core)
            assert digest(frame, strip) == header, (case, page, slot)
            name = digest(frame, (24, 136, 174, 144))
            status = digest(frame, (174, 136, 216, 144))
            if slot in slots:
                assert (name, status) == slots[slot]
            else:
                slots[slot] = (name, status)
                if case in ("parcial", "continue") and slot == (4, 8, 2)[page]:
                    frame.save(folder / f"{case}-{page + 1}.png")
        rows.extend(slots[i] for i in range(1, 9))
    assert len({name for name, _ in rows}) == 24
    # L depois de uma seleção, depois A para o verso e B para fechar.
    game.press(512, wait=42)
    assert core.read8(address + 14) == 1
    game.press(16, wait=26)
    game.press(1, wait=170)
    assert digest(capture(core), strip) != header
    if case == "parcial":
        capture(core).save(folder / "verso.png")
    game.press(2, wait=160)
    game.press(2, wait=50)
    origin(game)
    assert masks(game) == before
    return rows


def record(core, folder, edition):
    folder.mkdir(parents=True, exist_ok=False)
    data = rom_at_layer(ROOT, edition, "gen1-4-guia-insignias")
    seed = HERE.parent / "paginas-estojo/canal" / edition / "canal.sav"
    report = {
        "rom": sha256(data).hexdigest(),
        "origem": sha256(seed.read_bytes()).hexdigest(),
    }
    with TemporaryDirectory() as name:
        tmp = Path(name)
        rom = tmp / "cartao.gba"
        rom.write_bytes(data)
        for case, bits in CASES.items():
            game = Run(core, rom, seed, tmp, 0x081A7A31)
            try:
                prepare(game, bits)
                report[case] = card(game, folder, case)
                if bits == FULL:
                    report["save"] = game.save_continue(folder / "retorno.sav")
                    assert masks(game) == FULL
                    report["continue"] = card(game, folder, "continue")
                    assert report["continue"] == report["completo"]
            finally:
                core.stop()
    for i, (full, empty, mixed) in enumerate(
        zip(report["completo"], report["vazio"], report["parcial"])
    ):
        assert full[0] == empty[0] and full[1] != empty[1]
        assert mixed == (full if CASES["parcial"][i // 8] & (1 << (i % 8)) else empty)
    (folder / "registro.json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Execute sem -O")
    core = ctypes.CDLL(str(Path(sys.argv[1]).resolve()))
    core.image.restype = ctypes.c_void_p
    for edition in ("Normal", "Hard"):
        record(core, Path(sys.argv[2]) / edition, edition)
        print(edition, "OK", flush=True)
