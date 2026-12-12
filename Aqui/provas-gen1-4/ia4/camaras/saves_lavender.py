"""Create old-version interior saves with real captures for the Lavender migration."""

import argparse
import ctypes
from hashlib import sha256
import json
from pathlib import Path
import tempfile
from zipfile import ZipFile, ZIP_DEFLATED

from testar import (
    ChamberMaps,
    FIELD,
    ROOT,
    Run,
    catch,
    enter_and_approach,
    go_out,
    rows,
)

SAVE_FLAGS = {488: 0x1B0C, 491: 0x1AFB, 492: 0x1AF2}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("edition", choices=("Normal", "Hard"))
    for key in ("rom", "bridge", "out"):
        parser.add_argument(key, type=Path)
    a = parser.parse_args()
    data = a.rom.read_bytes()
    digest = sha256(data).hexdigest()
    ia4 = Path(__file__).resolve().parents[1]
    assert (
        digest
        == json.loads((ia4 / "mapas" / (a.edition + ".json")).read_text())["rom_sha256"]
    )
    battery = (
        ROOT
        / "Aqui/provas-ia2-gen1-4/24-insignias"
        / (a.edition.lower() + "-24-insignias.sav")
    )
    cases = [r for r in rows() if r["national_dex"] in SAVE_FLAGS]
    cart = ChamberMaps(data, cases)
    existing = ROOT / "Aqui/ia5-camaras-e-treino" / ("percursos-" + a.edition + ".json")
    approaches = {
        r["dex"]: tuple(r["partida"]) for r in json.loads(existing.read_text())["casos"]
    }
    c = ctypes.CDLL(str(a.bridge.resolve()))
    c.image.restype = ctypes.c_void_p
    a.out.mkdir(parents=True, exist_ok=True)
    results = []
    with tempfile.TemporaryDirectory() as td:
        temp = Path(td)
        for row in cases:
            dex = row["national_dex"]
            flag = SAVE_FLAGS[dex]
            run = Run(c, a.rom.resolve(), battery, temp, FIELD)
            try:
                enter_and_approach(run, cart, row, approaches[dex])
                catch(run, row, temp, flag)
                filename = f"{a.edition}-{dex}.sav"
                save = temp / filename
                saved_at = run.position()
                file_hash = run.save_continue(save)
                assert (
                    run.location() == cart.map_ids[cart.symbols[row["room"]]]
                    and run.position() == saved_at
                )
                assert run.flag(flag) and 1 not in run.visible()
                returned = go_out(run, cart, row)
                results.append(
                    dict(
                        dex=dex,
                        species=row["species"],
                        room=row["room"],
                        position=saved_at,
                        flag=hex(flag),
                        parent=row["parent"],
                        returned=returned,
                        save=filename,
                        sha256=file_hash,
                    )
                )
                print(a.edition, dex, saved_at, returned, flush=True)
            finally:
                c.stop()
        with ZipFile(
            a.out / (a.edition + ".zip"), "w", compression=ZIP_DEFLATED
        ) as archive:
            for case in results:
                archive.write(temp / case["save"], case["save"])
    (a.out / (a.edition + ".json")).write_text(
        json.dumps(
            dict(
                edition=a.edition,
                rom_sha256=digest,
                base_save_sha256=sha256(battery.read_bytes()).hexdigest(),
                cases=results,
            ),
            indent=2,
        )
        + "\n"
    )


if __name__ == "__main__":
    main()
