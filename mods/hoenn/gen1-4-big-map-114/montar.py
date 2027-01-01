"""Projeção da saída oeste da Rota 114 sobre o par do #405."""

from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from subprocess import run
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASE = HERE.parent / "gen1-4-canal-unico/manifest.json"
transform = run_path(str(HERE.parent / "gen1-4-sem-bases/montar.py"))["transform"]
call = run_path(str(HERE.parent / "gen1-4-foz/hooks.py"))["call"]
SITE, PREVIOUS = 0x46E010, 0x4EBD00
# Após o fim da tabela da câmera do #401 (0x4F1FBC), no mesmo banco reservado.
START, END = 0x4F1FC0, 0x4F2000


def install(data, edition):
    return transform(data, edition, False, HERE)


def parent(data, edition):
    return transform(data, edition, True, HERE)


def assemble(tmp):
    obj, code = tmp / "marcador.o", tmp / "marcador.bin"
    run(["arm-none-eabi-as", HERE / "marcador.s", "-o", obj], check=True)
    run(["arm-none-eabi-objcopy", "-O", "binary", "-j", ".text", obj, code], check=True)
    return code.read_bytes()


def prepare(data, edition, code):
    if sha256(data).hexdigest() != json.loads(BASE.read_bytes())[edition]["rom_sha256"]:
        raise ValueError(f"Use a edição {edition} do #405")
    if data[SITE:SITE + 4] != call(PREVIOUS, SITE):
        raise ValueError("Chamada anterior do GPS divergente")
    if not 0 < len(code) <= END - START or any(data[START:END]):
        raise ValueError("Sem espaço para o marcador após a câmera de Fallarbor")
    rom = bytearray(data)
    rom[START:START + len(code)] = code
    rom[SITE:SITE + 4] = call(START, SITE)
    return bytes(rom)


def build(source, output):
    sys.path[:0] = [str(ROOT / "tools" / d) for d in ("porymap", "hoenn")]
    import migrar

    original = migrar.pair(source)
    with TemporaryDirectory() as folder:
        tmp = Path(folder)
        code = assemble(tmp)
        final = {ed: prepare(data, ed, code) for ed, data in original.items()}
        before, after = tmp / "antes", tmp / "depois"
        migrar.export(before, original)
        migrar.check_archive(before, source / migrar.ARCHIVE.name)
        migrar.export(after, final)
        changes = migrar.differences(before, after)
        if changes:
            raise ValueError(f"Alteração imprevista no Porymap: {changes}")
        migrar.save_pair(output, original, final, changes, after)


if __name__ == "__main__":
    build(*map(Path, sys.argv[1:]))
