"""Comparar os nove circuitos de Meteor Falls com o recuo da IA 2 sem trocar a base."""

import json
import struct
import sys
from hashlib import sha256
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from conferir import OUT, latest_save_block

CANDIDATE = {
    "Normal": "290090350640c2a66e2551fe6910588e1d04ff30b66d2bf967d1bb196333a9ee",
    "Hard": "10b0f95a718dbdace436ee6dd06f082d9ac45d81e592351fe2b6a3431af3fdda",
}


def check(folder=None):
    path = OUT / "rota115-257.zip"
    if folder:
        root = Path(folder)
        path = root / "rota115-257.zip"
        with ZipFile(path, "w", ZIP_DEFLATED, compresslevel=9) as z:
            for ed in CANDIDATE:
                for f in sorted((root / ed / "meteoro").iterdir()):
                    assert (
                        f.is_file()
                        and f.suffix in (".sav", ".json", ".png")
                        and "erro" not in f.name
                    )
                    z.write(f, f.relative_to(root))
    with ZipFile(OUT / "provas.zip") as main, ZipFile(path) as new:
        assert not new.testzip()
        for ed, expected in CANDIDATE.items():
            pre = f"{ed}/meteoro/"
            before = json.loads(main.read(pre + "percurso.json"))
            after = json.loads(new.read(pre + "percurso.json"))
            assert after["rom"] == expected
            for key in ("edicao", "semente", "circuitos", "escada", "confirmacoes"):
                assert after[key] == before[key], (ed, key)
            for name in ("partida", "retorno"):
                data = new.read(pre + name + ".sav")
                assert sha256(data).hexdigest() == after[name]
                assert struct.unpack_from("<hhBB", latest_save_block(data)) == (
                    8,
                    64,
                    0,
                    29,
                )
            assert len(after["circuitos"]) == 9
            count = sum(len(c["ida"]) + len(c["volta"]) for c in after["circuitos"])
            assert count == 951
            print(ed, expected, count, "comandos iguais ao #256")
    if folder:
        (OUT / path.name).write_bytes(path.read_bytes())


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Use sem -O")
    check(*sys.argv[1:])
