"""Projeto completo de mapas e sincronização com a Normal e a Hard da Gen 1–4."""

import argparse
from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from bancos import write_banks
from atlas_journey import export_atlas, verify_atlas
from campanha import Campaign, EVENTS, ROOT
from projeto import project, write
from objetos import frames, write_frames

EDITS = ("Normal", "Hard")
ARCHIVE = ROOT / "Porymap/Journey-Gen1-4.zip"
START = "JourneyRoute114Channel"


def filename(ed):
    return f"Pokemon-Journey-Gen1-4-{ed}.gba"


def pair(folder):
    sums = (folder / "SHA256SUMS").read_text().splitlines()
    result = {}
    for ed in EDITS:
        data = (folder / filename(ed)).read_bytes()
        if f"{sha256(data).hexdigest()}  {filename(ed)}" not in sums:
            raise ValueError(f"SHA256SUMS divergente para {ed}")
        result[ed] = data
    return result


def common(roms):
    normal, hard = (Campaign(roms[ed]) for ed in EDITS)
    if normal.resources != hard.resources or normal.headers.keys() != hard.headers.keys():
        raise ValueError("Bancos ou mapas diferentes entre edições")
    if normal.limits != hard.limits or normal.layouts.keys() != hard.layouts.keys():
        raise ValueError("Layouts divergentes")
    return normal, hard


def same(a, b, field):
    if a != b:
        raise ValueError(f"Normal e Hard divergem em {field}")
    return a


def script_index(row):
    """O Porymap procura scripts.inc ao carregar os eventos do mapa."""
    labels = {row["journey_map_scripts"]}
    labels.update(ev["script"] for kind in EVENTS for ev in row[kind] if "script" in ev)
    result = "@ Journey Gen 1-4 | Endereços na ROM. Código mantido pela montagem da campanha.\n"
    for label in sorted(labels - {"NULL"}):
        value = int(label.removeprefix("JourneyScript_"), 16)
        result += f".equ {label}, 0x{value:08X}\n"
    return result


def export(root, roms):
    normal, hard = common(roms)
    project(root, 1, 1, bytes(2), bytes(8))
    for area in ("maps", "layouts"):
        shutil.rmtree(root / "data" / area / "Oficina")
    primary, secondary = normal.banks[normal.lids[96, 8], 0], normal.banks[normal.lids[96, 8], 1]
    write(root, "porymap.project.cfg", f"""base_game_version=pokefirered
default_primary_tileset={primary}
default_secondary_tileset={secondary}
enable_event_weather_trigger=1
enable_event_secret_base={int((25, 0) in normal.names)}
enable_event_clone_object=1
use_custom_border_size=1
metatile_attributes_size=4
""")
    write(root, "porymap.user.cfg", f"recent_map_or_layout={START}\nuse_encounter_json=1\n")
    groups = defaultdict(list)
    catalog = {}
    for key in normal.headers:
        g, n = key
        name = normal.names[key]
        row = same(normal.map(key), hard.map(key), name)
        write(root, f"data/maps/{name}/map.json", row)
        write(root, f"data/maps/{name}/scripts.inc", script_index(row))
        groups[f"gMapGroup_J{g:02d}"].append(name)
        catalog[f"{g}.{n}"] = [name, normal.lids[key]]
    if (25, 0) not in normal.names:
        (root / "include/constants/secret_bases.h").unlink(missing_ok=True)
    write(root, "data/maps/map_groups.json", {"group_order": list(groups), **groups})
    layouts = []
    formats = {}
    for lid in sorted(normal.layouts):
        row, grid, border, fr = same(normal.layout(lid), hard.layout(lid), lid)
        write(root, row["blockdata_filepath"], grid)
        write(root, row["border_filepath"], border)
        layouts.append(row)
        formats[lid] = "FRLG" if fr else "Emerald"
    write(root, "data/layouts/layouts.json", dict(layouts_table_label="gMapLayouts", layouts=layouts))
    write_banks(root, normal.resources)
    export_atlas(root, roms, write)
    write(root, "include/constants/metatile_behaviors.h",
          Path(__file__).with_name("metatile_behaviors.h").read_bytes())
    sprites = same(dict(frames(normal)), dict(frames(hard)), "gráficos de campo")
    write_frames(root, sprites)
    normal.count["sprites"] = len(sprites)
    write(root, "src/data/region_map/region_map_sections.json",
          dict(map_sections=[normal.sections[k] for k in sorted(normal.sections)]))
    write(root, "src/data/heal_locations.json", same(normal.heals(), hard.heals(), "cura"))
    write(root, "src/data/wild_encounters.json", same(normal.wild(), hard.wild(), "encontros"))
    for name, data in same(dict(normal.pools()), dict(hard.pools()), "famílias").items():
        write(root, f"journey/{name}.json", data)
    for name, constants in normal.defs.items():
        write(root, f"include/constants/{name}.h", "".join(
            f"#define {k} {v}\n" for k, v in sorted(constants.items())))
    write(root, "src/event_object_movement.c",
          "const u8 gInitialMovementTypeFacingDirections[] = { [MOVEMENT_TYPE_0] = DIR_SOUTH };\n")
    write(root, "journey/origem.json", dict(
        mapas=catalog,
        formatos=formats, totais=normal.count))
    print(len(catalog), "mapas,", len(layouts), "layouts,", sum(normal.count[k] for k in
          ("object_events", "warp_events", "coord_events", "bg_events")), "eventos")


def files(root):
    return {f.relative_to(root).as_posix(): f for f in root.rglob("*") if f.is_file()}


def pack(root, dest):
    dest.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(dest, "x") as out:
        for name, path in sorted(files(root).items()):
            out.writestr(ZipInfo(name), path.read_bytes(), compress_type=ZIP_DEFLATED, compresslevel=9)


def equivalent(name, a, b):
    if a == b:
        return True
    if name.endswith(".json"):
        def canonical(raw):
            return json.dumps(json.loads(raw), sort_keys=True)
        return canonical(a) == canonical(b)
    if name.endswith(".png"):
        from io import BytesIO
        from PIL import Image
        with Image.open(BytesIO(a)) as x, Image.open(BytesIO(b)) as y:
            return (x.mode == y.mode == "P" and x.size == y.size
                    and x.tobytes() == y.tobytes() and x.getpalette() == y.getpalette()
                    and x.info.get("transparency") == y.info.get("transparency"))
    return False


def check_archive(root, archive):
    if archive == ARCHIVE:
        for path in archive.parent.rglob("*"):
            if path.is_file() and path != archive and path.suffix.lower() != ".md":
                raise ValueError(f"Arquivo fora do projeto em {path}. Integre a edição nas ROMs e no ZIP.")
    expected = files(root)
    with ZipFile(archive) as z:
        names = z.namelist()
        if len(names) != len(set(names)) or set(names) != expected.keys():
            raise ValueError("Lista de arquivos diferente da exportação das ROMs")
        for name in names:
            if not equivalent(name, z.read(name), expected[name].read_bytes()):
                raise ValueError(f"Projeto e ROMs divergem em {name}")
    print(f"{len(expected)} arquivos conferidos com Normal e Hard")


def differences(root, workspace):
    original, actual = files(root), files(workspace)
    diff = original.keys() ^ actual.keys()
    if diff:
        raise ValueError(f"Arquivo novo ou ausente. Revisar na montagem. Exemplo {min(diff)}")
    changed = set()
    for name, path in original.items():
        if name == "porymap.user.cfg":
            continue
        if name == "porymap.project.cfg":
            # O Porymap preenche as outras opções com padrões ao fechar.
            settings = dict(row.split("=", 1) for row in actual[name].read_text().splitlines() if "=" in row)
            for row in path.read_text().splitlines():
                key, value = row.split("=", 1)
                if settings.get(key) != value:
                    raise ValueError(f"Configuração incompatível em {key}")
            continue
        if not equivalent(name, path.read_bytes(), actual[name].read_bytes()):
            changed.add(name)
    return changed


def save_pair(output, original, final, changes, rebuilt):
    from runpy import run_path
    bps = run_path(str(ROOT / "tools/rom_hacks/remove_hm_walls.py"))["bps"]
    apply = run_path(str(ROOT / "tools/unova/bps.py"))["apply"]
    output.mkdir(parents=True, exist_ok=False)
    report = {"arquivos": sorted(changes)}
    sums = ""
    for ed, data in final.items():
        parent = original[ed]
        digest = sha256(data).hexdigest()
        write(output, f"roms/{filename(ed)}", data)
        sums += f"{digest}  {filename(ed)}\n"
        report[ed] = dict(rom_sha256=digest, parent_sha256=sha256(parent).hexdigest())
        if data != parent:
            for suffix, a, b in (("", parent, data), ("-volta", data, parent)):
                patch = bps(a, b)
                if apply(patch, a) != b:
                    raise ValueError(f"BPS inválido em {ed}")
                write(output, f"montagem/{ed}{suffix}.bps", patch)
                report[ed][ed + suffix + "_sha256"] = sha256(patch).hexdigest()
        print(ed, digest)
    write(output, "roms/SHA256SUMS", sums)
    write(output, "montagem/manifest.json", report)
    pack(rebuilt, output / "Porymap" / ARCHIVE.name)


def build(workspace, output, roms, archive=ARCHIVE):
    from aplicar_edicoes import patch

    if output.exists() or workspace.resolve() in output.resolve().parents:
        raise ValueError("Use uma pasta de saída nova fora do projeto")
    with TemporaryDirectory() as tmp:
        ref, rebuilt = Path(tmp) / "base", Path(tmp) / "leitura"
        export(ref, roms)
        check_archive(ref, archive)
        changes = differences(ref, workspace)
        final = {ed: patch(data, workspace, changes) for ed, data in roms.items()}
        export(rebuilt, final)
        missing = differences(rebuilt, workspace) - verify_atlas(workspace, rebuilt, final, changes)
        if missing:
            raise ValueError(f"Alteração sem correspondência na ROM em {min(missing)}")
        if changes and any(final[ed] == roms[ed] for ed in EDITS):
            raise ValueError("Uma edição ficou sem alteração")
        save_pair(output, roms, final, changes, rebuilt)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--roms", type=Path, default=ROOT / "roms")
    parser.add_argument("--zip", type=Path, default=ARCHIVE)
    actions = parser.add_subparsers(dest="action", required=True)
    for cmd in ("exportar", "montar"):
        sub = actions.add_parser(cmd)
        sub.add_argument("pasta", type=Path)
        if cmd == "montar":
            sub.add_argument("saida", type=Path)
    actions.add_parser("empacotar")
    actions.add_parser("conferir")
    args = parser.parse_args()
    roms = pair(args.roms)
    if args.action == "montar":
        build(args.pasta, args.saida, roms, args.zip)
    elif args.action == "exportar":
        export(args.pasta, roms)
    else:
        with TemporaryDirectory() as folder:
            root = Path(folder) / "campanha"
            export(root, roms)
            if args.action == "empacotar":
                pack(root, args.zip)
            check_archive(root, args.zip)


if __name__ == "__main__":
    main()
