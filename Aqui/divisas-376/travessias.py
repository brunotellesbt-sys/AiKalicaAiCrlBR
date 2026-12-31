"""Testar por controles no mGBA. Apenas a partida de cada trecho é preparada."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from inventario import ROOT, inventory, rom

sys.path.insert(0, str(ROOT / "tools/stability"))
from run import Session, frame, stable

RETURN = {"L": "O", "S": "N", "N": "S", "O": "L"}


class Crossing(Session):
    def cross(self, button, expected):
        before = self.position()
        self.move(button)
        if self.position() != expected or not self.g.unlocked():
            # O callback de campo pode voltar antes de a câmera assentar.
            # Dar tempo ao passo em curso, sem empurrar o jogador outra casa.
            self.delays.append(self.sample())
            self.frames(90, 0)
            if not self.g.unlocked():
                self.g.resume_walk()  # ligação do PokéNav ou encontro
                self.frames(60, 0)
            if self.position() == before:
                self.move(button)
                self.frames(90, 0)
        if self.settle:
            self.frames(self.settle, 0)
        return self.verify(expected)

    def verify(self, expected):
        row = self.sample(True)
        if not row["control"] or row["surf"] != self.water or row["position"] != expected or row["pending"]:
            raise ValueError((expected, row))
        return row


def rustboro(s, start, city):
    # Esta bateria ainda oferece o tutorial do PokéNav. Terminar a ligação
    # com Stone por controles e voltar a pé antes de medir as 30 travessias.
    s.move("S")
    if s.position() != city:
        if s.position() != city[:3] + [1] or s.g.unlocked():
            raise ValueError(("Rustboro", s.position()))
        for _ in range(30):
            if frame(s).getpixel((177, 24)) == (99, 99, 99):
                break
            s.g.press(1, 2, 75)
        else:
            raise ValueError("Menu do tutorial ausente")
        for key in [128] * 3 + [1] * 5 + [128] * 2:
            s.g.press(key, 2, 75)
        for i in range(36):
            s.g.press(1, 2, 75 if i == 0 else 44)
        for _ in range(18):
            if s.g.unlocked():
                break
            s.g.press(2, 2, 44)
        s.verify(city[:3] + [1])
        s.cross("N", city)
    s.verify(city)
    s.cross("N", start)


def measure(s, name, entry, choice, save):
    points = entry["choices"]
    if choice is None:
        # Usar a passagem norte entre as rotas 112 e 111.
        choice = 1 if name == "Route112-L-Route111" else len(points) // 2
    x, y, u, v = points[choice]
    a = entry["origin"] + [x, y]
    b = entry["target"] + [u, v]
    d = entry["direction"]
    # Evitar o redirecionamento da Rota 119 e a chamada no warp de Slateport.
    if name in ("Route119-S-Route118", "SlateportCity-L-Route134"):
        a, b, d = b, a, RETURN[d]
    s.settle = 200 if "SlateportCity" in name else 0
    s.water = entry["mode"] == "Surf"
    s.log.clear()
    s.delays = []
    s.warp(a)
    if name == "Route115-S-RustboroCity":
        rustboro(s, a, b)
    steps = [s.verify(a)]
    frame(s).save(s.out / f"{name}-0.png")
    for i in range(1, 31):
        steps.append(s.cross(d if i % 2 else RETURN[d], b if i % 2 else a))
        if i in (1, 2, 30):
            frame(s).save(s.out / f"{name}-{i}.png")
    stable(steps[1::2])
    stable(steps[2::2])
    result = dict(steps=steps, peak=max(r["used"] for r in s.log))
    if save:
        s.frames(120, 0)
        s.verify(a)
        result["save"] = s.save(a, s.out / f"{name}.sav")
        after = [s.log[-1]]
        for button, target in [(d, b), (RETURN[d], a)]:
            after.append(s.cross(button, target))
        result["continue"] = after
        frame(s).save(s.out / f"{name}-continue.png")
    result["delays"] = s.delays
    return result


def run(args):
    cart = rom(args.edition)
    seed = ROOT / f"Aqui/provas-ia2-gen1-4/24-insignias/{args.edition.lower()}-24-insignias.sav"
    data = cart.read_bytes()
    digest = sha256(data).hexdigest()
    rows = inventory(data)
    out = args.folder / args.edition
    invalid = set(args.names) - {k for k, r in rows.items() if r["choices"]}
    if invalid:
        raise ValueError(f"Sem passagem lateral para {sorted(invalid)}")
    failures = []
    s = None
    with TemporaryDirectory() as tmp:
        try:
            for name, entry in sorted(rows.items(), key=lambda t: ("Scene064" not in t[0], t[0])):
                if not entry["choices"] or args.names and name not in args.names:
                    continue
                if s is None:
                    s = Crossing(args.lib, cart, seed, Path(tmp), out)
                    batch = 0
                # Não aceitar uma medição anterior se esta execução falhar.
                log = out / f"{name}.json"
                log.unlink(missing_ok=True)
                try:
                    result = measure(s, name, entry, args.choice, "Scene064" in name)
                except Exception as exc:
                    frame(s).save(out / f"{name}-falha.png")
                    failure = dict(rom=digest, name=name, error=repr(exc),
                                   steps=[r for r in s.log if r["field"]])
                    (out / f"{name}-falha.json").write_text(json.dumps(failure) + "\n")
                    print(name, "FALHA", repr(exc), s.position(), flush=True)
                    s.c.stop()
                    s = None
                    failures.append(name)
                    continue
                result.update(rom=digest, name=name)
                log.write_text(json.dumps(result, separators=(",", ":"))+"\n")
                print(name, "ok", flush=True)
                # Concluir a sessão apenas ENTRE divisas. Limitar a mistura
                # de eventos de mapas diferentes na mesma bateria de ensaio.
                batch += 1
                if batch == 5 or "Scene064" in name:
                    s.c.stop()
                    s = None
        finally:
            if s is not None:
                s.c.stop()
    if failures:
        raise SystemExit(failures)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("lib", type=Path)
    parser.add_argument("edition", choices=["Normal", "Hard"])
    parser.add_argument("folder", type=Path)
    parser.add_argument("names", nargs="*")
    parser.add_argument("--choice", type=int)
    if not __debug__:
        raise SystemExit("Ative as asserções do Python.")
    run(parser.parse_args())
