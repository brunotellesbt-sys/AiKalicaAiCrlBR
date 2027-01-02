"""Repetir o bloqueio, abrir as baterias na atualização e cruzar por Surf."""
from hashlib import sha256
import json
from pathlib import Path
from struct import iter_unpack
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZIP_DEFLATED

from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / "tools" / d) for d in ("stability", "porymap")]
from campo_decisoes import Session, frame, SYM, capture_atlas, prepare
from campanha import Campaign
from revisar_tiles import read_map
from objetos import frames, write_frames


def render(game, folder):
    with TemporaryDirectory() as tmp:
        game.map((93, 71))  # Registrar o gráfico do nadador na lista de objetos.
        sprites = {k: v for k, v in frames(game) if k == "OBJ_EVENT_GFX_270"}
        write_frames(Path(tmp), sprites)
        for key in [(93, 71), (94, 4)]:
            lid = game.lids[key]
            desc, data, *_ = game.layout(lid)
            w, h = desc["width"], desc["height"]
            art = read_map((game, game), key, None)[1]
            image = Image.new("RGB", (16*w, 16*h))
            tiles = {}
            for i, (v,) in enumerate(iter_unpack("<H", data)):
                mid = v & 1023
                if mid not in tiles:
                    tiles[mid] = art.image(mid)
                image.paste(tiles[mid], (16*(i % w), 16*(i // w)))
            for obj in game.map(key)["object_events"]:
                assert obj["graphics_id"] in sprites
                pic = Image.open(Path(tmp) / "graphics/object_events/J270.png").convert("RGBA")
                image.paste(pic, (16*obj["x"]+8-pic.width//2, 16*(obj["y"]+1)-pic.height), pic)
            image.save(folder / f"J{lid}.png")


def check(lib, base, out, ed):
    folder = out / ed
    seed = ROOT / f"Aqui/provas-ia2-gen1-4/24-insignias/{ed.lower()}-24-insignias.sav"
    name = f"Pokemon-Journey-Gen1-4-{ed}.gba"
    new = ROOT / "roms" / name
    report = {}
    with TemporaryDirectory() as tmp:
        for tag, rom in (("antes", base / name), ("depois", new)):
            dest = folder / tag
            dest.mkdir(parents=True, exist_ok=True)
            report[tag] = {"sha256": sha256(rom.read_bytes()).hexdigest()}
            render(Campaign(rom.read_bytes()), dest)
            s = Session(lib, rom, seed, Path(tmp), dest)
            try:
                def atlas(label, expected):
                    def picture(zoom):
                        addr = s.read32(SYM["sJourneyWorldMap"])
                        gps = [s.read8(addr + i) for i in (2060, 2061)]
                        if gps != expected:
                            raise ValueError((ed, tag, label, zoom, expected, gps))
                        report[tag][label + zoom] = gps
                        frame(s).save(dest / f"{label}-{zoom}.png")
                    capture_atlas(dict(lib=s.c, s=SYM, press=s.g.press,
                                       step=lambda n: s.frames(n, 0), picture=picture))
                    s.g.press(2, wait=200)
                    s.g.press(2, wait=90)

                for label, pos, button, next_pos in (
                    ("85", [93, 71, 14, 30], "S", [93, 71, 14, 31]),
                    ("94", [94, 4, 4, 1], "N", [94, 4, 4, 0]),
                ):
                    prepare(s, pos, True)
                    frame(s).save(dest / f"{label}.png")
                    atlas(label, [140 if tag == "antes" else 141, 90] if label == "85" else [141, 94])
                    s.move(button)
                    s.verify(pos if tag == "antes" else next_pos)
                    frame(s).save(dest / f"{label}-passo.png")
                    if tag == "antes":
                        report[tag][label] = s.save(pos, dest / f"{label}.sav")
                prepare(s, [94, 4, 0, 1], True)
                for side, pos in (("leste", [94, 4, 0, 1]), ("oeste", [0, 8, 39, 62])):
                    if side == "oeste":
                        s.move("O")
                    s.verify(pos)
                    for phase in range(3):
                        frame(s).save(dest / f"{side}-{phase}.png")
                        s.frames(12, 0)
                # Deixar o cursor longe da mudança nas duas escalas.
                prepare(s, [93, 98, 11, 18], True)
                atlas("mapa", [146, 94])
                if tag == "depois":
                    for y, pin in [(21, [140, 89]), (22, [141, 89]), (34, [141, 91]),
                                   (42, [141, 92]), (55, [141, 93])]:
                        x = 14 if y < 40 else 23
                        prepare(s, [93, 71, x, y], True)
                        atlas(f"curva-{y}", pin)
                    prepare(s, [93, 71, 20, 55], True)
                    frame(s).save(dest / "flores.png")
                    s.move("S")
                    s.verify([94, 4, 1, 0])
                    frame(s).save(dest / "flores-sul.png")
                assert not s.allocation_errors
            finally:
                s.c.stop()
        for label, source, keys, goal in (
            ("85", [93, 71, 14, 30], "SSS" + "SL"*9 + "S"*15, [94, 4, 4, 1]),
            ("94", [94, 4, 4, 1], "NN", [93, 71, 23, 55]),
        ):
            s = Session(lib, new, folder / "antes" / f"{label}.sav", Path(tmp), folder)
            try:
                s.frames(100, 0)
                s.verify(source)
                frame(s).save(dest / f"{label}-continue.png")
                for key in keys:
                    s.move(key)
                s.verify(goal)
                report["depois"][label] = s.save(goal, dest / f"{label}.sav")
                frame(s).save(dest / f"{label}-chegada.png")
                assert not s.allocation_errors
            finally:
                s.c.stop()
    (folder / "resumo.json").write_text(json.dumps(report, indent=2) + "\n")
    with ZipFile(out / f"{ed}.zip", "w", ZIP_DEFLATED) as z:
        for path in sorted(folder.rglob("*")):
            if path.suffix in (".json", ".sav", ".png"):
                z.write(path, path.relative_to(folder))
    print(ed, "GPS, câmeras, baterias e travessias OK", flush=True)


if __name__ == "__main__":
    for edition in ("Normal", "Hard"):
        check(*map(Path, sys.argv[1:4]), edition)
