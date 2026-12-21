"""Presente no segundo andar do prédio leste de Circuit Town, após o #342."""

from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASE = HERE.parent / "gen1-4-circuit-servicos"
transform = run_path(str(HERE.parent / "gen1-4-sem-bases/montar.py"))["transform"]
ELECTIRIZER = 230
RECEIVED = 0x03D  # FLAG_UNUSED_0x03D, fora das flags temporárias 0x00–0x1F.
ENTRY = 0x154C630
START, LIMIT = 0x154C790, 0x154C900


def install(data, edition):
    return transform(data, edition, False, HERE)


def parent(data, edition):
    return transform(data, edition, True, HERE)


def prepare(data, edition):
    from build_gen1_4_good_rod import EventScripts, RESULT, address, half

    expected = json.loads((BASE / "manifest.json").read_bytes())[edition]["rom_sha256"]
    if sha256(data).hexdigest() != expected:
        raise ValueError(f"Usar a ROM {edition} do #342")
    # Evento 2 em (2,6), mapa 96.106. Manter a entrada, a fala sobre o apagão
    # e o ponteiro publicado no Porymap. Só o corpo da conversa ganha uma chamada.
    original = bytes.fromhex("6a 5a 0f 00") + address(ENTRY + 13) + bytes.fromhex("09 04 68 6c 02")
    if data[ENTRY:ENTRY + 13] != original or data.count(address(ENTRY)) != 1:
        raise ValueError("Conversa ausente ou compartilhada")
    if any(data[START:LIMIT]):
        raise ValueError("Área após os eventos de Circuit Town ocupada")

    s = EventScripts(START)
    s.raw(b"\x2b" + half(RECEIVED))
    s.jump("06 01", "hint")
    s.message(ENTRY + 13)
    s.message("offer")
    # giveitem ELECTIRIZER, 1. STD_OBTAIN_ITEM devolve FALSE sem mostrar mensagem se a bolsa estiver cheia.
    s.raw(b"\x1a" + half(0x8000, ELECTIRIZER) + b"\x1a" + half(0x8001, 1) + b"\x09\x00")
    s.eq(RESULT, 0, "full")
    s.raw(b"\x29" + half(RECEIVED))
    s.label("hint")
    s.message("evolve")
    s.raw("03")
    s.label("full")
    s.message("retry")
    s.raw("03")
    s.text("retry", "Your Bag is full. Come back\nwhen you have room!")
    s.text("offer", "The lights are back on.\nHere, take my spare!")
    encoded = run_path(str(HERE.parent / "gen1-4-rotas-surf/montar.py"))["encoded"]
    s.label("evolve")
    s.raw(encoded("Electabuzz must hold it and|level up to Lv. 30 or higher."))
    code = s.resolve()
    if START + len(code) > LIMIT:
        raise ValueError("Conversa excedeu a reserva")
    result = bytearray(data)
    result[ENTRY + 2:ENTRY + 13] = (b"\x04" + address(START) + b"\x6c\x02").ljust(11, b"\0")
    result[START:START + len(code)] = code
    return bytes(result)


def build(source, output):
    sys.path[:0] = [str(ROOT / "tools" / name) for name in ("porymap", "hoenn")]
    import migrar

    originals = migrar.pair(source)
    final = {ed: prepare(data, ed) for ed, data in originals.items()}
    with TemporaryDirectory() as tmp:
        project = Path(tmp) / "editor"
        migrar.export(project, final)
        migrar.check_archive(project, source / migrar.ARCHIVE.name)
        migrar.save_pair(output, originals, final, set(), project)


if __name__ == "__main__":
    build(*map(Path, sys.argv[1:]))
