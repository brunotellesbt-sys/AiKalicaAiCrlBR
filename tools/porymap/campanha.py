"""Ler os mapas ativos e as tabelas da Gen 1–4 diretamente nos dois cartuchos."""

from collections import Counter, defaultdict
import csv
from pathlib import Path
from struct import iter_unpack, unpack_from

from bancos import export_banks, symbols
from mapa import ROOT, map_headers, pointer, read, terrain

INDEX = Path(__file__).with_name("mapas.tsv")
EVENTS = {"object_events": 24, "warp_events": 8, "coord_events": 16, "bg_events": 12}
DIRECTIONS = ("", "down", "up", "left", "right", "dive", "emerge")
RATES = {
    "land_mons": [20, 20, 10, 10, 10, 10, 5, 5, 4, 4, 1, 1],
    "water_mons": [60, 30, 5, 4, 1],
    "rock_smash_mons": [60, 30, 5, 4, 1],
    "fishing_mons": [70, 30, 60, 20, 20, 40, 40, 15, 4, 1],
}
FILES = {
    "MUS": "songs", "MAP_TYPE": "map_types", "MAP_BATTLE_SCENE": "map_types",
    "WEATHER": "weather", "COORD_EVENT_WEATHER": "weather",
    "FLAG": "flags", "VAR": "vars", "ITEM": "items", "TRAINER_TYPE": "trainer_types",
    "OBJ_EVENT_GFX": "event_objects", "MOVEMENT_TYPE": "event_object_movement",
    "BG_EVENT_PLAYER_FACING": "event_bg", "SECRET_BASE": "secret_bases", "SPECIES": "species",
}


def registry():
    with INDEX.open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    index = {(int(r["grupo"]), int(r["numero"])): r["mapa"] for r in rows}
    ids = {r["mapa"]: r["id"] for r in rows}
    if len({s.lower() for s in index.values()}) != len(rows):
        raise ValueError("Nomes ou índices de mapa repetidos")
    return index, {k: ids[name] for k, name in index.items()}


def address(value):
    return f"JourneyScript_{value:08X}" if value else "NULL"


class Campaign:
    def __init__(self, data):
        self.data = data
        self.names, self.ids = registry()
        self.headers = {(g, n): h for g, n, h in map_headers(data)}
        # Os 24 slots legados apontam a Petalburg só para leitura de saves.
        legacy = [(25, i) for i in range(24)]
        if all(self.headers.get(k) == self.headers[0, 0] for k in legacy):
            for k in legacy:
                del self.headers[k], self.names[k], self.ids[k]
        if (96, 112) not in self.headers:
            for n in range(112, 116):
                self.names.pop((96, n), None)
                self.ids.pop((96, n), None)
        if (96, 110) not in self.headers:
            for n in (110, 111):
                self.names.pop((96, n), None)
                self.ids.pop((96, n), None)
        if (96, 108) not in self.headers:
            for n in (108, 109):
                self.names.pop((96, n), None)
                self.ids.pop((96, n), None)
        if (96, 98) not in self.headers:
            for n in range(98, 108):
                self.names.pop((96, n), None)
                self.ids.pop((96, n), None)
        if (96, 96) not in self.headers:
            for n in (96, 97):
                self.names.pop((96, n), None)
                self.ids.pop((96, n), None)
        if (96, 95) not in self.headers:
            self.names.pop((96, 95), None)
            self.ids.pop((96, 95), None)
        # Nas versões anteriores só existem os mapas até o mercado de Pallet.
        if (96, 14) not in self.headers:
            for n in range(14, 95):
                self.names.pop((96, n), None)
                self.ids.pop((96, n), None)
        if (96, 13) not in self.headers:
            self.names.pop((96, 13), None)
            self.ids.pop((96, 13), None)
        if (96, 12) not in self.headers:
            self.names.pop((96, 12), None)
            self.ids.pop((96, 12), None)
        if (96, 11) not in self.headers:
            self.names.pop((96, 11), None)
            self.ids.pop((96, 11), None)
        # A campanha da foz antecede a inclusão do canal de Celadon.
        if (96, 8) in self.headers and (96, 9) not in self.headers:
            self.names.pop((96, 9), None)
            self.ids.pop((96, 9), None)
            self.names.pop((96, 10), None)
            self.ids.pop((96, 10), None)
        if self.headers.keys() != self.names.keys():
            raise ValueError("Atualize os nomes com os grupos ativos")
        if len(set(self.ids.values())) != len(self.ids):
            raise ValueError("IDs de mapa repetidos")
        self.defs = defaultdict(dict)
        self.lids = {}
        self.layouts = {}
        self.sections = {}
        self.count = Counter()
        self.offsets = {}
        table = pointer(data, 0x9B5EC)
        for key, h in self.headers.items():
            lid = unpack_from("<H", data, h + 18)[0]
            layout = pointer(data, h)
            if lid == 0 or pointer(data, table + (lid - 1) * 4) != layout:
                raise ValueError(f"Layout ativo divergente em {key}")
            self.lids[key] = lid
            self.layouts[lid] = layout
        self.banks, self.resources, self.limits = export_banks(data, self.layouts)

    def label(self, prefix, value):
        token = f"{prefix}_{value}"
        self.defs[FILES[prefix]][token] = value
        return token

    def event(self, kind, p):
        d, label = self.data, self.label
        if kind == "object_events":
            local, gfx, clone, x, y, z, move, radius, trainer, sight, code, flag = unpack_from(
                "<BHBhhBBBxHHIH", d, p)
            obj = dict(graphics_id=label("OBJ_EVENT_GFX", gfx), x=x, y=y,
                       journey_local_id=local)
            if clone == 255:
                return dict(obj, type="clone", target_local_id=str(z),
                            target_map=self.ids[sight, trainer])
            if clone:
                raise ValueError(f"Objeto desconhecido em {p:#x}")
            return dict(obj, type="object", elevation=z, movement_type=label("MOVEMENT_TYPE", move),
                        movement_range_x=radius & 15, movement_range_y=radius >> 4,
                        trainer_type=label("TRAINER_TYPE", trainer),
                        trainer_sight_or_berry_tree_id=str(sight), script=address(code),
                        flag=label("FLAG", flag))
        x, y, z = unpack_from("<hhB", d, p)
        obj = dict(x=x, y=y, elevation=z)
        if kind == "warp_events":
            slot, n, g = unpack_from("<BBB", d, p + 5)
            dest = "MAP_DYNAMIC" if (g, n) == (127, 127) else self.ids[g, n]
            return dict(obj, dest_map=dest, dest_warp_id=str(slot))
        if kind == "coord_events":
            var, value, code = unpack_from("<HHxxI", d, p + 6)
            if not code:
                return dict(obj, type="weather", weather=label("COORD_EVENT_WEATHER", var))
            return dict(obj, type="trigger", var=label("VAR", var),
                        var_value=str(value), script=address(code))
        facing, value = unpack_from("<BxxI", d, p + 5)
        if facing == 7:
            return dict(obj, type="hidden_item", item=label("ITEM", value & 2047),
                        flag=label("FLAG", (value >> 11) & 8191),
                        quantity=(value >> 24) & 127, underfoot=bool(value >> 31))
        if facing == 8:
            return dict(obj, type="secret_base", secret_base_id=label("SECRET_BASE", value))
        return dict(obj, type="sign", player_facing_dir=label("BG_EVENT_PLAYER_FACING", facing),
                    script=address(value))

    def map(self, key):
        d, h = self.data, self.headers[key]
        music, lid, section, flash, weather, mode, floor, flags, battle = unpack_from(
            "<HHBBBBbxBB", d, h + 16)
        sec = f"MAPSEC_{section}"
        self.sections.setdefault(section, {"id": sec, "name": self.names[key]})
        links = []
        if unpack_from("<I", d, h + 12)[0]:
            con = pointer(d, h + 12)
            for i in range(unpack_from("<I", d, con)[0]):
                off = pointer(d, con + 4) + 12 * i
                direction, delta, g, n = unpack_from("<IiBB", d, off)
                links.append(dict(direction=DIRECTIONS[direction], offset=delta, map=self.ids[g, n]))
        self.count["connections"] += len(links)
        result = dict(id=self.ids[key], name=self.names[key], layout=f"LAYOUT_J{lid}",
                      music=self.label("MUS", music), region_map_section=sec,
                      requires_flash=bool(flash), weather=self.label("WEATHER", weather),
                      map_type=self.label("MAP_TYPE", mode), floor_number=floor,
                      allow_cycling=bool(flags & 1), allow_escaping=bool(flags & 2),
                      allow_running=bool(flags & 4), show_map_name=bool(flags & 8),
                      battle_scene=self.label("MAP_BATTLE_SCENE", battle),
                      connections=links or None,
                      journey_map_scripts=address(unpack_from("<I", d, h + 8)[0]))
        events = pointer(d, h + 4)
        for i, (kind, size) in enumerate(EVENTS.items()):
            entries = [pointer(d, events + 4 + 4 * i) + j * size for j in range(d[events + i])]
            self.offsets[key, kind] = entries
            self.count[kind] += len(entries)
            result[kind] = [self.event(kind, p) for p in entries]
        return result

    def layout(self, lid):
        w, h, grid, border, fr, (bw, bh) = terrain(self.data, self.layouts[lid])
        folder = f"data/layouts/J{lid}"
        info = dict(id=f"LAYOUT_J{lid}", name=f"J{lid}_Layout", width=w, height=h,
                    border_width=bw, border_height=bh, primary_tileset=self.banks[lid, 0],
                    secondary_tileset=self.banks[lid, 1], border_filepath=folder + "/border.bin",
                    blockdata_filepath=folder + "/map.bin")
        return info, grid, border, fr

    def wild(self):
        fields = [dict(type=k, encounter_rates=r) for k, r in RATES.items()]
        fields[-1]["groups"] = dict(old_rod=[0, 1], good_rod=[2, 3, 4], super_rod=[5, 6, 7, 8, 9])
        table, = [(addr, size) for addr, (name, size) in symbols().items()
                  if name == "gWildMonHeaders"]
        entries = []
        for i, (g, n, *types) in enumerate(iter_unpack("<BBxx20I", read(self.data, *table))):
            if (g, n) == (255, 255):
                break
            if any(types[4:]):
                raise ValueError("Novo período ou método de encontro")
            entry = dict(map=self.ids[g, n], base_label=f"gJourneyWild{i}")
            for (name, rates), addr in zip(RATES.items(), types[:4], strict=True):
                if not addr:
                    continue
                info = addr - 0x08000000
                raw = read(self.data, pointer(self.data, info + 4), 4 * len(rates))
                mons = [dict(min_level=a, max_level=b, species=self.label("SPECIES", s))
                        for a, b, s in iter_unpack("<BBH", raw)]
                entry[name] = dict(encounter_rate=self.data[info], mons=mons)
            entries.append(entry)
        self.count["wild_headers"] = len(entries)
        return dict(wild_encounter_groups=[dict(label="gWildMonHeaders", for_maps=True,
                                                fields=fields, encounters=entries)])

    def pools(self):
        # A campanha filtra os encontros básicos em tempo de execução.
        for addr, (name, size) in symbols().items():
            if name in ("sJourneyWildPools", "sJourneyGeneration4Pools"):
                pools = []
                for mid, area, count, *ids in iter_unpack("<HBB24H", read(self.data, addr, size)):
                    if count > 24:
                        raise ValueError("Quantidade de espécies inválida")
                    pools.append(dict(map=self.ids[mid >> 8, mid & 255], area=area, species=ids[:count]))
                self.count[name] = len(pools)
                yield name, pools

    def heals(self):
        points = []
        # Os endereços vêm dos próprios leitores do jogo. A tabela anterior à
        # rua norte tem 42 pontos e a versão com Circuit Town tem mais um.
        spots = pointer(self.data, 0x15FCDC)
        centers = pointer(self.data, 0x15FE78)
        healers = pointer(self.data, 0x15FE74)
        count = self.data[0x15FCBA]
        if count != (43 if (96, 98) in self.headers else 42):
            raise ValueError("Número inesperado de pontos de retorno")
        for i in range(count):
            g, n, x, y = unpack_from("<BBHH", self.data, spots + 8 * i)
            a, b, u, v = unpack_from("<HHHH", self.data, centers + 8 * i)
            points.append(dict(id=f"HEAL_LOCATION_J{i+1}", map=self.ids[g, n], x=x, y=y,
                               respawn_map=self.ids.get((a, b), f"MAP_{a}_{b}"),
                               respawn_npc=str(self.data[healers + i]), respawn_x=u, respawn_y=v))
        return dict(heal_locations=points)
