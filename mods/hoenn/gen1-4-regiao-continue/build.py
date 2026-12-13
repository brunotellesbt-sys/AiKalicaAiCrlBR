"""Gera os dois BPS sobre as ROMs do #210 e verifica a aplicação de cada um."""

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "tools/hoenn"))
from build_gen1_4_good_rod import apply, bps, sha

OFFSET = 0x1A7FF8
OLD = bytes.fromhex(
    "05240425614f3b681c575d5724042d04240c2d0c21002800ccf78cfd002804d15b4bad00eb58a400e058"
)
# Primeiros 42 bytes de .text em continue.s. O restante é alinhamento do linker.
NEW = bytes.fromhex(
    "624f3b6818795979fef764fb027d0021583a672a02d9793a032a00d80121014b197002e0d16700030000"
)


def fix(source):
    # Para composições locais da IA 1, conferir o seletor de casas, os
    # literais e os dois intervalos de Kanto usados no carregamento por porta.
    expected = {
        0x1A66CC: bytes.fromhex(
            "0004090430b5050c0c0c21002800cef727fa002804d1044bad00eb58a400e05830bc02bc0847c046906c5109"
        ),
        0x1A5432: bytes.fromhex("237d1900002503200024d13988426c4121000024583b643098426c412300074a0b431370"),
        0x1A5470: bytes.fromhex("d1670003"),
        0x1A8184: bytes.fromhex("cc520003906c5109a01a000210505009"),
        OFFSET: OLD,
        OFFSET + len(OLD): bytes.fromhex("5a4c230026c826c326c826c302681a603b685b8e564a013b9b009b582360"),
    }
    for pos, value in expected.items():
        if source[pos : pos + len(value)] != value:
            raise ValueError(f"Base incompatível em {pos:#x}")
    if len(OLD) != len(NEW):
        raise ValueError("Tamanho da rotina")
    return source[:OFFSET] + NEW + source[OFFSET + len(OLD) :]


def build(edition, games, out, parent):
    name = f"Pokemon-Journey-Gen1-4-{edition}.gba"
    source = (games / name).read_bytes()
    if sha(source) != parent[edition]["rom_sha256"]:
        raise ValueError(f"Entrada incorreta para {edition}")
    target = fix(source)
    patch = bps(source, target)
    if apply(patch, source) != target:
        raise ValueError(f"BPS incorreto para {edition}")
    (out / name).write_bytes(target)
    (out / f"{edition}.bps").write_bytes(patch)
    return dict(parent_sha256=sha(source), bps_sha256=sha(patch), rom_sha256=sha(target))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("games", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    if args.out.resolve() in (args.games.resolve(), HERE):
        parser.error("Use um diretório separado")
    args.out.mkdir(parents=True, exist_ok=True)
    parent = json.loads((HERE.parent / "gen1-4-varas-sevii/manifest.json").read_bytes())
    report = {ed: build(ed, args.games, args.out, parent) for ed in ("Normal", "Hard")}
    (args.out / "manifest.json").write_text(json.dumps(report, indent=2) + "\n")
