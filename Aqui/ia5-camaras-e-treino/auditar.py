"""Read the released Gen 1–4 cartridges, their chamber events and the actual AREA and shop tables."""

import argparse
import csv
import gzip
import hashlib
import json
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE = 0x08000000
CHAMBERS = ROOT / "docs/design/legendary-chambers-review/compiled-c-v8/rooms.json.gz"
MANIFEST = ROOT / "mods/hoenn/gen1-4-atlas-campaign/validation.json"
AREA_RECORD = struct.Struct("<HHBBBB")
WARP = struct.Struct("<hhBBBB")


def read_symbols(path):
    symbols = {}
    for line in path.read_text().splitlines():
        fields = line.split()
        if len(fields) == 3 and fields[0][:2] in ("08", "09"):
            symbols[fields[2]] = int(fields[0], 16)
    return symbols


class Cartridge:
    def __init__(self, path, edition, symbols):
        self.rom = path.read_bytes()
        self.symbols = symbols
        expected = json.loads(MANIFEST.read_text())["editions"][edition]["rom_sha256"]
        if hashlib.sha256(self.rom).hexdigest() != expected:
            raise ValueError(f"ROM {edition} difere da campanha auditada")
        self.map_ids = {}
        groups = symbols["gMapGroups"]
        first = self.word(groups)
        # The complete map group arrays end immediately before the group directory.
        group = 0
        while first < groups:
            following = self.word(groups + 4 * (group + 1))
            if not first < following < groups:
                following = groups
            for index, address in enumerate(range(first, following, 4)):
                self.map_ids[self.word(address)] = (group, index)
            group += 1
            first = following

    def word(self, address):
        return struct.unpack_from("<I", self.rom, address - BASE)[0]

    def events(self, name):
        return self.word(self.symbols[name] + 4) - BASE

    def warps(self, name):
        events = self.events(name)
        table = self.word(BASE + events + 8) - BASE
        return [WARP.unpack_from(self.rom, table + i * WARP.size) for i in range(self.rom[events + 1])]

    def terrain(self, name):
        layout = self.word(self.symbols[name])
        width, height = struct.unpack_from("<II", self.rom, layout - BASE)
        offset = self.word(layout + 12) - BASE
        return width, height, struct.unpack_from(f"<{width * height}H", self.rom, offset)

    def stock(self, label):
        position = self.symbols[label] - BASE
        result = []
        while item := struct.unpack_from("<H", self.rom, position)[0]:
            result.append(item)
            position += 2
        return result


def rows():
    rooms = json.loads(gzip.decompress(CHAMBERS.read_bytes()))["rooms"]
    with (ROOT / "Aqui/redistribuicao-mapas-gen1-4.tsv").open() as f:
        assigned = {
            r["map_id"] for r in csv.DictReader(f, delimiter="\t") if r["responsavel_atual"] == "IA 5"
        }
    assert assigned == {"MAP_" + r["room"].upper() for r in rooms}
    return sorted(rooms, key=lambda r: r["national_dex"])


def id_text(pair):
    return ".".join(map(str, pair))


def audit_chambers(cart):
    rom, sym = cart.rom, cart.symbols
    # ELF size of the array in the authenticated build (nm -S).
    start = sym["sWorldDexLocations"]
    end = start + 0x4F58
    entries = list(AREA_RECORD.iter_unpack(rom[start - BASE : end - BASE]))
    assert struct.unpack_from("<H", rom, sym["gJourneyBuildRules"] - BASE)[0] == 493
    result = []
    for room in rows():
        dex, name, parent = room["national_dex"], room["room"], room["parent"]
        rid, pid = (cart.map_ids[sym[n]] for n in (name, parent))
        entrance = cart.warps(parent)[room["parent_warp"]]
        (back,) = cart.warps(name)
        assert entrance[:2] == tuple(room["entrance"]) and entrance[3:] == (0, rid[1], rid[0])
        assert back[:2] == tuple(room["exit"]) and back[3:] == (room["parent_warp"], pid[1], pid[0])
        ev = cart.events(name)
        objects = cart.word(BASE + ev + 4)
        (actor,) = (
            objects + 24 * i
            for i in range(rom[ev])
            if cart.word(objects + 24 * i + 16) == sym[room["script"]]
        )
        script = cart.word(actor + 16)
        assert script == sym[room["script"]]
        obj = actor - BASE
        assert struct.unpack_from("<hh", rom, obj + 4) == tuple(room["position"])
        # Species IDs are internal. Read the ID passed to JourneySpecialStatus before consulting AREA.
        code = script - BASE
        assert rom[code : code + 5] == bytes.fromhex("6a5a160480")
        species = struct.unpack_from("<H", rom, code + 5)[0]
        assert rom[code + 7] == 0x23 and cart.word(script + 8) == sym["JourneySpecialStatus"] | 1
        fixed = [
            (mid, x, y, cap) for mon, mid, x, y, static, cap in entries if mon == species and static
        ]
        allowed = dex <= 493 and dex != 489
        markers = [(mid, x, y) for mid, x, y, cap in fixed if cap in (0, 4)] if dex <= 493 else []
        expected = rid[0] * 256 + rid[1]
        assert (expected in [mid for mid, x, y in markers]) == allowed, (dex, markers)
        result.append(
            dict(
                dex=dex,
                especie=room["species"][8:],
                sala=name,
                id_sala=id_text(rid),
                entrada=parent,
                id_entrada=id_text(pid),
                porta=",".join(map(str, entrance[:2])),
                retorno=",".join(map(str, back[:2])),
                flag=f"0x{struct.unpack_from('<H', rom, obj + 20)[0]:04x}",
                area_gen14="|".join(f"{mid // 256}.{mid % 256}@{x},{y}" for mid, x, y in markers) or "—",
                encontro="ovo" if dex == 489 else "câmara" if allowed else "fora da geração",
            )
        )
    return result


def audit_items(cart):
    by_function = {
        address: name
        for name, address in cart.symbols.items()
        if name.startswith(("ItemUseOutOfBattle_", "gItemEffect_"))
    }
    lily = cart.stock("LilycoveCity_DepartmentStore_3F_Pokemart_Vitamins")
    frontier = [i for group in range(5) for i in cart.stock(f"JourneyCompetitive_Stock{group}")]
    assert len(set(frontier)) == len(frontier) == 71
    assert set(lily) == set(range(65, 71)) and {133, 134, *range(73, 79)} <= set(frontier)
    groups = [
        (65, "HP Up|Protein|Iron|Calcium|Zinc|Carbos"),
        (73, "Health|Muscle|Resist|Genius|Clever|Swift"),
        (133, "Bottle Cap|Gold Bottle Cap"),
        (534, "Pomeg|Kelpsy|Qualot|Hondew|Grepa|Tamato"),
        (806, "Health|Muscle|Resist|Genius|Clever|Swift|Fresh-Start"),
    ]
    items = []
    for first, names in groups:
        for i, name in enumerate(names.split("|"), first):
            at = cart.symbols["gItemsInfo"] + i * 48
            suffix = {73: " Feather", 534: " Berry", 806: " Mochi"}.get(first, "")
            items.append(
                dict(
                    id=i,
                    item=name + suffix,
                    preco_base=cart.word(at),
                    uso_na_bolsa=by_function[cart.word(at + 8) & ~1],
                    efeito=by_function.get(cart.word(at + 16), "—"),
                    estoque_auditado="Lilycove 3F"
                    if i in lily
                    else "Battle Frontier"
                    if i in frontier
                    else "—",
                )
            )
    return items


def write_tsv(path, data):
    with path.open("w") as handle:
        writer = csv.DictWriter(handle, fieldnames=data[0], delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(data)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("normal", "hard", "symbols", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    symbols = read_symbols(args.symbols)
    normal = Cartridge(args.normal, "Normal", symbols)
    hard = Cartridge(args.hard, "Hard", symbols)
    args.output.mkdir(parents=True, exist_ok=True)
    for func, name in [(audit_chambers, "camaras"), (audit_items, "itens")]:
        data = func(normal)
        assert data == func(hard), name
        write_tsv(args.output / (name + ".tsv"), data)
