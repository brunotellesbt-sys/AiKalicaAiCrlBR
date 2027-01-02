"""Abrir baterias da base nas ROMs finais, testar controles e registrar o cenário."""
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
from campo_decisoes import Session, frame, prepare
from campanha import Campaign
from objetos import frames, write_frames
from revisar_tiles import read_map

# Cada passo inclui a posição esperada. Uma repetição comprova o bloqueio.
CASES = {
    "museu": ([(13, 1, 26), (13, 1, 26), (13, 1, 25), (13, 0, 25),
               (29, 39, 25), (13, 0, 25), (13, 1, 25), (13, 1, 26)], "SNOOLLS"),
    "ginasio": ([(13, 19, 22), (13, 19, 22), (13, 19, 21), (13, 19, 20),
                 (13, 19, 19), (13, 19, 18), (28, 0, 18), (28, 0, 18),
                 (13, 19, 18), (13, 19, 19), (13, 19, 20), (13, 19, 21),
                 (13, 19, 22)], "LNNNNLSOSSSS"),
    "113": ([(28, 0, 18), (13, 19, 18), (28, 0, 18)], "OL"),
    "114": ([(29, 39, 25), (13, 0, 25), (29, 39, 25)], "LO"),
}


def render(game, dest):
    """Leitura do terreno e do primeiro quadro dos objetos fixos do projeto."""
    maps = {n: game.map((0, n)) for n in (13, 28, 29)}
    with TemporaryDirectory() as root:
        sprites = dict(frames(game))
        write_frames(Path(root), sprites)
        for n, row in maps.items():
            lid = game.lids[0, n]
            desc, data, *_ = game.layout(lid)
            w, h = desc["width"], desc["height"]
            art = read_map((game, game), (0, n), None)[1]
            image = Image.new("RGB", (16*w, 16*h))
            tiles = {}
            for i, (v,) in enumerate(iter_unpack("<H", data)):
                mid = v & 1023
                if mid not in tiles:
                    tiles[mid] = art.image(mid)
                image.paste(tiles[mid], (16*(i % w), 16*(i // w)))
            for obj in row["object_events"]:
                token = obj["graphics_id"]
                if token not in sprites:
                    continue  # Identificador variável, visível na captura real.
                gid = token.split("_")[-1]
                pic = Image.open(Path(root) / f"graphics/object_events/J{gid}.png").convert("RGBA")
                image.paste(pic, (16*obj["x"]+8-pic.width//2, 16*(obj["y"]+1)-pic.height), pic)
            image.save(dest / f"J{lid}.png")


def visible(s, game):
    """Ler o layout ativo e as células compartilhadas, incluindo a janela restaurada."""
    _, n, px, py = s.position()
    assert s.read32(0x02001AA0) == 0x08000000 + game.layouts[game.lids[0, n]]
    base, width = s.read32(0x03002618), s.read32(0x03002610)
    dx = {13: 0, 28: -20, 29: 40}[n]
    result = []
    for x, y in ([(x, 26) for x in range(2)] + [(x, 27) for x in range(3)]
                 + [(22, y) for y in range(15, 19)] + [(21, 19)]):
        if abs(x + dx - px) <= 7 and -7 <= y - py <= 6:
            v = s.read16(base + 2*((y+7)*width + x+dx+7))
            result.append([x, y, v])
    return result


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
            game = Campaign(rom.read_bytes())
            report[tag] = {"sha256": sha256(game.data).hexdigest()}
            render(game, dest)
            for label, (positions, _) in CASES.items():
                pos = [0, *positions[0]]
                s = Session(lib, rom, seed, Path(tmp), dest)
                try:
                    prepare(s, pos, False)
                    frame(s).save(dest / f"{label}.png")
                    report[tag][label] = visible(s, game)
                    if tag == "antes":
                        s.action = "save"
                        s.g.save_continue(dest / f"{label}.sav")
                        s.frames(90, 0)
                        s.verify(pos, surf=False)
                finally:
                    s.c.stop()
        for label, (positions, keys) in CASES.items():
            s = Session(lib, new, folder / "antes" / f"{label}.sav", Path(tmp), dest)
            try:
                pos = [0, *positions[0]]
                s.verify(pos, surf=False)
                current = report["depois"][label]
                assert current and current != report["antes"][label]
                assert visible(s, game) == current, (label, "janela antiga")
                frame(s).save(dest / f"{label}-continue.png")
                steps = [pos]
                for index, (key, expected) in enumerate(zip(keys, positions[1:], strict=True)):
                    s.move(key)
                    s.frames(36, 0)
                    pos = [0, *expected]
                    s.verify(pos, surf=False)
                    if steps[-1][1] != pos[1]:
                        for phase in range(3):
                            frame(s).save(dest / f"{label}-{index}-{phase}.png")
                            s.frames(12, 0)
                    steps.append(pos)
                assert steps[0] == steps[-1]
                s.action = "save"
                s.g.save_continue(dest / f"{label}.sav")
                s.frames(90, 0)
                s.verify(pos, surf=False)
                assert visible(s, game) == current and not s.allocation_errors
                frame(s).save(dest / f"{label}-retorno.png")
                report[label] = dict(botoes=keys, passos=steps)
                print(ed, label, "Continue, ida, volta e novo Continue OK", flush=True)
            finally:
                s.c.stop()
    (folder / "resumo.json").write_text(json.dumps(report, indent=2) + "\n")
    with ZipFile(out / f"{ed}.zip", "w", ZIP_DEFLATED) as z:
        for path in sorted(folder.rglob("*")):
            if path.suffix in (".json", ".sav", ".png"):
                z.write(path, path.relative_to(folder))
    # Fotos sem sobreposição ou retoque. À direita, a primeira vista com o save antigo.
    sheet = Image.new("RGB", (484, 488), "#1f2836")
    for i, label in enumerate(("museu", "ginasio", "113")):
        sheet.paste(Image.open(folder / "antes" / f"{label}.png"), (0, 164*i))
        sheet.paste(Image.open(dest / f"{label}-continue.png"), (244, 164*i))
    sheet.resize((968, 976), Image.Resampling.NEAREST).save(out / f"{ed}.png")


if __name__ == "__main__":
    for edition in ("Normal", "Hard"):
        check(*map(Path, sys.argv[1:4]), edition)
