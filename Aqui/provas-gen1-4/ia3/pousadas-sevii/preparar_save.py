"""Cria uma bateria de partida a partir da prova pública do serviço regular do PR 143."""
import argparse
import hashlib
from pathlib import Path
import struct
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
BASE = HERE.parents[3] / "mods/hoenn/frontier-dex-habitats"
ISLANDS = ("One", "Two", "Three", "Four", "Five", "Six", "Seven")
SEEDS = {
    "Normal": "5b5374f0a39bf72a390e06933a3f24093a372d3520e22550cffa788f3637e84a",
    "Hard": "a3c10eb1bd0f06eebb5264ec92d4b9fd57fd17cd8384a5b69a6f95a668501324",
}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def checksum(data, offset):
    # Nessas duas baterias autenticadas, o espaço até o rodapé é preenchido com zero.
    total = sum(struct.unpack_from("<1021I", data, offset)) & 0xffffffff
    return (total + (total >> 16)) & 0xffff


def prepare(edition, island):
    with ZipFile(BASE / f"{edition}.zip") as archive:
        data = bytearray(archive.read("trip-regular/frontier.sav"))
    if digest(data) != SEEDS[edition]:
        raise ValueError(f"Save de origem inesperado na {edition}")
    sections = {}
    for offset in range(0, len(data), 4096):
        section, stored, signature, counter = struct.unpack_from("<HHII", data, offset + 0xff4)
        if (signature, counter) == (0x08012025, 37) and section in (0, 1):
            if checksum(data, offset) != stored or section in sections:
                raise ValueError(f"Setor inválido: {section}")
            sections[section] = offset
    data[sections[0] + 18] |= 1  # Usar o destino de Continue ao abrir a cópia.
    map_number = 31 + ISLANDS.index(island)
    struct.pack_into("<BBbBhh", data, sections[1] + 12, 76, map_number, -1, 0, 4, 6)
    for offset in sections.values():
        struct.pack_into("<H", data, offset + 0xff6, checksum(data, offset))
    return bytes(data)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("edicao", choices=SEEDS)
    parser.add_argument("ilha", choices=ISLANDS)
    parser.add_argument("saida", type=Path)
    args = parser.parse_args()
    battery = prepare(args.edicao, args.ilha)
    with args.saida.open("xb") as output:
        output.write(battery)
    print(digest(battery), args.saida)
