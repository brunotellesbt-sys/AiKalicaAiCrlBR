"""Prepara o Continue no ponto inicial de um percurso publicado, em uma cópia."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import struct
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent


def prepare(edition, kind, name, x, y):
    with (HERE / "registro.tsv").open() as source:
        maps = {row["mapa"]: row for row in csv.DictReader(source, delimiter="\t")}
    row = maps[name]
    if not (0 <= x < int(row["largura"]) and 0 <= y < int(row["altura"])):
        raise ValueError("Coordenada fora do mapa")
    with ZipFile(HERE / "partidas.zip") as archive:
        member = f"{edition}/{kind}.sav"
        data = bytearray(archive.read(member))
        if hashlib.sha256(data).hexdigest() != json.loads(archive.read("sha256.json"))[member]:
            raise ValueError("Bateria de origem divergente")
    saves = {}
    for offset in range(0, len(data), 4096):
        section, checksum, signature, counter = struct.unpack_from("<HHII", data, offset + 0xff4)
        if signature == 0x08012025 and section < 14:
            saves.setdefault(counter, {})[section] = (offset, checksum)
    sections = saves[max(counter for counter, group in saves.items() if len(group) == 14)]
    for section in (0, 1):
        pos, stored = sections[section]
        # Section size varies by edition. The untouched suffix has zero bytes
        # in these fixtures. Authenticate the original checksum before editing.
        total = 0
        lengths = []
        for length in range(4, 0xff5, 4):
            total = (total + struct.unpack_from("<I", data, pos + length - 4)[0]) & 0xffffffff
            if (total + (total >> 16)) & 0xffff == stored:
                lengths.append(length)
        if not lengths or min(lengths) < 24:
            raise ValueError("Checksum de origem inválido")
        if section == 0:
            data[pos + 18] |= 1
        else:
            struct.pack_into("<BBbBhh", data, pos + 12, int(row["grupo"]),
                             int(row["numero"]), -1, 0, x, y)
        words = struct.iter_unpack("<I", data[pos:pos + max(lengths)])
        total = sum(value for value, in words) & 0xffffffff
        struct.pack_into("<H", data, pos + 0xff6, (total + (total >> 16)) & 0xffff)
    return data


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("edicao", choices=["Normal", "Hard"])
    parser.add_argument("bateria", choices=["surf", "terra", "dive", "balsa", "resgate"])
    parser.add_argument("mapa")
    parser.add_argument("x", type=int)
    parser.add_argument("y", type=int)
    parser.add_argument("saida", type=Path)
    args = parser.parse_args()
    data = prepare(args.edicao, args.bateria, args.mapa, args.x, args.y)
    with args.saida.open("xb") as output:
        output.write(data)
    print(hashlib.sha256(data).hexdigest(), args.saida)
