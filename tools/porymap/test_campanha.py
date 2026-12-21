"""Testes sem visitas no jogo. O Porymap trabalha numa cópia descartável do canal 96.8."""

from hashlib import sha256
import json
import os
import subprocess
from pathlib import Path
from struct import pack_into, unpack_from
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

from aplicar_edicoes import patch
from atlas_journey import atlas_files, edited_pixels, palette, read, verify_atlas
from campanha import Campaign
from mapa import pointer
from migrar import ARCHIVE, ROOT, START, build, check_archive, export, filename, pair
from testar import execute


def save_in_xvfb(root, folder, marker):
    # O teclado fica restrito ao servidor X temporário, mesmo com desktop aberto.
    env = dict(os.environ, XDG_DATA_HOME=str(root / "data"), XDG_CONFIG_HOME=str(root / "config"),
               QT_QPA_PLATFORM="xcb")
    script = """
        porymap "$1" >"$2" 2>&1 &
        editor=$!
        trap 'kill "$editor" 2>/dev/null || true' EXIT
        for i in $(seq 1 200); do
            grep -qF "$3" "$2" && break
            kill -0 "$editor" || exit 1
            sleep 0.1
        done
        grep -qF "$3" "$2"
        xdotool search --sync --onlyvisible --pid "$editor" --name "$4" windowfocus --sync key ctrl+s
        for i in $(seq 1 100); do
            if ! cmp -s "$1/data/layouts/J1835/map.bin" "$5"; then
                sleep 1
                exit 0
            fi
            sleep 0.1
        done
        exit 1
    """
    log = root / "log"
    before = root / "antes.bin"
    before.write_bytes((folder / "data/layouts/J1835/map.bin").read_bytes())
    proc = subprocess.run(["xvfb-run", "-a", "-s", "-screen 0 1680x1050x24 -nolisten tcp",
                           "sh", "-ec", script, "teste", folder, log, marker, START, before],
                          env=env, timeout=45)
    text = log.read_text(errors="replace")
    if proc.returncode or "ERROR" in text or "Porymap v6.3.1" not in text:
        raise RuntimeError(text)


class CampaignProject(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        temp = TemporaryDirectory()
        cls.addClassCleanup(temp.cleanup)
        cls.root = Path(temp.name)
        cls.project = cls.root / "edicao"
        cls.roms = pair(ROOT / "roms")
        export(cls.project, cls.roms)
        check_archive(cls.project, ARCHIVE)

    def test_all_maps_and_aliases(self):
        for ed, rom in self.roms.items():
            game = Campaign(rom)
            self.assertEqual((len(game.names), len(game.layouts)), (2125, 1750), ed)
            self.assertFalse(any(g == 25 and n < 24 for g, n in game.names))
            self.assertEqual(game.names[25, 40], "InsideOfTruck")
            self.assertEqual(sum(g == 25 for g, n in game.names), 37)
            self.assertFalse(any(197 <= lid <= 220 for lid in game.layouts))
            self.assertEqual(game.lids[96, 8], 1835)
            self.assertEqual(game.lids[96, 9], 1836)
            self.assertEqual(game.lids[96, 10], game.lids[76, 41])
            self.assertEqual(game.lids[96, 11], 871)
            self.assertEqual(game.lids[96, 12], 1837)
            self.assertEqual(game.lids[96, 13], 450)
            for key, header in game.headers.items():
                lid = game.lids[key]
                offset = pointer(rom, pointer(rom, header) + 12)
                dims = unpack_from("<II", rom, game.layouts[lid])
                n = 2 * dims[0] * dims[1]
                self.assertEqual((self.project / f"data/layouts/J{lid}/map.bin").read_bytes(),
                                 rom[offset:offset+n], (ed, key))

    def test_circuit_town(self):
        for edition, rom in self.roms.items():
            with self.subTest(edition=edition):
                game = Campaign(rom)
                plaza, north = (37, 44), (96, 98)
                street = game.map(north)
                self.assertIn(dict(direction="up", offset=36, map=game.ids[north]),
                              game.map(plaza)["connections"])
                self.assertEqual(street["connections"],
                                 [dict(direction="down", offset=-36, map=game.ids[plaza])])
                self.assertEqual([(w["x"], w["y"], w["dest_map"]) for w in street["warp_events"]],
                                 [(x, 10, game.ids[96, n]) for x, n in
                                  [(14, 99), (23, 101), (5, 102), (29, 105)]])
                for n in (102, 105):
                    for floor, targets in enumerate(([98, 98, n+1], [n, n+2], [n+1])):
                        room = game.map((96, n + floor))
                        self.assertEqual(len(room["object_events"]), 2)
                        self.assertEqual([w["dest_map"] for w in room["warp_events"]],
                                         [game.ids[96, m] for m in targets])
                self.assertEqual(game.heals()["heal_locations"][-1],
                                 dict(id="HEAL_LOCATION_J43", map=game.ids[north], x=14, y=11,
                                      respawn_map=game.ids[96, 99], respawn_npc="1",
                                      respawn_x=7, respawn_y=4))

    def test_ever_grande(self):
        for edition, rom in self.roms.items():
            game = Campaign(rom)
            def exits(key):
                events = pointer(rom, game.headers[key] + 4)
                start = pointer(rom, events + 8)
                return [unpack_from("<hhBBBB", rom, start + n * 8)
                        for n in range(rom[events + 1])]

            with self.subTest(edition=edition):
                self.assertEqual(exits((0, 8))[4:6], [(14, 48, 0, 0, 0, 86), (21, 48, 0, 0, 95, 96)])
                self.assertEqual(game.lids[96, 95], 63)
                self.assertEqual(exits((96, 95)), [(x, 7, 0, 5, 8, 0) for x in (3, 4)])
                floors = [(86, 0), (86, 1), (96, 96), (96, 97)]
                self.assertEqual([game.lids[k] for k in floors], [475, 476, 477, 478])
                self.assertEqual(exits(floors[0])[:2], [(x, 8, 0, 4, 8, 0) for x in (3, 4)])
                for i, key in enumerate(floors):
                    steps = [w for w in exits(key) if w[5] != 0]
                    self.assertEqual([(w[5], w[4]) for w in steps],
                                     [k for j, k in enumerate(floors) if abs(i-j) == 1])
                    for step in steps:
                        x, y, _, index, number, group = step
                        back = exits((group, number))[index]
                        self.assertEqual((back[5], back[4]), key)
                        self.assertEqual(exits(key)[back[3]], step)
                        p = game.layouts[game.lids[key]]
                        width, = unpack_from("<I", rom, p)
                        cell, = unpack_from("<H", rom, pointer(rom, p + 12) + 2 * (y*width+x))
                        self.assertEqual(cell, 0x20B if (group, number) == floors[min(3, i+1)] else 0x219)

    def test_fallarbor_museum_and_roof(self):
        for edition, rom in self.roms.items():
            game = Campaign(rom)

            def exits(key):
                events = pointer(rom, game.headers[key] + 4)
                start = pointer(rom, events + 8)
                return [unpack_from("<hhBBBB", rom, start + n * 8)
                        for n in range(rom[events + 1])]

            def strip(lid, x, y, count):
                layout = game.layouts[lid]
                width, = unpack_from("<I", rom, layout)
                start = pointer(rom, layout + 12) + 2 * (y * width + x)
                return unpack_from(f"<{count}H", rom, start)

            with self.subTest(edition=edition):
                self.assertEqual(exits((0, 13))[6], (6, 22, 0, 1, 11, 96))
                self.assertEqual(exits((96, 11)), [(x, 9, 3, 6, 13, 0) for x in (3, 4, 5)])
                # O topo do ginásio aceita passos no nível da rua. A parede continua sólida.
                self.assertEqual(strip(14, 12, 18, 4), (0x339C,) * 4)
                self.assertEqual(strip(14, 12, 19, 4), (0x62B,) * 4)
                self.assertEqual(strip(14, 6, 23, 9), (0x32E9,) * 9)
                # As duas copas expostas têm chão. A terceira fica isolada na encosta.
                for x, y, top in ((30, 20, 0x3206), (36, 19, 0x3206), (38, 27, 0x3606)):
                    self.assertEqual(strip(30, x, y, 2), (top, top + 1))
                    self.assertEqual(strip(30, x, y + 1, 2), (0x60E, 0x60F))

    def test_region_map_editor(self):
        # Trabalhar fora do projeto de referência usado pelos outros testes.
        from shutil import copytree
        from atlas_journey import export_atlas
        from projeto import write

        draft = self.root / "atlas"
        copytree(self.project / "graphics", draft / "graphics")
        a = self.roms["Normal"]
        changes = set()
        for scale in (1, 2):
            self.assertEqual(edited_pixels(draft, scale, palette(a)), read(a, scale))
            path = f"graphics/journey/atlas{scale}.bin"
            file = draft / path
            data = bytearray(file.read_bytes())
            pack_into("<H", data, 0, 0x1000)
            file.write_bytes(data)
            with self.assertRaises(ValueError):
                patch(a, draft, {path})
            # Inverter um bloco assimétrico no canto superior de Hoenn.
            index = 2 * (8 * scale * 28 * scale + 3 * scale)
            data = bytearray((self.project / path).read_bytes())
            data[index + 1] ^= 12
            file.write_bytes(data)
            changes.add(path)
        out = {ed: patch(rom, draft, changes) for ed, rom in self.roms.items()}
        rebuilt = self.root / "atlas-rebuilt"
        export_atlas(rebuilt, out, write)
        self.assertEqual(verify_atlas(draft, rebuilt, out, changes), atlas_files(1) | atlas_files(2))
        for scale in (1, 2):
            for ed in self.roms:
                self.assertNotEqual(read(self.roms[ed], scale), read(out[ed], scale))

    def test_block_unpublished_and_shared_changes(self):
        with self.assertRaises(ValueError):
            patch(self.roms["Normal"], self.project, {"src/data/wild_encounters.json"})
        game = Campaign(self.roms["Hard"])
        seen = set()
        for lid in game.lids.values():
            if lid in seen:
                with self.assertRaisesRegex(ValueError, "compartilhada"):
                    patch(game.data, self.project, {f"data/layouts/J{lid}/map.bin"})
                break
            seen.add(lid)
        else:
            self.fail("Faltou controle de grade compartilhada")

    def test_reject_padding_between_banks(self):
        game = Campaign(self.roms["Normal"])
        for lid, (cut, primary, _) in game.limits.items():
            if primary < cut and list(game.lids.values()).count(lid) == 1:
                path = f"data/layouts/J{lid}/map.bin"
                target = self.root / "padding" / path
                target.parent.mkdir(parents=True)
                cells = bytearray((self.project / path).read_bytes())
                pack_into("<H", cells, 0, primary)
                target.write_bytes(cells)
                with self.assertRaisesRegex(ValueError, "fora dos bancos"):
                    patch(game.data, self.root / "padding", {path})
                return
        self.fail("Faltou controle de preenchimento")

    def test_real_editor_to_both_cartridges(self):
        root = self.root / "teste"
        folder = root / "projeto"
        with ZipFile(ARCHIVE) as archive:
            archive.extractall(folder)
        grid = folder / "data/layouts/J1835/map.bin"
        cells = bytearray(grid.read_bytes())
        old = unpack_from("<H", cells, 16)[0]
        changed = old ^ 0x400
        expected = json.loads((folder / "journey/origem.json").read_bytes())["mapas"]
        names = [v[0] for v in expected.values()]
        (folder / "porymap.user.cfg").write_text(
            f"recent_map_or_layout={START}\nuse_encounter_json=1\ncustom_scripts=ensaio.js:1\n")
        js = folder / "ensaio.js"
        js.write_text(f"""
export function onMapOpened(name) {{
    if (name !== "{START}" || map.getWidth() !== 7 || map.getHeight() !== 31) return;
    const names = new Set(utility.getMapNames());
    if ({json.dumps(names)}.some(n => !names.has(n))) throw new Error("Mapa ausente");
    if (utility.getLayoutNames().length !== 1750 || utility.getTilesetNames().length !== 184) return;
    if (map.getNumPrimaryTilesetMetatiles() !== 512 || map.getMetatileBehavior(44) !== 21) return;
    if (map.getMetatileBehaviorName(44) !== "MB_OCEAN_WATER") return;
    if (map.getBlock(1,1).rawValue !== {old}) return;
    map.setBlock(1,1,{changed},true,true);
    utility.log("PORYMAP_ROM " + map.getBlock(1,1).rawValue);
}}
""")
        marker = f"PORYMAP_ROM {changed}"
        pack_into("<H", cells, 16, changed)
        if os.getenv("PORYMAP_CTRL_S") == "1":
            save_in_xvfb(root, folder, marker)
            self.assertEqual(grid.read_bytes(), cells)
        else:
            execute("porymap", root, folder, marker)
            grid.write_bytes(cells)
        js.unlink()
        (folder / "porymap.user.cfg").write_bytes((self.project / "porymap.user.cfg").read_bytes())
        with self.assertRaisesRegex(ValueError, "J1835"):
            check_archive(folder, ARCHIVE)
        out = root / "saida"
        build(folder, out, self.roms)
        for ed, original in self.roms.items():
            game = Campaign(original)
            at = pointer(original, game.layouts[1835] + 12) + 16
            expected = bytearray(original)
            pack_into("<H", expected, at, changed)
            saved = (out / "roms" / filename(ed)).read_bytes()
            self.assertEqual(sha256(saved).digest(), sha256(expected).digest())
            self.assertNotEqual(saved, original)

    def test_events_and_scripts_survive_moving_existing_events(self):
        # Controle em memória, sem entrar no mapa. O índice contém endereços reais.
        key = (37, 8)
        for source in self.roms.values():
            game = Campaign(source)
            path = f"data/maps/{game.names[key]}"
            obj = json.loads((self.project / path / "map.json").read_bytes())
            scripts = (self.project / path / "scripts.inc").read_text()
            labels = {obj["journey_map_scripts"]}
            for kind in ("object_events", "warp_events", "coord_events", "bg_events"):
                event = obj[kind][0]
                event["x"] += 1
                labels.update(ev["script"] for ev in obj[kind] if "script" in ev)
            for label in labels - {"NULL"}:
                self.assertIn(f".equ {label}, 0x{label.split('_')[-1]}\n", scripts)
            target = self.root / "posicoes" / path / "map.json"
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(json.dumps(obj))
            changed = patch(source, self.root / "posicoes", {path + "/map.json"})
            self.assertEqual(Campaign(changed).map(key), obj)
            self.assertEqual(sum(a != b for a, b in zip(source, changed, strict=True)), 4)

    def test_event_has_to_match_the_same_map(self):
        game = Campaign(self.roms["Normal"])
        key = next(k for k in game.headers if game.map(k)["warp_events"])
        path = f"data/maps/{game.names[key]}/map.json"
        original = self.project / path
        folder = self.root / "evento"
        target = folder / path
        target.parent.mkdir(parents=True)
        obj = json.loads(original.read_bytes())
        obj["warp_events"][0]["x"] = 65536
        target.write_text(json.dumps(obj))
        with self.assertRaises(ValueError):
            patch(game.data, folder, {path})


if __name__ == "__main__":
    unittest.main()
