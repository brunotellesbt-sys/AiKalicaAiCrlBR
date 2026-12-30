"""Preservar o golpe provisório nos conjuntos que começam com três golpes."""

from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
import shutil
import struct
from subprocess import run
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASE = HERE.parent / "gen1-4-niveis-legado"
PREVIOUS = run_path(str(BASE / "montar.py"))
HOOK, START, END = PREVIOUS["HOOK"], 0x4E72D4, 0x4E7400
BANK = 0x084DBC78
# (registro, espécie) -> golpe que ocupou a vaga ao longo da progressão.
# O quarto espaço passa ao golpe histórico apenas a partir de seu nível.
RESERVE = {
    (2837, 81): 48,    # Magnemite de Aidan, Supersonic
    (3052, 90): 43,    # Shellder de Paul, Leer
    (2837, 100): 103,  # Voltorb de Aidan, Screech
    (2866, 100): 103,  # Voltorb de Nikolas
    (2998, 100): 103,  # Voltorb de Taylor
    (3001, 100): 103,  # Voltorb de Ed
    (2215, 307): 197,  # Meditite de Vicky, Detect
}


def install(data, edition):
    return PREVIOUS["transform"](data, edition, False, HERE)


def parent(data, edition):
    return PREVIOUS["transform"](data, edition, True, HERE)


def rules(data):
    # Os dois Voltorb de Aidan e os dois de Nikolas usam a mesma ficha em cada equipe.
    rows = {}
    for sid, original, alt, level, trainers in PREVIOUS["rules"]():
        for idx in trainers:
            remove = RESERVE.get((idx, sid))
            if not remove:
                continue
            trainer = BANK + 52 * idx
            team = struct.unpack_from("<I", data, trainer - 0x08000000 + 8)[0] - 0x08000000
            for pos in range(6):
                *moves, species = struct.unpack_from("<5H", data, team + 36 * pos + 12)
                if species != sid or original not in moves:
                    continue
                first = [alt if m == original else m for m in moves if m != remove]
                result = first + [original]
                if len(result) != 4 or len(set(result)) != 4 or 0 in result:
                    raise ValueError((idx, pos, moves, result))
                row = trainer, sid, level, moves, result
                if rows.setdefault((idx, sid), row) != row:
                    raise ValueError(f"Fichas diferentes para {idx} e {sid}")
    if rows.keys() != RESERVE.keys():
        raise ValueError("Rever vagas das equipes no par de origem")
    return list(rows.values())


def compile_code(rows):
    def array(moves):
        return "{" + ",".join(map(str, moves)) + "}"

    with TemporaryDirectory() as temp:
        tmp = Path(temp)
        (tmp / "slots.h").write_text("".join(
            f"{{{address},{sid},{level},{array(before)},{array(after)}}},\n"
            for address, sid, level, before, after in rows
        ))
        gcc = Path(shutil.which("arm-none-eabi-gcc") or "arm-none-eabi-gcc")
        elf, binary = tmp / "slots.elf", tmp / "slots.bin"
        run([gcc, f"-B{gcc.parent}/", "-I", tmp, "-nostdlib", "-mcpu=arm7tdmi", "-mthumb",
             "-ffreestanding", "-Os", "-Wall", "-Wextra", "-Werror", "-Wl,--build-id=none",
             "-Wl,-T," + str(HERE / "rom.ld"), HERE / "quarto.c", "-o", elf], check=True)
        run(["arm-none-eabi-objcopy", "-j", ".text", "-O", "binary", elf, binary], check=True)
        return binary.read_bytes()


def patch(data, code):
    if data[HOOK:HOOK+4] != struct.pack("<I", 0x08000001 + PREVIOUS["START"]):
        raise ValueError("A entrada não aponta para o seletor do #371")
    if any(data[START:END]) or not 0 < len(code) <= END - START:
        raise ValueError("Espaço insuficiente entre os filtros dos rivais e de golpes manuais")
    result = bytearray(data)
    struct.pack_into("<I", result, HOOK, 0x08000001 + START)
    result[START:START+len(code)] = code
    return bytes(result)


def build(source, output):
    sys.path.insert(0, str(ROOT / "tools/porymap"))
    import migrar

    originals = migrar.pair(source)
    manifest = json.loads((BASE / "manifest.json").read_bytes())
    for ed, data in originals.items():
        if sha256(data).hexdigest() != manifest[ed]["rom_sha256"]:
            raise ValueError(f"Use o par do #371 em {ed}")
    rows = rules(originals["Normal"])
    if rows != rules(originals["Hard"]):
        raise ValueError("As edições não usam as mesmas fichas")
    code = compile_code(rows)
    final = {ed: patch(data, code) for ed, data in originals.items()}
    with TemporaryDirectory() as tmp:
        old, new = Path(tmp)/"old", Path(tmp)/"new"
        migrar.export(old, originals)
        migrar.export(new, final)
        changes = migrar.differences(old, new)
        if changes:
            raise ValueError(f"Diferenças inesperadas no projeto: {changes}")
        migrar.save_pair(output, originals, final, changes, new)


if __name__ == "__main__":
    build(*map(Path, sys.argv[1:]))
