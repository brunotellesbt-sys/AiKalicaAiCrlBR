"""Aplicar edições locais na ROM original. Conferir de novo cada arquivo exportável."""

import json
from struct import pack_into, unpack_from

from atlas_journey import patch_atlas
from campanha import Campaign, EVENTS
from mapa import edits, pointer, terrain


def integer(value, top):
    if type(value) is not int or not 0 <= value <= top:
        raise ValueError(f"Valor fora do intervalo 0..{top}")
    return value


def patch_events(data, game, key, saved):
    original = game.map(key)
    w, h = terrain(game.data, game.layouts[game.lids[key]])[:2]
    ids = {value: k for k, value in game.ids.items()}
    for kind in EVENTS:
        for before, after, p in zip(original[kind], saved[kind], game.offsets[key, kind], strict=True):
            if before == after:
                continue
            if (before["x"], before["y"]) != (after["x"], after["y"]):
                pos = p + (4 if kind == "object_events" else 0)
                pack_into("<hh", data, pos, integer(after["x"], w-1), integer(after["y"], h-1))
            if before.get("elevation") != after.get("elevation"):
                data[p + (8 if kind == "object_events" else 4)] = integer(after["elevation"], 15)
            if kind == "warp_events" and (after["dest_map"], after["dest_warp_id"]) != (
                    before["dest_map"], before["dest_warp_id"]):
                g, n = ids[after["dest_map"]]
                index = integer(int(after["dest_warp_id"]), 255)
                if index >= data[pointer(data, game.headers[g, n] + 4) + 1]:
                    raise ValueError("Destino de porta inexistente")
                pack_into("<BBB", data, p + 5, index, n, g)
            if kind == "object_events" and before["type"] == "object":
                if before["movement_type"] != after["movement_type"]:
                    # Apenas orientações fixas. Outros movimentos podem exigir raio e scripts.
                    fixed = {f"MOVEMENT_TYPE_{n}": n for n in range(7, 11)}
                    if before["movement_type"] not in fixed or after["movement_type"] not in fixed:
                        raise ValueError("Apenas troca de direção fixa")
                    data[p + 9] = fixed[after["movement_type"]]
                data[p + 10] = (integer(after["movement_range_x"], 15)
                                | integer(after["movement_range_y"], 15) << 4)
                pack_into("<H", data, p + 14, integer(int(after["trainer_sight_or_berry_tree_id"]), 65535))
    h = game.headers[key]
    flags = ("allow_cycling", "allow_escaping", "allow_running", "show_map_name")
    for bit, field in enumerate(flags):
        if type(saved[field]) is not bool:
            raise ValueError(field)
        if saved[field] != original[field]:
            data[h + 26] ^= 1 << bit
    for i, (old, new) in enumerate(zip(original["connections"] or [],
                                      saved["connections"] or [], strict=True)):
        if old != new:
            links = pointer(data, h + 12)
            pack_into("<i", data, pointer(data, links + 4) + i * 12 + 4, new["offset"])
    # A reexportação detecta também campos não aceitos e dados compartilhados.


def patch(source, folder, changes):
    game = Campaign(source)
    data = bytearray(source)
    paths = {f"data/maps/{name}/map.json": k for k, name in game.names.items()}
    for name in sorted(changes - patch_atlas(data, folder, changes)):
        file = folder / name
        if name in paths:
            patch_events(data, game, paths[name], json.loads(file.read_bytes()))
            continue
        if not name.startswith("data/layouts/") or file.name not in ("map.bin", "border.bin"):
            raise ValueError(f"{name} exige montagem específica e nova exportação")
        lid = int(file.parent.name.removeprefix("J"))
        layout = game.layouts[lid]
        grid = file.name == "map.bin"
        if grid and list(game.lids.values()).count(lid) > 1:
            raise ValueError(f"Grade J{lid} compartilhada. Isole o layout antes de editar.")
        origin = pointer(source, layout + (12 if grid else 8))
        w, _, tiles, edge, _, (bw, _) = terrain(source, layout)
        saved = file.read_bytes()
        # O projeto unificado contém preenchimento. Só aceitar blocos da ROM.
        cut, primary, secondary = game.limits[lid]
        for edit in edits(tiles if grid else edge, saved, w if grid else bw, cut, (primary, secondary)):
            at = origin + 2 * (edit["x"] + (w if grid else bw) * edit["y"])
            if unpack_from("<H", source, at)[0] != edit["antes"]:
                raise ValueError("Base inesperada")
            pack_into("<H", data, at, edit["depois"])
    return bytes(data)
