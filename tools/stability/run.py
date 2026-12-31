"""Regressão #375 no mGBA, sem limite de velocidade. Escreve provas fora da ROM."""
import argparse
import ctypes
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import sys

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools/hoenn"), str(ROOT / "mods/hoenn/gen1-4-fire-emerald")]
from gen1_4_downloads import rom_at_layer
from test_gen1_4_estabilidade_c import POCKETS, slots
from test_gen1_4_passagem_segura import CASES, CONTROL
from provar import FireRun
from registry import validate

BUTTON = {"N": 64, "S": 128, "O": 32, "L": 16}
TEMP = 0x02035B3C
HEAD = 0x03001574
START, SIZE = 0x0201960C, 0x1C500
FIELD = 0x081A7A31
OOM = {"Sea120-Sea124", "Sea440-Sea441"}
# Primeiros 128 pixels das oito linhas de "SRC/MALLOC.C:104" no #374.
MALLOC_HEADER = "6b4f8fc0ec0cc0eda79ff7ea3a3613a5ffa383a4e382f2009e53b0a3a6c13819"

# Portos, ilhas, rotas com troca de tileset e canais estreitos da ROM atual.
# Cada entrada indica as teclas de ida e volta e as duas casas na fronteira.
EXTRA = {
    "Celadon-Vermilion": ("LO", [96, 9, 51, 61], [37, 5, 0, 21]),
    "Celadon-Cycling": ("SN", [96, 9, 18, 69], [96, 12, 66, 0]),
    "Sea224-FourIsland": ("NS", [92, 24, 4, 0], [37, 15, 12, 39]),
    "Sea417-EverGrande": ("OL", [94, 17, 0, 5], [0, 8, 39, 74]),
    "Sea425-Sea452": ("OL", [94, 25, 0, 19], [94, 52, 0, 4]),
    "Scene074-Sea451": ("OL", [94, 27, 0, 14], [94, 51, 2, 4]),
    "Sea006-Sea005": ("OL", [90, 6, 0, 4], [95, 33, 13, 4]),
    "Sea022-Scene004": ("LO", [90, 22, 19, 5], [90, 26, 0, 5]),
    "Scene014-ThreeIsland": ("NS", [90, 66, 3, 0], [37, 49, 13, 26]),
    "Sea081-Coast25": ("OL", [90, 81, 0, 5], [90, 91, 7, 4]),
    "Cave08-Sea124": ("SN", [90, 95, 14, 35], [91, 24, 18, 0]),
    "Scene016-Sea115": ("SN", [90, 98, 20, 27], [91, 15, 8, 0]),
}
FINAL_CASES = {**CASES, **EXTRA}


def heap(c):
    """Anel de blocos do alocador. Contar os cabeçalhos separadamente."""
    if c.read32(HEAD) != START:
        raise ValueError("Endereço de heap inesperado")
    addr = START
    used = free = largest = count = 0
    while True:
        size = c.read32(addr + 4) & 0x3FFFF
        nxt = c.read32(addr + 12)
        end = addr + 16 + size
        if end > START + SIZE or size % 4 or nxt != (START if end == START + SIZE else end):
            raise ValueError(f"Bloco de heap inválido em {addr:#x} tamanho {size:#x} próximo {nxt:#x}")
        if c.read8(addr) & 1:
            used += size
        else:
            free += size
            largest = max(largest, size)
        count += 1
        if nxt == START:
            return dict(used=used, free=free, largest=largest, headers=count*16,
                        pending=c.read16(TEMP))
        addr = nxt


def frame(c):
    return Image.frombytes("RGBA", (240, 160), ctypes.string_at(c.image(), 240*160*4)).convert("RGB")


class Session:
    def __init__(self, lib, rom, seed, tmp, out):
        self.out = out
        out.mkdir(exist_ok=True, parents=True)
        self.c = ctypes.CDLL(str(lib.resolve()))
        self.c.image.restype = ctypes.c_void_p
        self.c.read32.restype = ctypes.c_uint32
        self.g = FireRun(self.c, rom, seed, tmp, FIELD)
        self.g.c = self
        speed = self.c.read32(0x030052D0) + 30
        self.c.write8(speed, (self.c.read8(speed) & ~7) | 2)
        self.log = []
        self.frames_run = 0
        self.action = "setup"
        self.allocation_errors = []
        self.interrupted = 0

    def __getattr__(self, name):
        return getattr(self.c, name)

    def seed_rng(self):
        # Apenas antes de começar a sequência, sem escolher o resultado dos sorteios.
        for i, word in enumerate((0x12345678, 0xA49F8935, 0x1367ABAB, 0xBEF50135)):
            self.write32(0x03006C78 + 4 * i, word)

    def position(self):
        return [*self.g.location(), *self.g.position()]

    def sample(self, stable=False):
        values = heap(self.c)
        self.log.append(dict(frame=self.frames_run, action=self.action, field=stable,
                             position=self.position(), control=self.g.unlocked(),
                             surf=bool(self.read8(0x02001560) & 8), **values))
        return self.log[-1]

    def frames(self, n, keys):
        # Amostrar também durante a troca de mapa, sem esperar o relógio real.
        while n:
            step = min(n, 8)
            self.c.frames(step, keys)
            n -= step
            self.frames_run += step
            if ctypes.string_at(self.c.image(), 3) == b"\x00\x00\xff":
                view = frame(self)
                if view.tobytes().count(b"\x00\x00\xff") > 30000:
                    if sha256(view.crop((0, 0, 128, 8)).tobytes()).hexdigest() == MALLOC_HEADER:
                        self.allocation_errors.append(self.frames_run)
                        raise MemoryError("Tela azul de AllocInternal")
                    raise RuntimeError("Tela azul")
            # O jogo limpa o heap durante o warp/reinício. Nunca aceitar uma
            # amostra incompleta como medição, nem tolerá-la no campo estável.
            if self.read32(HEAD) == START:
                try:
                    self.sample()
                except ValueError as exc:
                    if (self.interrupted or self.action not in ("setup", "save")
                            or self.read32(START + 4) != 0xFFFFFFFF or not self.log):
                        raise
                    self.interrupted += 1
                    self.log[-1]["reset_after"] = str(exc)
                else:
                    self.interrupted = 0

    def verify(self, expected, *, pending=True, surf=True):
        row = self.sample(True)
        if not row["control"] or row["surf"] != surf or row["position"] != expected:
            raise ValueError(f"Controle, Surf ou posição incorreta. Esperado {expected}, obtido {row}")
        if pending and row["pending"]:
            raise ValueError(f"Buffers pendentes {row['pending']}")
        return row

    def warp(self, start):
        self.action = "setup"
        self.g.warp(tuple(start[:2]), *start[2:])
        self.write16(self.read32(0x030052CC) + 0x2198 + 2*0x21, 500)
        self.frames(100, 0)
        self.verify(start)

    def move(self, action):
        self.action = action
        start = self.position()
        for _ in range(2):
            self.g.press(BUTTON[action], 7, 46)
            if not self.g.unlocked():
                self.frames(150, 0)
            if self.position() != start or not self.g.unlocked():
                break

    def save(self, pos, path):
        self.action = "save"
        digest = self.g.save_continue(path)
        if path.stat().st_size != 131072:
            raise ValueError("Bateria incompleta")
        slots(path.read_bytes())
        self.action = "continue"
        self.frames(90, 0)
        self.verify(pos)
        return digest

    def close(self, name, error=None):
        report = {"samples": self.log, "error": error, "allocation_errors": self.allocation_errors}
        if self.log:
            report.update(peak_used=max(r["used"] for r in self.log),
                          min_free=min(r["free"] for r in self.log),
                          max_pending=max(r["pending"] for r in self.log))
        if error:
            frame(self).save(self.out / (name + ".png"))
        (self.out / (name+".json")).write_text(json.dumps(report, separators=(",", ":"))+"\n")
        self.c.stop()
        return {k: v for k, v in report.items() if k != "samples"}


def stable(samples):
    if len(samples) < 3 or any(r["pending"] for r in samples):
        raise ValueError("Coleta incompleta ou buffer não liberado")
    # Comparar o mesmo lado, já estabilizado, também no último ciclo.
    if any(r["free"] < samples[1]["free"] for r in samples[2:]):
        raise ValueError("Perda de memória livre no retorno ao mesmo estado")
    if any(r["largest"] < samples[1]["largest"] for r in samples[2:]):
        raise ValueError("Redução do maior bloco de memória livre")


def first_arrival(s, target):
    """Na primeira chegada a Four Island a chamada move o jogador para oeste."""
    s.action = "arrival"
    if s.g.unlocked() or s.position() != target:
        raise ValueError("Chamada inesperada ou ausente em Four Island")
    for _ in range(16):
        s.g.press(2, 3, 75)
        if s.g.unlocked():
            break
    s.verify([*target[:2], target[2] - 1, target[3]])
    s.move("L")


def harbor(s):
    """Entrar a pé, conversar, cancelar a viagem e voltar ao mesmo ponto."""
    outside = [96, 9, 22, 15]
    lobby = [96, 10, 11, 14]
    counter = [96, 10, 15, 12]
    s.action = "setup"
    s.g.warp(tuple(outside[:2]), *outside[2:])
    s.frames(100, 0)
    initial = s.verify(outside, surf=False)
    before = progress(s)
    entrances, exits, dialogs = [], [], []
    for _ in range(20):
        s.action = "enter"
        s.g.press(64, 16, 270)
        entrances.append(s.verify(lobby, surf=False))
        for key in "NNLLLL":
            s.move(key)
        ready = s.verify(counter, surf=False)
        s.action = "ferry"
        s.g.press(1, 2, 110)
        if s.g.unlocked():
            raise ValueError("Barqueiro não iniciou o diálogo")
        s.g.press(1, 2, 110)
        menu = s.sample()
        if menu["control"] or menu["position"] != counter or menu["used"] <= ready["used"]:
            raise ValueError("Menu de destinos ausente")
        s.action = "cancel"
        s.g.press(2, 2, 110)
        closed = s.verify(counter, surf=False)
        if closed["free"] < ready["free"]:
            raise ValueError("Memória retida após cancelar a viagem")
        dialogs.append(closed)
        for key in "OOOO":
            s.move(key)
        s.action = "exit"
        s.g.press(128, 54, 290)
        exits.append(s.verify(outside, surf=False))
        if exits[-1]["free"] < initial["free"] or progress(s) != before:
            raise ValueError("Memória ou progresso alterado na saída do porto")
    for series in (entrances, dialogs, exits):
        stable(series)
    return dict(visits=len(exits), cancellations=len(dialogs), free=exits[-1]["free"])


def cross(lib, rom, seed, tmp, out, name, old):
    directions, a, b = (CASES if old else FINAL_CASES)[name]
    if not old and name in ("Sea040-Coast23", "Sea495-Coast01"):
        b = [*b[:2], 8, 0]  # Faixa de água entre a entrada e o cais.
    s = Session(lib, rom, seed, tmp, out)
    steps = []
    try:
        s.warp(a)
        for i in range(5 if old else 30):
            s.move(directions[i % 2])
            if name == "Sea224-FourIsland" and i == 0:
                first_arrival(s, b)
            steps.append(s.verify((b, a)[i % 2], pending=not old))
        if old:
            raise ValueError("A falha histórica não foi reproduzida")
        stable(steps[::2])
        stable(steps[1::2])
    except Exception as exc:
        if old and len(steps) == 4 and [r["pending"] for r in steps] == [1, 2, 3, 4]:
            blue = isinstance(exc, MemoryError)
            if not blue:
                try:
                    s.frames(300, 0)
                except MemoryError as failure:
                    exc, blue = failure, True
            if s.read16(TEMP) == 5 and s.position() != b and blue == (name in OOM):
                s.sample()
                return dict(s.close(name, str(exc)), steps=5, blue=blue)
        s.close(name, str(exc))
        raise
    return dict(s.close(name), steps=len(steps),
                free_on_return=steps[-1]["free"], largest_on_return=steps[-1]["largest"])


def progress(s):
    count = s.read8(0x020365C4)
    if not 1 <= count <= 6:
        raise ValueError("Equipe inválida")
    base = s.read32(0x030052CC)
    key = s.read16(s.read32(0x030052D0) + 0xB4)
    return {
        "bag": [[[item, s.read16(addr + 2) ^ key]
                 for addr in range(base + pos, base + pos + 4*size, 4)
                 if (item := s.read16(addr))] for pos, size in POCKETS],
        "badges": [sum(s.g.flag(base + i) << i for i in range(8))
                   for base in (0xB5D, 0x1AB0, 0x1040)],
        "team": [[s.read32(0x020365CC + 100*i + off) for off in (0, 4)] +
                 [s.read8(0x020365CC + 100*i + 84)] for i in range(count)],
        "flags": [s.g.flag(0x1060 + i - 1807) for i in range(1807, 1967)],
        "wins": [s.g.flag(i + 0x500 if i < 1807 else i - 1807 + 0x1060)
                 for i, *_ in DUELS],
        "story": [s.g.var(v) for v in (0x4083, 0x405F)],
    }


def move_slot(s):
    """Escolher pelo ID e pelos PP atuais do Pokémon em campo."""
    base = 0x020003D4
    slots = {s.read16(base + 12 + 2*j): j for j in range(4) if s.read8(base + 37 + j)}
    # Esgotado Rock Smash, Ice Beam (58) ainda acerta Poliwag com Water Absorb.
    for move in (89, 249, 36, 44, 317, 58, 57):
        if move in slots:
            return slots[move]
    return next((slot for move, slot in slots.items() if move), 0)


def fight(s, trainer, target):
    seen = False
    s.action = f"challenge-{trainer}"
    for _ in range(250):
        if s.read32(0x030067D8) == 0x080853FD:
            s.action = f"battle-{trainer}"
            if s.read16(0x0200081A) != trainer or not s.read32(0x020000C8) & 8:
                raise ValueError(f"Adversário diferente de {trainer}")
            seen = True
            menu = s.read32(0x030024FC)
            if menu == 0x0805ED8D:
                s.g.press(64, wait=9)
                s.g.press(32, wait=9)
                s.g.press(1, wait=26)
                continue
            if menu == 0x0805DC99:
                slot = move_slot(s)
                diff = slot ^ s.read8(0x02000364)
                if diff & 1:
                    s.g.press(16 if slot & 1 else 32, wait=9)
                elif diff & 2:
                    s.g.press(128 if slot & 2 else 64, wait=9)
                else:
                    s.g.press(1, wait=70)
                continue
        if seen and s.g.unlocked():
            if s.read8(0x02000148) != 1:
                raise ValueError(f"Vitória ausente contra {trainer}")
            s.action = f"return-{trainer}"
            s.frames(65, 0)
            return s.verify(target)
        s.g.press(1, 6, 42)
    raise TimeoutError(f"Sem retorno da batalha {trainer}")


# ID, mapa, ponto imediatamente fora da visão, tecla e casa que dispara a luta.
# Valores independentes do gerador e da tabela de eventos da ROM.
DUELS = (
    (1922, [90, 41, 30, 19], "L", [90, 41, 31, 19]),
    (1533, [91, 84, 31, 15], "L", [91, 84, 32, 15]),
    (1934, [91, 75, 20, 9], "S", [91, 75, 20, 10]),
    (1531, [93, 36, 5, 13], "L", [93, 36, 6, 13]),
    (1895, [94, 20, 17, 14], "O", [94, 20, 16, 14]),
    (1942, [93, 34, 24, 14], "L", [93, 34, 25, 14]),
    (1884, [92, 12, 22, 15], "S", [92, 12, 22, 16]),
    (1847, [93, 82, 7, 1], "L", [93, 82, 8, 1]),
    (1532, [94, 27, 5, 11], "L", [94, 27, 6, 11]),
    (1545, [94, 65, 68, 3], "L", [94, 65, 69, 3]),
)


def mixed(lib, rom, tmp, out, ed):
    from zipfile import ZipFile
    seed = tmp / "lilycove.sav"
    with ZipFile(ROOT / f"Aqui/provas-ia2-gen1-4/crise-sootopolis/ilhas-228/balcao/{ed}.zip") as z:
        seed.write_bytes(z.read("A/lilycove.sav"))
    s = Session(lib, rom, seed, tmp, out)
    controls, battles, saves = [], [], []
    try:
        dirs, a, b = CASES["Sea120-Sea124"]
        s.warp(a)
        for j in range(4):
            s.move(dirs[j % 2])
            pos = (b, a)[j % 2]
            rested = s.verify(pos)
        for j in range(30):
            s.action = "menu"
            s.g.press(8, 2, 85)
            if (not 1 <= s.read8(0x0203AEAE) <= 9 or s.read32(0x030067D8) != FIELD
                    or s.sample()["used"] <= rested["used"]):
                raise ValueError("Menu não abriu")
            s.action = "close"
            s.g.press(2, 2, 70)
            controls.append(s.verify(pos))
        stable(controls)
        if any(r["free"] < rested["free"] for r in controls):
            raise ValueError("O menu deixou memória ocupada")
        before = progress(s)
        saves.append(s.save(pos, tmp / "first.sav"))
        if before != progress(s):
            raise ValueError("Progresso mudou no primeiro Continue")
        port = harbor(s)
        print(ed, "porto", port, flush=True)
        for trainer, start, key, target in DUELS:
            s.warp(start)
            s.move(key)
            if s.g.unlocked() or s.position() != target:
                raise ValueError(f"Treinador {trainer} não viu o jogador")
            battles.append(fight(s, trainer, target))
            print(ed, "vitória", trainer, battles[-1]["free"], flush=True)
        stable(battles)
        if not all(progress(s)["wins"]):
            raise ValueError(f"Vitórias não registradas {progress(s)['wins']}")
        for j in range(4):
            before = progress(s)
            digest = s.save(target, tmp / f"continue-{j}.sav")
            if before != progress(s):
                raise ValueError("Progresso mudou no Continue")
            saves.append(digest)
        if len(controls) != 30 or len(battles) != 10 or len(saves) != 5:
            raise ValueError("Sessão incompleta")
        if len(saves) != len(set(saves)):
            raise ValueError("SAVE não avançou")
    except Exception as exc:
        s.close("mixed", str(exc))
        raise
    return dict(s.close("mixed"), menus=len(controls), battles=len(battles),
                saves=saves, progress=before, harbor=port)


def check_tower(data):
    """Comparar estados equivalentes sem compensar bytes na medição bruta."""
    from test_gen1_4_fechamento_376 import tower_phase

    west, east = [0, 27, 39, 47], [0, 26, 0, 67]
    rows = data["rows"]
    if len(rows) != 30:
        raise ValueError("Faltam travessias do contato sul 112 ↔ 111")
    groups = {"112": [], "111-on": [], "111-off": []}
    for i, row in enumerate(rows):
        if row["position"] != (east, west)[i % 2] or row["action"] != "LO"[i % 2]:
            raise ValueError("Ordem ou posição incorreta na travessia da torre")
        active = tower_phase(row)
        groups["112" if i % 2 else ("111-on" if active else "111-off")].append(row)
    # tower_phase já validou cada bloco, inclusive nas fases muito curtas.
    for group in groups.values():
        if len(group) >= 3:
            stable(group)
    end = data["end"]
    if (end["position"] != west or not end["control"] or end["surf"] or end["pending"]
            or end["ptr"] or end["tasks"] or end["frame"] - rows[-1]["frame"] != 360
            or (end["free"], end["largest"], end["headers"]) != (104224, 104224, 96)):
        raise ValueError("A torre ou o aviso da rota reteve memória após a volta")
    return {key: len(group) for key, group in groups.items()}


def mirage(lib, rom, seed, tmp, out):
    """Reutilizar o roteiro do #386 diretamente no cartucho candidato."""
    from runpy import run_path

    tower = run_path(str(ROOT / "Aqui/apoio-a-fechamento-376/campo.py"))["tower"]
    results = []
    layouts = set()
    for wait in (0, 17):
        s = Session(lib, rom, seed, tmp, out / f"tower-{wait}")
        try:
            s.seed_rng()
            data = tower(s, wait)
            phases = check_tower(data)
            layouts.update(r["ptr"] for r in data["rows"] if r["ptr"])
            (s.out / "phases.json").write_text(json.dumps(data, separators=(",", ":")) + "\n")
        except Exception as exc:
            s.close("crossing", str(exc))
            raise
        results.append(dict(s.close("crossing"), wait=wait, phases=phases,
                            raw_111_error=data["raw_111_error"], free=data["end"]["free"]))
    if layouts != {0x0201C3EC, 0x0201C7BC} or not any(r["phases"]["111-off"] for r in results):
        raise ValueError("Cobertura incompleta das fases e ordens de alocação da torre")
    return results


def run(args):
    root = args.output / args.edition
    root.mkdir(parents=True, exist_ok=True)
    seed = ROOT / f"Aqui/provas-ia2-gen1-4/24-insignias/{args.edition.lower()}-24-insignias.sav"
    rom = ROOT / f"roms/Pokemon-Journey-Gen1-4-{args.edition}.gba"
    if not __debug__ or seed.stat().st_size != 131072:
        raise ValueError("Asserções ou bateria indisponíveis")
    if len(CASES) != 8 or len(CASES.keys() - CONTROL) != 5:
        raise ValueError("Cobertura do #375 incompleta")
    if len(FINAL_CASES) != 20 or len(EXTRA) != 12:
        raise ValueError("Cobertura das rotas atuais incompleta")
    validate(ROOT, args.edition)
    with TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        regression = tmp / "374.gba"
        regression.write_bytes(rom_at_layer(ROOT, args.edition, "gen1-4-curvas-surf"))
        for old, file, label in [(True, regression, "374"), (False, rom, "final")]:
            report = {"rom": sha256(file.read_bytes()).hexdigest(), "cases": {}}
            for name in (CASES if old else FINAL_CASES):
                if old and name in CONTROL:
                    continue
                result = cross(args.lib, file, seed, tmp, root / label, name, old)
                report["cases"][name] = result
                print(args.edition, label, name, result["steps"], result["max_pending"], flush=True)
            if not old:
                report["tower"] = mirage(args.lib, file, seed, tmp, root / label)
                print(args.edition, "Mirage Tower", report["tower"], flush=True)
                report["mixed"] = mixed(args.lib, file, tmp, root / label, args.edition)
            (root / (label+".json")).write_text(json.dumps(report, indent=2)+"\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("lib", type=Path)
    parser.add_argument("edition", choices=("Normal","Hard"))
    parser.add_argument("output", type=Path)
    run(parser.parse_args())
