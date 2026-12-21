"""L2 · Lutar em casa, salvar, retomar e confirmar novo convite nas duas edições."""

import ctypes
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
import sys
from zipfile import ZipFile, ZIP_DEFLATED

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
L1 = ROOT / "mods/hoenn/gen1-4-moradias"
sys.path[:0] = [str(L1), str(ROOT / "tools/porymap"), str(ROOT / "tools/hoenn")]
source = run_path(str(L1 / "provar.py"))
Campaign, FireRun, fight = (source[n] for n in ("Campaign", "FireRun", "finish_battle"))
homes = json.loads((L1 / "enderecos.json").read_text())


def run(lib, roms, out, edition, numbers):
    rom = roms / f"Pokemon-Journey-Gen1-4-{edition}.gba"
    seed = (
        ROOT / "Aqui/provas-gen1-4/ia3/recifes-vermilion" / edition / "areia-antes.sav"
    )
    q = Campaign(rom.read_bytes())
    c = ctypes.CDLL(str(lib.resolve()))
    c.image.restype = ctypes.c_void_p
    c.read32.restype = ctypes.c_uint32
    folder = out / edition
    folder.mkdir(exist_ok=True, parents=True)
    for i in numbers:
        h = homes[i]
        if h["name"] in ("Erika", "Tate and Liza"):
            continue
        name = f"{i:02}"
        print(edition, name, h["name"], flush=True)
        g = FireRun(c, rom.resolve(), seed, folder, 0x081A7A31)
        g.initial_party = bytes(c.read8(0x020365CC + x) for x in range(600))
        home = tuple(h["home"])
        n = h["won"]
        who = h["leader"]
        o = next(
            o for o in q.map(home)["object_events"] if o["journey_local_id"] == who
        )
        pos = (o["x"], o["y"] + 1)

        def photo(label):
            Image.frombytes(
                "RGBA", (240, 160), ctypes.string_at(c.image(), 240 * 160 * 4)
            ).convert("RGB").save(folder / f"{name}-{label}.png")

        def check():
            assert g.location() == home and g.position() == pos and g.unlocked()
            assert g.flag(n) and who in g.visible()

        def invite(label):
            check()
            g.press(64, 2, 16)
            g.press(1, 2, 135)
            photo(label)
            assert not g.unlocked()

        def badges():
            return [
                int(g.flag(base + j))
                for base in (0xB5D, 0x1AB0, 0x1040)
                for j in range(8)
            ]

        try:
            # Preparar só a vitória anterior e a posição na cópia descartável.
            a = c.read32(0x030052CC) + 0x1E30 + n // 8
            c.write8(a, c.read8(a) | (1 << (n % 8)))
            g.warp(home, *pos)
            check()
            before = badges()
            photo("entrada")
            invite("convite")
            g.press(1, 3, 310)
            opponent = c.read16(0x0200081A)
            assert opponent == h["opponent"] and c.read32(0x020000C8) & 1 == 0, (
                i,
                opponent,
            )
            photo("luta")
            fight(g)
            result = c.read8(0x02000148)
            assert result == 1 and badges() == before
            check()
            photo("volta")
            digest = g.save_continue(folder / f"{name}.sav")
            check()
            assert badges() == before
            photo("continue")
            invite("novo")
            g.press(2, 2, 80)
            check()
            row = dict(
                indice=i,
                lider=h["name"],
                oponente=opponent,
                resultado=result,
                casa=home,
                posicao=pos,
                insignias_antes=before,
                insignias_depois=badges(),
                save=digest,
                convite_repetido=True,
            )
            (folder / f"{name}.json").write_text(json.dumps(row, indent=2) + "\n")
        except Exception:
            photo("falha")
            raise
        finally:
            c.stop()
    included = [
        f"{i:02}"
        for i, h in enumerate(homes)
        if h["name"] not in ("Erika", "Tate and Liza")
    ]
    if all((folder / f"{n}.json").is_file() for n in included):
        report = dict(
            rom=sha256(q.data).hexdigest(),
            base=sha256(seed.read_bytes()).hexdigest(),
            casos=[json.loads((folder / f"{n}.json").read_text()) for n in included],
        )
        with ZipFile(out / f"{edition}.zip", "w", ZIP_DEFLATED) as z:
            for n in included:
                for suffix in [
                    ".sav",
                    "-entrada.png",
                    "-convite.png",
                    "-luta.png",
                    "-volta.png",
                    "-continue.png",
                    "-novo.png",
                ]:
                    z.write(folder / (n + suffix), n + suffix)
            z.writestr("resultado.json", json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    run(
        *[Path(p).resolve() for p in sys.argv[1:4]],
        sys.argv[4],
        list(map(int, sys.argv[5:])) or range(len(homes)),
    )
