"""Verificar as provas de Ever Grande e, opcionalmente, o par sobre a base do #371."""

from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from struct import unpack_from
import sys
from zipfile import ZipFile

from PIL import Image, ImageChops

HERE = Path(__file__).resolve().parent
TABLE = 0x46E960


def check_directory(parent, result):
    """Nenhuma das 45 vistas anteriores pode perder a forma nem a estampa."""
    relocated = 0
    for index in range(45):
        pos = TABLE + index * 8
        layout, offset, size = unpack_from("<IHH", parent, pos)
        assert layout and size % 6 == 0
        assert parent[pos:pos + 8] == result[pos:pos + 8], index
        for k in range(TABLE + offset, TABLE + offset + size, 6):
            assert parent[k:k + 4] == result[k:k + 4], k
            a, b = (TABLE + unpack_from("<H", rom, k + 4)[0] for rom in (parent, result))
            if a != b:
                assert (a, b) == (0x46EACC, 0x46F600)
                assert parent[a:a + 8] == result[b:b + 8]
                relocated += 1
    assert relocated == 3
    assert unpack_from("<I", parent, TABLE + 45 * 8)[0] == 0
    layout, offset, size, end = unpack_from("<IHHI", result, TABLE + 45 * 8)
    assert layout and TABLE + offset == 0x46F608 and size > 0 and end == 0


def check_record(ed, info):
    with ZipFile(HERE / (ed + ".zip")) as archive:
        assert archive.testzip() is None
        old = json.loads(archive.read("antes.json"))
        new = json.loads(archive.read("depois.json"))
        assert old["rom"] == info["parent_sha256"]
        assert new["rom"] == info["rom_sha256"]
        assert [m[6] for m in old["passos"]] == [True, False, True, False]
        assert new["baterias"]["quina.sav"] == sha256(archive.read("quina.sav")).hexdigest()
        moves = new["passos"]
        assert len(moves) == 130 and all(m[6] for m in moves)
        assert {(m[4], m[5]) for m in moves if m[1] == "Coast04"} == (
            {(x, y) for y in range(1, 7) for x in range(8)}
            | {(x, 7) for x in range(6)}
        )
        for direction in ("N", "S"):
            crossings = set()
            for p, q in zip(moves, moves[1:]):
                if q[0] != direction or {p[1], q[1]} != {"Sea412", "Coast04"}:
                    continue
                sea, coast = (p, q) if direction == "N" else (q, p)
                assert sea[1] == "Sea412" and coast[1] == "Coast04"
                assert (sea[4], sea[5]) == (coast[4] + 1, 0) and coast[5] == 7
                crossings.add(coast[4])
            assert crossings == set(range(6)), direction

        def cliff(name, y):
            with Image.open(BytesIO(archive.read(name + ".png"))) as im:
                return im.convert("RGB").crop((32, y, 90, y + 64))

        reference = cliff("depois-quina", 16)
        assert ImageChops.difference(cliff("antes-aproximacao", 0), reference).getbbox()
        for name in ("depois-aproximacao", "depois-retorno"):
            assert ImageChops.difference(cliff(name, 0), reference).getbbox() is None
        return moves


def main(args):
    if not __debug__ or len(args) not in (0, 2):
        raise SystemExit("python3 conferir.py [pasta-roms-do-371 pasta-roms-integradas]")
    layers = json.loads((HERE / "camada.json").read_bytes())
    tracks = []
    for ed in ("Normal", "Hard"):
        info = layers[ed]
        tracks.append(check_record(ed, info))
        print(ed, "· 54 casas, seis entradas nos dois sentidos, encosta e bateria conferidas")
        if args:
            file = f"Pokemon-Journey-Gen1-4-{ed}.gba"
            before, after = [(Path(folder) / file).read_bytes() for folder in args]
            assert sha256(before).hexdigest() == info["parent_sha256"], "Base diferente do #371"
            assert sha256(after).hexdigest() == info["rom_sha256"], "Camada diferente da prova"
            check_directory(before, after)
            print(ed, "· 45 entradas anteriores preservadas")
    assert tracks[0] == tracks[1]


if __name__ == "__main__":
    main(sys.argv[1:])
