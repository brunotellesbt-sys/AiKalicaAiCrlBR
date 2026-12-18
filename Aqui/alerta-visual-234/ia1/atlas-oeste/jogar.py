"""mGBA por controle. Warp e Repel só preparam os trechos em bateria descartável."""

from pathlib import Path
import sys, ctypes, json, tempfile

ROOT = Path.cwd()
sys.path[:0] = [str(ROOT / "Aqui/provas-gen1-4/ia3/rota114"), str(ROOT / "Aqui/provas-ia2-gen1-4/foz")]
from caminho_foz import Coast, route, REVERSE, RIVER
from travessias import Voyage, FIELD, Campaign, bridge, digest, image

sys.path.insert(0, str(ROOT / "Aqui/provas-gen1-4/ia3/rota114/piloto"))
from foz_viagem import Crossing
from paths import segs, path


class Trip(Crossing):
    travel = Voyage.travel

    def crossing(self, label):
        super().crossing(label)
        # Esperar o fim da transição. A placa da Rota 115 também ocupa a entrada.
        self.c.frames(120 if self.location() == (92, 69) else 24, 0)


def run(lib, folder, dest, ed, case):
    core = bridge(lib)
    core.read32.restype = ctypes.c_uint32
    rom = (folder / f"Pokemon-Journey-Gen1-4-{ed}.gba").resolve()
    c = Coast(rom.read_bytes())
    out = dest / ed / case
    out.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        save = tmp / "base.sav"
        save.write_bytes(
            (ROOT / f"Aqui/provas-ia2-gen1-4/24-insignias/{ed.lower()}-24-insignias.sav").read_bytes()
        )
        g = Trip(core, rom, save, tmp, FIELD)
        g.out, g.buttons, g.atlas, g.track, g.steps, g.coast, g.table = (
            out,
            [],
            {},
            [],
            [],
            c,
            Campaign(rom).symbols(),
        )
        g.files, g.saves = {}, {}
        try:
            if case == "rio":
                start = RIVER
                s = route(c, 3)
                s = s[: len(s) // 2]
                legs = [s[:7], s[7:31], s[31:61], s[61:85], s[85:]]
            else:
                start, goals = segs[int(case)]
                pos = start
                legs = []
                for end in goals:
                    legs.append(path(c, pos, end))
                    pos = end
            g.warp(start[:2], *start[2:])
            text = core.read32(0x030052D0) + 30
            core.write8(text, (core.read8(text) & ~7) | 2)
            g.observe(start)
            g.chart("origem")
            print(ed, case, "inicio", g.pos(), g.atlas, flush=True)
            for i, keys in enumerate(legs):
                if not keys:
                    continue
                core.write16(core.read32(0x030052CC) + 0x2198 + 66, 250)
                g.travel(keys)
                print(ed, i, g.pos(), flush=True)
                g.chart(f"p{i}")
                if case != "0" and i == len(legs) - 1 or case == "0" and i in (1, 3, 6, 8, 10, 14):
                    g.resume(f"p{i}")
            for i, keys in enumerate(reversed(legs)):
                core.write16(core.read32(0x030052CC) + 0x2198 + 66, 250)
                g.travel("".join(REVERSE[k] for k in reversed(keys)))
            g.observe(start)
            g.resume("regresso")
            g.chart("regresso")
            assert all(row[4:6] == g.atlas[key[:-2] + "2x"][4:6] for key, row in g.atlas.items())
            r = dict(
                rom=digest(rom.read_bytes()),
                seed=digest(save.read_bytes()),
                track=g.track,
                course=g.steps,
                buttons=g.buttons,
                atlas=g.atlas,
                saves=g.saves,
                files=g.files,
            )
            (out / "registro.json").write_text(json.dumps(r, separators=(",", ":")) + "\n")
            print(ed, case, "ok", len(g.steps), len(g.saves), flush=True)
        except Exception:
            print("parou", g.pos(), len(g.steps), hex(core.read32(0x030067D8)), flush=True)
            image(core).save(out / "falha.png")
            raise
        finally:
            core.stop()


if __name__ == "__main__":
    for case in sys.argv[5:] or ["0", "1", "2", "rio"]:
        run(*map(Path, sys.argv[1:4]), sys.argv[4], case)
