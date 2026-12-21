"""Fly de Circuit Town sobre os serviços do #344, nas duas edições Gen 1–4."""

from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from struct import pack, unpack_from
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASE = HERE.parent / "gen1-4-circuit-inicio/manifest.json"
common = run_path(str(HERE.parent / "gen1-4-sem-bases/montar.py"))
CODE = 0x4EC180


def install(data, edition):
    return common["transform"](data, edition, False, HERE)


def parent(data, edition):
    return common["transform"](data, edition, True, HERE)


def assemble():
    with TemporaryDirectory() as tmp:
        obj = Path(tmp) / "fly.o"
        out = obj.with_suffix(".bin")
        subprocess.run(["arm-none-eabi-as", HERE / "fly.s", "-o", obj], check=True)
        subprocess.run(["arm-none-eabi-objcopy", "-O", "binary", "-j", ".text", obj, out], check=True)
        names = subprocess.check_output(["arm-none-eabi-nm", "-g", obj], text=True)
        return out.read_bytes(), {name: CODE + int(pos, 16) for pos, _, name in
                                  (line.split() for line in names.splitlines())}


def prepare(data, edition, assembled):
    if sha256(data).hexdigest() != json.loads(BASE.read_bytes())[edition]["rom_sha256"]:
        raise ValueError(f"Usar a base do #344 em {edition}")
    code, symbols = assembled
    if CODE + len(code) > 0x4EC240:
        raise ValueError("A rotina excede a área reservada")
    i = data.find(b"\x4e\x08", 2)
    while i != -1:
        target = unpack_from("<I", data, i - 2)[0] - 0x08000000
        if CODE <= target < CODE + len(code):
            raise ValueError(f"Ponteiro em {i-2:#x} aponta para o código novo")
        i = data.find(b"\x4e\x08", i + 1)
    table = unpack_from("<I", data, 0x15FD78)[0] - 0x08000000
    if unpack_from("<BBHH", data, table + 42 * 8) != (96, 98, 14, 11):
        raise ValueError("Conferir o retorno 43 do Centro Pokémon")
    if unpack_from("<HHBB", data, 0x4E24C8 + 1224 * 12) != (0x3E00, 125, 83, 6):
        raise ValueError("Conferir o marcador de Circuit Town")
    buf = bytearray(data)

    def replace(site, old, new):
        end = site + len(old)
        if buf[site:end] != old or len(old) != len(new):
            raise ValueError(f"Conferir base e tamanho em {site:#x}")
        buf[site:end] = new

    def address(name):
        return pack("<I", 0x08000001 + symbols[name])

    replace(CODE, bytes(len(code)), code)
    replace(0x4EC364, pack("<I", 0x0818FA85), address("border"))
    replace(0x20BE34, bytes.fromhex("fff770ff"), common["call"](symbols["transition"], 0x20BE34))
    # ldr r2, [pc, #0] / bx r2. Os dois prólogos são retomados em fly.s.
    jump = bytes.fromhex("004a1047")
    replace(0x1FE210, bytes.fromhex("154a0304090410b5"), jump + address("allowed"))
    replace(0x1FE274, bytes.fromhex("00b51f4b00040904"), jump + address("destination"))
    return bytes(buf)


def build(source, output):
    sys.path.insert(0, str(ROOT / "tools/porymap"))
    import migrar

    originals = migrar.pair(source)
    assembled = assemble()
    final = {ed: prepare(data, ed, assembled) for ed, data in originals.items()}
    with TemporaryDirectory() as tmp:
        project = Path(tmp) / "projeto"
        migrar.export(project, final)
        migrar.check_archive(project, migrar.ARCHIVE)
        migrar.save_pair(output, originals, final, set(), project)
    print(f"Código comum de {len(assembled[0])} bytes em {CODE:#x}")


if __name__ == "__main__":
    build(*map(Path, sys.argv[1:]))
