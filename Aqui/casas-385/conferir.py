"""Auditar os percursos, as capturas e as baterias sem executar o emulador."""

import csv
import json
import sys
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from struct import unpack_from
from zipfile import ZipFile

from PIL import Image

from percorrer import FAMILY_HOMES, HERE, HOUSES, IDS, NAMES, ROOT, map_header, plan

sys.path.insert(0, str(HERE.parent / "mapas-385"))
from consolidar import PAYLOAD, position, progress, rom_at_layer, slots

ROMS = {
    "Normal": "a8d264d82d431a97f06a706cc325b1c6ca474558c41da6f090ff4d9cb052de70",
    "Hard": "df8927e0c3009df6fd669bb39e94b8815bfe1c2629982cb27962aa3fe86f82a3",
}
LAYER = "gen1-4-duplas-galactic"


def pending(ed):
    with (HERE.parent / "mapas-385/mapas.tsv").open(encoding="utf-8") as f:
        rows = [r for r in csv.DictReader(f, delimiter="\t")
                if r[f"{ed}_prova"] == "anterior" and r[f"{ed}_triagem"] == "sem_par_reciproco"
                and r["mapa"].startswith(("JourneyFamilyBedroom", "JourneyFamilyLiving",
                                          "JourneyHoennBedroom", "JourneyHoennLiving"))]
    assert len(rows) == len({r["id"] for r in rows}) == 58
    for r in rows:
        assert r["id"] == "%d.%d" % IDS[r["mapa"]]
    return {r["mapa"] for r in rows}


def battery(raw, initial, home, bedroom, xy):
    backup, (count, save) = slots(raw)
    assert backup == initial and count == initial[0] + 1
    assert position(save) == [*divmod(bedroom, 256), *xy] and save[30] & 7 == 2
    for offset, value in [(0xF7, home), (0xFD, int(home < 17))]:
        assert unpack_from("<H", save, PAYLOAD + 0x2198 + 2 * offset)[0] == value
    party, badges, pockets = progress(initial[1])
    assert len(party) == 6 and all(badges)
    if home == 26:
        # May entrega os Go-Goggles antes da primeira entrada em Lavaridge.
        assert all(item != 734 for item, _ in pockets[4])
        pockets[4] = sorted(pockets[4] + [(734, 1)])
    assert progress(save) == (party, badges, pockets)


def verify(ed, folder=HERE):
    data = rom_at_layer(ROOT, ed, LAYER)
    assert sha256(data).hexdigest() == ROMS[ed]
    seed = ROOT / f"Aqui/provas-ia2-gen1-4/24-insignias/{ed.lower()}-24-insignias.sav"
    initial = slots(seed.read_bytes())[1]
    covered = set()
    expected = {"rom.sha256"}
    with ZipFile(folder / f"{ed}.zip") as z, ZipFile(HERE.parent / f"ia6-kanto/interiores/{ed}.zip") as old:
        assert z.read("rom.sha256").decode().strip() == ROMS[ed]
        for home in HOUSES:
            ref = plan(old, home)
            original, living, bedroom = unpack_from("<3H", data, FAMILY_HOMES + 12 * (home - 1))
            assert NAMES[divmod(original, 256)] == ref["original"] == ref["first"][0] == ref["third"][0]
            assert NAMES[divmod(living, 256)] == ref["living"]
            assert NAMES[divmod(bedroom, 256)] == ref["bedroom"] == ref["second"][0]
            assert ref["start"] == ref["last"] and ref["before"]["map"] == ref["after"]["map"]
            group, number = IDS[ref["city"]]
            town = group * 256 + number
            stages = {
                "rua": (ref["start"], town), "sala": (ref["first"], living),
                "quarto": (ref["second"], bedroom), "antes": (ref["before"]["map"], bedroom),
                "continue": (ref["after"]["map"], bedroom), "descida": (ref["third"], living),
                "saida": (ref["last"], town),
            }
            prefix = f"{home:02}/"
            log = json.loads(z.read(prefix + "resultado.json"))
            raw = z.read(prefix + "jogo.sav")
            expected.update((prefix + "resultado.json", prefix + "jogo.sav"))
            assert log["save"] == sha256(raw).hexdigest()
            battery(raw, initial, home, bedroom, ref["before"]["map"][1:])
            for label, (pos, active) in stages.items():
                name = NAMES[divmod(active, 256)]
                ptr = list(unpack_from("<3I", data, map_header(data, active)))
                assert log[label] == dict(pos=pos, ativo=name, ponteiros=ptr), (ed, home, label)
                filename = prefix + label + ".png"
                expected.add(filename)
                with Image.open(BytesIO(z.read(filename))) as img:
                    assert img.format == "PNG" and img.size == (240, 160)
                    img.load()
                    assert len(img.getcolors(38400)) > 8
            covered.update((log["sala"]["ativo"], log["quarto"]["ativo"]))
        assert sorted(z.namelist()) == sorted(expected)
    assert covered == pending(ed)
    print(f"{ed} · {len(covered)} IDs · {len(HOUSES)} saves · {7 * len(HOUSES)} capturas")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Execute sem -O para manter as verificações.")
    for edition in ROMS:
        verify(edition, Path(sys.argv[1]) if len(sys.argv) > 1 else HERE)
