"""Filtro de nível dos repertórios históricos, antes do seletor de Nicolas."""
import csv
import json
import shutil
import struct
import sys
from hashlib import sha256
from pathlib import Path
from runpy import run_path
from subprocess import run
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASE = HERE.parent / "gen1-4-reencontro-unico/manifest.json"
HISTORY = ROOT / "Aqui/ia5-camaras-e-treino/golpes/manuais/linhagem-248.tsv"
HOOK, START, END = 0x873DC, 0x4E7640, 0x4E7800
transform = run_path(str(HERE.parent / "gen1-4-sem-bases/montar.py"))["transform"]


def install(data, edition):
    return transform(data, edition, False, HERE)


def parent(data, edition):
    return transform(data, edition, True, HERE)


def table(path):
    with path.open(encoding="utf8") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def rules():
    data = ROOT / "tools/hoenn/data"
    db = json.loads((data / "scarlet-violet-database.json").read_bytes())
    nonlevel = json.loads((data / "nonlevel-moves.json").read_bytes())["species"]
    species = {v["key"]: int(k) for k, v in db["species"].items()}
    moves = {v["key"]: int(k) for k, v in db["moves"].items()}
    history = {(r["especie"], r["golpe"]): r for r in table(HISTORY)}
    for r in table(HERE / "niveis.tsv"):
        pair = r["especie"], r["golpe"]
        old = history[pair]
        sid, move, alt = species[pair[0]], moves[pair[1]], moves[r["alternativa"]]
        if old["classe"] not in ("anterior", "sem_fonte_9") or alt not in nonlevel[str(sid)]["teachable"]:
            raise ValueError(pair)
        yield sid, move, alt, int(r["nivel"]), list(map(int, old["registros"].split(",")))


def compile_code():
    entries, pairs, levels = [], [], []
    for i, (sid, move, alt, limit, trainers) in enumerate(rules()):
        entries.append(f"{{{sid},{move},{alt},{limit}}}")
        levels.append(limit)
        for idx in trainers:
            if not 1904 <= idx < 3492 or i >= 32:
                raise ValueError((idx, i))
            pairs.append(str(((idx - 1904) << 5) | i))
    with TemporaryDirectory() as temp:
        tmp = Path(temp)
        (tmp / "rules.h").write_text(
            f"#define MAX_LEVEL {max(levels)}\n"
            "static const struct Rule rules[] = {" + ",".join(entries) + "};\n"
            "static const u16 pairs[] = {" + ",".join(pairs) + "};\n"
        )
        gcc = Path(shutil.which("arm-none-eabi-gcc") or "arm-none-eabi-gcc")
        elf, binary = tmp / "filter.elf", tmp / "filter.bin"
        run([gcc, f"-B{gcc.parent}/", "-I", tmp, "-nostdlib", "-mcpu=arm7tdmi", "-mthumb",
             "-ffreestanding", "-Os", "-Wall", "-Wextra", "-Werror", "-Wl,--build-id=none",
             "-Wl,-T," + str(HERE / "rom.ld"), HERE / "legado.c", "-o", elf], check=True)
        run(["arm-none-eabi-objcopy", "-j", ".text", "-O", "binary", elf, binary], check=True)
        code = binary.read_bytes()
        if not 0 < len(code) <= END - START:
            raise ValueError(f"Código fora da reserva de Nicolas ({len(code)} bytes)")
        return code


def patch(data, code):
    if data[HOOK:HOOK+4] != struct.pack("<I", 0x084E7605) or any(data[START:END]):
        raise ValueError("Seletor ou reserva de Nicolas mudou")
    for sid, move, alt, _, trainers in rules():
        for idx in trainers:
            pos = struct.unpack_from("<I", data, 0x4DBC78 + 52 * idx + 8)[0] - 0x08000000
            team = [struct.unpack_from("<5H", data, pos + i*36 + 12) for i in range(6)]
            targets = [v for v in team if v[4] == sid and move in v[:4]]
            if not targets or any(alt in v[:4] for v in targets):
                raise ValueError((idx, sid, move, alt))
    result = bytearray(data)
    struct.pack_into("<I", result, HOOK, 0x08000001 + START)
    result[START:START+len(code)] = code
    return bytes(result)


def build(source, output):
    sys.path.insert(0, str(ROOT / "tools/porymap"))
    import migrar

    originals = migrar.pair(source)
    base = json.loads(BASE.read_bytes())
    code = compile_code()
    final = {}
    for ed, data in originals.items():
        if sha256(data).hexdigest() != base[ed]["rom_sha256"]:
            raise ValueError(f"Use o par do #366 em {ed}")
        final[ed] = patch(data, code)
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
