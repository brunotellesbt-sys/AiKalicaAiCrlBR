"""Apoio à IA A em #376. A preparação termina antes da primeira captura."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools/stability"), str(ROOT / "tools/hoenn")]
from run import Session, START, first_arrival, frame, progress, slots, stable
from test_gen1_4_vistas_376 import META, MOD, rom_at_layer
from test_gen1_4_fechamento_376 import tower_phase

# Superfície, fundo, VAR_ABNORMAL_WEATHER_LOCATION, x, y, idas e voltas.
# Um ponto por par recebe 30 travessias consecutivas. Nas demais aberturas
# verificamos um ciclo completo. Depois de cada série há um retorno via SAVE.
CASES = (
    (20, 55, 9, 11, 29, 15), (20, 55, 10, 21, 54, 1),
    (39, 50, 0, 65, 20, 15),
    (40, 56, 11, 9, 17, 15), (40, 56, 12, 54, 19, 1),
    (41, 51, 0, 45, 66, 15),
    (42, 52, 0, 30, 40, 15), (42, 52, 13, 58, 10, 1), (42, 52, 14, 62, 31, 1),
    (43, 53, 0, 38, 27, 15),
    (44, 54, 15, 17, 15, 15), (44, 54, 16, 43, 20, 1),
)


def prepare(s, surface, state, x, y):
    # Script temporário setmonmove 0, 2, MOVE_DIVE (291) e end.
    ctx = 0x030017D0
    s.write32(ctx, 0x100)
    for i, byte in enumerate((0x7B, 0, 2, 35, 1, 2)):
        s.write8(ctx + 16 + i, byte)
    s.write32(ctx + 8, ctx + 16)
    s.write8(ctx - 4, 1)
    s.write8(ctx - 3, 0)
    s.frames(40, 0)
    # Condição climática, contador de passos e repelente na cópia da bateria.
    for var, value in ((0x4037, state), (0x4038, 0), (0x4021, 500)):
        s.write16(s.read32(0x030052CC) + 0x2198 + 2 * (var - 0x4000), value)
    s.g.warp((0, surface), x, y)
    s.frames(100, 0)


def change_depth(s, dest, emerge):
    # O jogo reinicializa a memória no warp natural. Usar o mesmo tratamento
    # de transição do monitor, sem escrever mapa, posição ou modo do avatar.
    s.action = "setup"
    if emerge:
        s.g.press(2, 2, 42)
    for _ in range(20):
        s.g.press(1, 2, 45)
        if s.g.location() == (0, dest):
            s.frames(230, 0)
            return
    raise ValueError(f"Transição para {dest} não terminou em {s.position()}")


def dive(s, case):
    surface, deep, state, x, y, rounds = case
    prepare(s, surface, state, x, y)
    before = progress(s)
    rows = []

    def record(dest, label=None):
        row = s.verify([0, dest, x, y], surf=dest == surface)
        mode = s.read8(0x02001560) & 0x19
        if mode != (8 if dest == surface else 16) or progress(s) != before:
            raise ValueError(f"Avatar ou progresso incorreto em {row}")
        rows.append(dict(row, mode=mode, weather=s.g.var(0x4037)))
        if label:
            frame(s).save(s.out / f"{label}.png")

    record(surface, "superficie")
    for i in range(rounds):
        change_depth(s, deep, False)
        record(deep, None if i else "fundo")
        change_depth(s, surface, True)
        record(surface, None if i else "volta")
    if rounds >= 3:
        stable(rows[1::2])
        stable(rows[2::2])
    change_depth(s, deep, False)
    record(deep)
    s.action = "save"
    path = s.out / "fundo.sav"
    digest = s.g.save_continue(path)
    slots(path.read_bytes())
    s.action = "continue"
    s.frames(90, 0)
    record(deep, "continue")
    change_depth(s, surface, True)
    record(surface, "retorno")
    return dict(case=case, rows=rows, save=digest, progress=before)


def pulse(s):
    # heap() já conferiu o anel. Vincular o ponteiro da Torre Miragem a um
    # bloco ocupado real e ao índice da tarefa gravado no primeiro byte.
    ptr = s.read32(0x02035BD4)
    tasks = [i for i in range(16)
             if s.read8(0x03006D3C + i * 40 + 4)
             and s.read32(0x03006D3C + i * 40) == 0x081995F1]
    info = dict(ptr=ptr, tasks=tasks, flag=s.g.flag(0x14E))
    addr = START
    info["blocks"] = []
    while True:
        size, busy = s.read32(addr + 4) & 0x3FFFF, bool(s.read8(addr) & 1)
        info["blocks"].append([size, busy])
        if addr + 16 == ptr and busy:
            info.update(size=size, task=s.read8(ptr))
        addr = s.read32(addr + 12)
        if addr == START:
            break
    if ptr and "task" not in info:
        raise ValueError("Ponteiro da torre fora dos blocos em uso")
    return info


def tower(s, wait):
    west, east = [0, 27, 39, 47], [0, 26, 0, 67]
    s.frames(wait, 0)
    s.g.warp((0, 27), 39, 47)
    s.frames(100, 0)
    start = s.verify(west, surf=False)
    before = progress(s)
    rows = []
    captured = set()
    for direction in "LO" * 15:
        s.move(direction)
        row = s.verify(east if direction == "L" else west, surf=False)
        if progress(s) != before:
            raise ValueError("Progresso alterado entre as rotas 112 e 111")
        rows.append(dict(row, **pulse(s)))
        active = tower_phase(rows[-1])
        label = "112" if direction == "O" else ("ativa" if active else "inativa")
        if label not in captured:
            frame(s).save(s.out / f"{label}.png")
            captured.add(label)
    stable(rows[1::2])
    # Conservar o resultado bruto. Não suprimir o alerta de #384 nem
    # descontar uma tolerância de 216 bytes das medições do monitor.
    error = None
    try:
        stable(rows[::2])
    except ValueError as exc:
        error = str(exc)
    s.action = "reposo"
    s.frames(360, 0)
    end = s.verify(west, surf=False)
    if any(start[k] != end[k] for k in ("free", "largest", "headers", "used")):
        raise ValueError("A memória da Rota 112 não voltou ao estado inicial")
    return dict(start=start, rows=rows, raw_111_error=error, wait=wait, end=dict(end, **pulse(s)))


# Ponta no Atlas, partida, comandos de ida, alvo, tentativa contra recife.
# Não há ensaio na 42 desativada. O selo de Two Island cobre a extremidade
# antiga, o canal navegável fica mais a leste.
TIPS = {
    "23,97": ([94, 30, 20, 4], "L" * 10, [94, 30, 30, 4], "L"),
    "57,101": ([95, 99, 4, 12], "N" * 8 + "O" * 5, [0, 24, 39, 37], ""),
    "91,98": ([94, 48, 20, 4], "L" * 8 + "N" * 5, [0, 47, 61, 39], ""),
    "114,85": ([95, 86, 4, 4], "S" * 10, [95, 86, 4, 14], "S"),
    "141,39": ([95, 34, 12, 3], "O" * 13, [37, 45, 23, 124], ""),
    "157,69": ([92, 29, 4, 0], "N" * 8, [37, 15, 12, 39], ""),
    "168,106": ([94, 91, 4, 12], "S" * 10, [94, 91, 4, 22], "S"),
    "169,43": ([90, 25, 4, 4], "L" * 6 + "N" * 5, [37, 13, 10, 23], ""),
}


def tip(s, point):
    start, keys, target, barrier = TIPS[point]
    s.warp(start)
    before = progress(s)
    rows = [s.verify(start)]
    frame(s).save(s.out / "partida.png")
    for key in keys:
        s.move(key)
        if point == "157,69" and s.position() == target and not s.g.unlocked():
            first_arrival(s, target)
        if s.position() == rows[-1]["position"]:
            raise ValueError(f"Ida interrompida em {point}")
        rows.append(s.verify(s.position()))
    s.verify(target)
    if barrier:
        s.move(barrier)
        rows.append(s.verify(target))
    frame(s).save(s.out / "ponta.png")
    for key, row in zip(reversed(keys), reversed(rows[:len(keys)]), strict=True):
        s.move(key.translate(str.maketrans("NOLS", "SLON")))
        rows.append(s.verify(row["position"]))
    if progress(s) != before:
        raise ValueError(f"Progresso alterado em {point}")
    frame(s).save(s.out / "volta.png")
    return dict(point=point, rows=rows)


def execute(args, rom, seed, name, test):
    out = args.out / args.edition / name
    with TemporaryDirectory() as tmp:
        s = Session(args.lib, rom, seed, Path(tmp), out)
        try:
            report = test(s)
            report.update(rom=sha256(rom.read_bytes()).hexdigest(),
                          seed=sha256(seed.read_bytes()).hexdigest(),
                          frames=s.frames_run, samples=len(s.log),
                          min_free=min(r["free"] for r in s.log),
                          peak_used=max(r["used"] for r in s.log),
                          max_pending=max(r["pending"] for r in s.log),
                          allocation_errors=s.allocation_errors)
            (out / "campo.json").write_text(json.dumps(report, separators=(",", ":")) + "\n")
            print(args.edition, name, report["frames"], report["min_free"], flush=True)
        except Exception:
            frame(s).save(out / "falha.png")
            print(args.edition, name, s.log[-1:], flush=True)
            raise
        finally:
            s.c.stop()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("lib", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("edition", choices=("Normal", "Hard"))
    parser.add_argument("only", nargs="*")
    args = parser.parse_args()
    unknown = set(args.only) - {"torre", "torre-espera", "surf", *TIPS,
                                *(f"{c[0]+85}-{c[2]}" for c in CASES)}
    if unknown:
        parser.error(f"Trechos desconhecidos {unknown}")
    ed = args.edition
    seed = ROOT / f"Aqui/provas-ia2-gen1-4/24-insignias/{ed.lower()}-24-insignias.sav"
    with TemporaryDirectory() as tmp:
        rom = Path(tmp) / f"{ed}.gba"
        rom.write_bytes(rom_at_layer(ROOT, ed, MOD.name))
        if sha256(rom.read_bytes()).hexdigest() != META[ed]["rom_sha256"]:
            raise ValueError("ROM incompatível com os endereços da prova")
        for name, wait in (("torre", 0), ("torre-espera", 17)):
            if not args.only or name in args.only:
                execute(args, rom, seed, name, lambda s: tower(s, wait))
        for point in TIPS:
            if not args.only or "surf" in args.only or point in args.only:
                execute(args, rom, seed, point, lambda s: tip(s, point))
        for case in CASES:
            name = f"{case[0]+85}-{case[2]}"
            if not args.only or name in args.only:
                execute(args, rom, seed, name, lambda s: dive(s, case))


if __name__ == "__main__":
    main()
