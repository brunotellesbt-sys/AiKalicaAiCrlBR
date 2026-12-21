"""Regressões de campo do #234 na dupla de distribuição."""

import hashlib
import json
from pathlib import Path
from runpy import run_path
import struct
import sys
import unittest
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[2]
PACK = ROOT / "mods/hoenn/gen1-4-pallet-rota115"
PROOF = ROOT / "Aqui/provas-ia2-gen1-4/alerta-234"
V13 = ROOT / "Aqui/alerta-visual-234/ia1/v13"
sys.path.insert(0, str(V13))
from triagem import inspect as survey
from gen1_4_downloads import CURRENT

M = run_path(str(PACK / "montar.py"))
ROWS = json.loads((PACK / "manifest.json").read_bytes())


def digest(data):
    return hashlib.sha256(data).hexdigest()


def at(data, room, x, y):
    w, h, grid = M["terrain"](data, *room)
    if not (0 <= x < w and 0 <= y < h):
        raise ValueError((room, x, y))
    return grid + 2 * (w * y + x)


def verify(data):
    audit = survey(data)
    if audit["incompletas"] or audit["divisas"] or len(audit["completas"]) < 7:
        raise ValueError("Rocha incompleta")
    if audit["saidas_nivel_zero"] or any(p[:2] == [37, 56] for p in audit["margens"]):
        raise ValueError("Rever saída de Water Path")
    if struct.unpack_from("<I", data, M["deck_attribute"](data))[0] != 0x20000071:
        raise ValueError("Camada do tablado")
    for room, x, y, _, expected in M["edits"]():
        # Em J481, o #329 liberou a passagem sob as copas completas.
        if room == (37, 0) and y == 29 and 18 <= x <= 23:
            expected = 0x300E + x % 2
        if struct.unpack_from("<H", data, at(data, room, x, y))[0] != expected:
            raise ValueError((room, x, y))
    if struct.unpack_from("<H", data, at(data, (37, 0), 18, 25))[0] != 0x32DA:
        raise ValueError("Perda do piso sólido do porto")
    return audit


class Coast(unittest.TestCase):
    def test_pair_and_build(self):
        for ed, row in ROWS.items():
            raw = (ROOT / "roms" / f"Pokemon-Journey-Gen1-4-{ed}.gba").read_bytes()
            audit = verify(raw)
            start = M["START"]
            table = M["cache_table"]()
            if ROOT / CURRENT != PACK / "manifest.json":
                table = table[:-2]  # A extensão da costa ocupa o antigo terminador.
            self.assertEqual(digest(raw[start : start + M["SIZE"]]), M["CODE_SHA"])
            self.assertEqual(
                raw[start + M["SIZE"] : start + M["SIZE"] + len(table)], table
            )
            hook = M["HOOK"]
            self.assertEqual(raw[hook : hook + 4], M["thumb_pointer"](start))
            if ROOT / CURRENT != PACK / "manifest.json":
                continue
            self.assertEqual(
                audit, json.loads((PROOF / f"inventario-{ed}.json").read_bytes())
            )
            previous = bytearray(raw)
            for room, x, y, old, _ in M["edits"]():
                struct.pack_into("<H", previous, at(raw, room, x, y), old)
            struct.pack_into("<I", previous, M["deck_attribute"](raw), 0x71)
            previous[hook : hook + 4] = M["thumb_pointer"](M["PREVIOUS"])
            length = M["SIZE"] + len(table)
            previous[start : start + length] = bytes(length)
            self.assertEqual(digest(previous), row["parent_sha256"])
            self.assertEqual(M["install"](bytes(previous), ed), raw)
            with self.assertRaises(ValueError):
                M["install"](raw, ed)
            before = survey(previous)
            self.assertEqual(len(before["incompletas"]), 2)
            self.assertEqual(len(before["saidas_nivel_zero"]), 2)
            self.assertEqual(before["completas"], audit["completas"])

            # O #247 usa o início da cadeia e dois bancos para os ginásios.
            # A montagem de campo deve funcionar com essas regiões ocupadas.
            for offset in (0x151292, 0x4F0000, 0x4F1000):
                previous[offset] ^= 0xFF
            code = raw[start : start + M["SIZE"]]
            combined = bytearray(M["transform"](previous, code))
            for offset in (0x151292, 0x4F0000, 0x4F1000):
                combined[offset] ^= 0xFF
            self.assertEqual(combined, raw)
            previous[start + 0x3FF] = 1
            with self.assertRaisesRegex(ValueError, "Espaço ocupado"):
                M["transform"](previous, code)
            previous[start + 0x3FF] = 0
            previous[hook] ^= 1
            with self.assertRaisesRegex(ValueError, "Continue incompatível"):
                M["transform"](previous, code)

    def test_reject_regressions(self):
        buf = bytearray((ROOT / "roms/Pokemon-Journey-Gen1-4-Normal.gba").read_bytes())
        for room, x, y, old in [
            ((0, 30), 7, 42, 0x749),
            ((0, 30), 2, 48, 0x751),
            ((37, 0), 13, 27, 0x340F),
            ((37, 0), 18, 29, 0x3426),
            ((37, 0), 18, 25, 0x3305),
            ((37, 0), 18, 25, 0xF305),
            ((37, 0), 18, 29, 0x0416),
            ((37, 0), 18, 29, 0x040E),
            ((37, 56), 15, 8, 0x11),
            ((37, 56), 18, 19, 0x09),
        ]:
            pos = at(buf, room, x, y)
            saved = buf[pos : pos + 2]
            struct.pack_into("<H", buf, pos, old)
            with self.assertRaises(ValueError):
                verify(buf)
            buf[pos : pos + 2] = saved
        struct.pack_into("<I", buf, M["deck_attribute"](buf), 0x71)
        with self.assertRaisesRegex(ValueError, "tablado"):
            verify(buf)

    def test_native_proofs(self):
        with ZipFile(PROOF / "provas.zip") as z:
            self.assertIsNone(z.testzip())
            for ed, row in ROWS.items():
                for section in ("campo", "divisas"):
                    prefix = f"{ed}/{section}/"
                    data = json.loads(z.read(prefix + section + ".json"))
                    for case, record in data.items():
                        old = case.startswith("origem-") or case.endswith(
                            ("-original", "-base", "-antigo", "-antigas")
                        )
                        self.assertEqual(
                            record["rom"],
                            row["parent_sha256" if old else "rom_sha256"],
                            case,
                        )
                        for img in record.get("imagens", record.get("quadros", [])):
                            self.assertEqual(
                                digest(z.read(prefix + img["arquivo"])), img["sha256"]
                            )
                        for save in record.get("saves", []):
                            self.assertEqual(
                                digest(z.read(prefix + save["arquivo"])),
                                save["save_sha256"],
                            )
                    if section == "campo":
                        for tag in ("03", "12", "pe", "surf"):
                            source = data[
                                tag + ("-original" if tag in ("03", "12") else "-base")
                            ]
                            self.assertEqual(
                                data[tag + "-migrado"]["save"],
                                source["saves"][0]["save_sha256"],
                            )
                        for x in (15, 18):
                            self.assertEqual(
                                data[f"antigo-{x}"]["save"], data[f"origem-{x}"]["save"]
                            )
                        self.assertEqual(data["caminho"]["passos"][0][3], [13, 27])
                        self.assertIn([76, 41], [s[2] for s in data["pe"]["passos"]])
                    else:
                        self.assertEqual(len(data), 6)
                        self.assertEqual(sum(k.startswith("divisa-") for k in data), 3)
                prefix = f"{ed}/legacy/"
                legacy = json.loads(z.read(prefix + "legado.json"))
                self.assertEqual(legacy["rom"], row["rom_sha256"])
                self.assertEqual(legacy["base"], row["parent_sha256"])
                self.assertEqual(len(legacy["legado"]), 12)
                self.assertEqual(len(legacy["perfis"]), 8)
                resumes = dict(legacy["legado"])
                for case, pair in legacy["perfis"].items():
                    start, end = pair["antes"], pair["depois"]
                    saved = start["saves"][0]
                    self.assertEqual(saved["save_sha256"], end["save"])
                    self.assertEqual(saved["surf"], case.endswith("-terra"))
                    self.assertEqual(saved["progresso"], end["saves"][0]["progresso"])
                    self.assertEqual(saved["depois_continue"], end["imagens"][0]["xy"])
                    resumes[case] = end
                for case, record in resumes.items():
                    water = (
                        case.endswith("-mar")
                        if case.startswith("heroi-")
                        else not case.startswith("terra-")
                    )
                    self.assertEqual(record["imagens"][0]["surf"], water, case)
                    self.assertFalse(record["saves"][0]["surf"], case)
                    for frame in record["imagens"]:
                        self.assertEqual(
                            digest(z.read(prefix + frame["arquivo"])), frame["sha256"]
                        )
                    for save in record["saves"]:
                        self.assertEqual(
                            digest(z.read(prefix + save["arquivo"])),
                            save["save_sha256"],
                        )
                for lane in ("Pallet", "115-mar", "115-terra"):
                    filename = f"{ed}/habitats/{lane}"
                    record = json.loads(z.read(filename + ".json"))
                    self.assertEqual(record["rom"], row["rom_sha256"])
                    self.assertEqual(record["retorno"][-1], record["inicio"][0])
                    self.assertEqual(digest(z.read(filename + ".sav")), record["save"])


if __name__ == "__main__":
    unittest.main()
