"""Revisar o limite de Surf entre Lavender e a Rota 12 no Porymap."""

from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASE = HERE.parent / "gen1-4-atlas-petalburg"
common = run_path(str(HERE.parent / "gen1-4-sem-bases/montar.py"))


def install(data, edition):
    return common["transform"](data, edition, False, HERE)


def parent(data, edition):
    return common["transform"](data, edition, True, HERE)


def assemble(folder):
    obj, out = folder / "recife.o", folder / "recife.bin"
    subprocess.run(["arm-none-eabi-as", HERE / "recife.s", "-o", obj], check=True)
    subprocess.run(
        ["arm-none-eabi-objcopy", "-O", "binary", "-j", ".text", obj, out], check=True
    )
    return out.read_bytes()


SITE, CODE, LIMIT = 0x15178A, 0x50C200, 0x50C400
ports = run_path(str(HERE.parent / "gen1-4-portos-vara/montar.py"))


def finish(source, code, changes):
    call = common["call"]
    if source[SITE:SITE+4] != call(0x4F3580, SITE):
        raise ValueError("Rever a chamada de Celadon")
    # A última linha de Coast23 e a primeira do estaleiro coincidem
    # na câmera de J503. A grade real já dá prioridade ao estaleiro.
    # Desativar só a máscara J503 -> Coast23 (ID comparado em 10 bits).
    mask = 0x1FE37A4
    expected = bytes.fromhex("3cab3809 c06b4809 e0300c09 18003700 43020000")
    if source[mask:mask+20] != expected:
        raise ValueError("Rever a sobreposição entre a Rota 12 e Coast23")
    if not 0 < len(code) <= LIMIT-CODE or any(source[CODE:LIMIT]):
        raise ValueError("Rever a área após a tabela de treinadores")
    rom = bytearray(source)
    rom[mask+16:mask+18] = b"\xff\xff"
    rom[SITE:SITE+4] = call(CODE, SITE)
    rom[CODE:CODE+len(code)] = code
    ports["resume"](rom, changes)
    return bytes(rom)


def build(base, output):
    sys.path[:0] = [str(ROOT / "tools/porymap"), str(ROOT / "tools/hoenn")]
    from campanha import Campaign
    from aplicar_edicoes import patch
    import migrar

    source = migrar.pair(base)
    meta = json.loads((BASE / "manifest.json").read_bytes())
    for ed, rom in source.items():
        if sha256(rom).hexdigest() != meta[ed]["rom_sha256"]:
            raise ValueError("Usar o par da etapa do Atlas de Petalburg")
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        editor, final = root / "editor", root / "final"
        code = assemble(root)
        migrar.export(editor, source)
        game = Campaign(source["Normal"])
        lid = game.lids[76, 17]
        assert lid == 853
        # Ponteiros usados pela câmera. Os mapas irmãos mantêm o próprio desenho.
        for key, address in {
            (76, 17): 0x1425304, (37, 30): 0x138AB3C,
            (90, 2): 0x147FA28, (90, 0): 0x147F49C,
            (90, 24): 0x1481F08, (90, 5): 0x1480038,
        }.items():
            assert game.layouts[game.lids[key]] == address
        # Conservar a quina (63,35), que limita o Surf vindo do sul.
        rows = [(63, y, 0x1643, 0x152B) for y in range(35)]
        changes = ports["adjacent"]({"76.17": rows}, editor)
        common["edit"](editor, lid, game.names[76, 17], rows)
        changed = {f"data/layouts/J{lid}/map.bin"}
        result = {
            ed: finish(patch(raw, editor, changed), code, changes)
            for ed, raw in source.items()
        }
        migrar.export(final, result)
        for file in changed:
            assert (editor / file).read_bytes() == (final / file).read_bytes()
        migrar.save_pair(output, source, result, changed, final)


if __name__ == "__main__":
    build(*map(Path, sys.argv[1:]))
