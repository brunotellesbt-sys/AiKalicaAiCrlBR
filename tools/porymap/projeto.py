"""Projeto isolado para a edição de uma grade no Porymap 6.3.1."""

import json
from pathlib import Path
from struct import pack


HERE = Path(__file__).resolve().parent
GRID = Path("data/layouts/Oficina/map.bin")


def write(root, name, value):
    path = root / name
    path.parent.mkdir(parents=True, exist_ok=True)
    if isinstance(value, (bytes, bytearray)):
        path.write_bytes(value)
    elif isinstance(value, str):
        path.write_text(value, encoding="utf-8")
    else:
        path.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")


def project(root, width, height, blocks, border, frlg=False, border_size=(2, 2)):
    bw, bh = border_size
    if len(blocks) != 2 * width * height or len(border) != 2 * bw * bh:
        raise ValueError("Tamanho de grade ou borda inválido")
    root.mkdir(parents=True, exist_ok=False)
    version = "pokefirered" if frlg else "pokeemerald"
    write(
        root,
        "porymap.project.cfg",
        f"base_game_version={version}\n"
        "default_primary_tileset=gTileset_Base\ndefault_secondary_tileset=gTileset_Local\n",
    )
    write(
        root, "porymap.user.cfg", "recent_map_or_layout=Oficina\nuse_encounter_json=0\n"
    )
    write(
        root,
        "data/maps/map_groups.json",
        {"group_order": ["gMapGroup_Oficina"], "gMapGroup_Oficina": ["Oficina"]},
    )
    write(
        root,
        "data/maps/Oficina/map.json",
        {
            "id": "MAP_OFICINA",
            "name": "Oficina",
            "layout": "LAYOUT_OFICINA",
            "music": "MUS_DUMMY",
            "region_map_section": "MAPSEC_OFICINA",
            "requires_flash": False,
            "weather": "WEATHER_NONE",
            "map_type": "MAP_TYPE_INDOOR",
            "allow_cycling": False,
            "allow_escaping": False,
            "allow_running": True,
            "show_map_name": False,
            "battle_scene": "MAP_BATTLE_SCENE_NORMAL",
            "connections": None,
            "object_events": [],
            "warp_events": [],
            "coord_events": [],
            "bg_events": [],
        },
    )
    write(
        root,
        "data/layouts/layouts.json",
        {
            "layouts_table_label": "gMapLayouts",
            "layouts": [
                {
                    "id": "LAYOUT_OFICINA",
                    "name": "Oficina_Layout",
                    "width": width,
                    "height": height,
                    "border_width": bw,
                    "border_height": bh,
                    "primary_tileset": "gTileset_Base",
                    "secondary_tileset": "gTileset_Local",
                    "border_filepath": "data/layouts/Oficina/border.bin",
                    "blockdata_filepath": GRID.as_posix(),
                }
            ],
        },
    )
    write(root, GRID, blocks)
    write(root, GRID.with_name("border.bin"), border)
    write(root, "src/data/heal_locations.json", {"heal_locations": []})
    write(
        root,
        "src/data/region_map/region_map_sections.json",
        {
            "map_sections": [
                {
                    "id": "MAPSEC_OFICINA",
                    "name": "Oficina",
                    "x": 0,
                    "y": 0,
                    "width": 1,
                    "height": 1,
                }
            ]
        },
    )
    write(
        root,
        "src/data/tilesets/headers.h",
        """const struct Tileset gTileset_Base = {
    .isCompressed = TRUE,
    .isSecondary = FALSE,
};
const struct Tileset gTileset_Local = {
    .isCompressed = TRUE,
    .isSecondary = TRUE,
};
""",
    )
    cut = 640 if frlg else 512
    write(
        root,
        "include/fieldmap.h",
        f"""#define NUM_TILES_IN_PRIMARY {cut}
#define NUM_METATILES_IN_PRIMARY {cut}
#define NUM_TILES_TOTAL 1024
#define NUM_PALS_IN_PRIMARY {7 if frlg else 6}
#define NUM_PALS_TOTAL 13
#define NUM_TILES_PER_METATILE 8
#define MAX_MAP_DATA_SIZE 65536
#define MAP_OFFSET_W 15
#define MAP_OFFSET_H 14
""",
    )
    write(
        root,
        "include/global.fieldmap.h",
        """#define MAPGRID_METATILE_ID_MASK 0x03FF
#define MAPGRID_COLLISION_MASK 0x0C00
#define MAPGRID_ELEVATION_MASK 0xF000
""",
    )
    write(
        root,
        "src/event_object_movement.c",
        "const u8 gInitialMovementTypeFacingDirections[] = { [MOVEMENT_TYPE_NONE] = DIR_SOUTH };\n",
    )
    write(
        root,
        "include/constants/global.h",
        "#define FALSE 0\n#define TRUE 1\n#define OBJECT_EVENT_TEMPLATES_COUNT 64\n",
    )
    for name, defs in {
        "map_types": "MAP_TYPE_INDOOR MAP_BATTLE_SCENE_NORMAL",
        "weather": "WEATHER_NONE",
        "songs": "MUS_DUMMY",
        "items": "ITEM_NONE",
        "flags": "FLAG_NONE",
        "vars": "VAR_NONE",
        "event_object_movement": "MOVEMENT_TYPE_NONE",
        "event_objects": "OBJ_EVENT_GFX_NONE",
        "secret_bases": "SECRET_BASE_NONE_0",
        "event_bg": "BG_EVENT_PLAYER_FACING_ANY",
        "trainer_types": "TRAINER_TYPE_NONE",
        "metatile_behaviors": "MB_NORMAL",
    }.items():
        write(
            root,
            f"include/constants/{name}.h",
            "".join(f"#define {key} {i}\n" for i, key in enumerate(defs.split())),
        )


def demo(root):
    from PIL import Image

    # Projeto próprio. Nenhuma leitura de ROM.
    grid = b"".join(
        pack("<H", 0x3401 if x in (0, 11) or y in (0, 9) else 0x3002)
        for y in range(10)
        for x in range(12)
    )
    project(root, 12, 10, grid, pack("<4H", 1, 1, 1, 1))
    for folder in ("primary/base", "secondary/local"):
        rel = Path("data/tilesets") / folder
        write(
            root,
            rel / "metatiles.bin",
            b"".join(pack("<8H", i, i, i, i, 0, 0, 0, 0) for i in range(4)),
        )
        write(root, rel / "metatile_attributes.bin", bytes(8))
        image = Image.new("P", (128, 8))
        colors = [(0, 0, 0), (36, 59, 78), (234, 218, 166), (40, 176, 151)] + [
            (0, 0, 0)
        ] * 12
        image.putpalette(bytes(n for rgb in colors for n in rgb))
        image.putdata([x // 8 for y in range(8) for x in range(128)])
        image.save(root / rel / "tiles.png", bits=4)
        pal = "JASC-PAL\n0100\n16\n" + "".join(f"{r} {g} {b}\n" for r, g, b in colors)
        for i in range(16):
            write(root, rel / f"palettes/{i:02d}.pal", pal)
