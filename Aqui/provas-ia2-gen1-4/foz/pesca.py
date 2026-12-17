"""Capturas e pinos da foz. Carrega apenas as baterias das salas novas."""

import argparse
import json
import sys
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TOOLS = ROOT / "Aqui/ia5-camaras-e-treino"
sys.path[:0] = [str(TOOLS / name) for name in ("habitats-234", "varas")]
from area_234 import AREA, bridge, digest, locations, visit
import verificar
from divisas_248 import Trip, ACTION, FIELD, DEX, Run, fingerprint, stock_ball, throw
from habitats import cells, path_for
from testar_varas import cast, inventory

# Arquivos de saída de duas etapas do percurso sem Waterfall.
START = {7: ("028", 23, 15, 563), 8: ("072", 2, 3, 142)}


def enable_dex(g):
    # As baterias com Surf foram preparadas antes de obter a Pokédex.
    from provas import Services

    Services(g).native(0x0811E630, 0xB57)
    assert g.flag(0xB57)


def phase(t, badges):
    c = t.c
    sb = c.read32(0x030052CC)
    for bank in (0xB5D, 0x1AB0):
        for index in range(8):
            flag = bank + index
            at = sb + 0x1E30 + flag // 8
            bit = 1 << (flag % 8)
            c.write8(at, (c.read8(at) & ~bit) | (bit if index < badges // 2 else 0))
    assert t.svc.native(0x081799CC) == badges // 6


def samples(t, number):
    native = t.svc.native
    mid = 0x6000 + number
    assert native(0x08171074, mid) == 29
    result = {}
    for badges, expected in [(0, {170}), (6, {170, 171}), (12, {171})]:
        phase(t, badges)
        for kind in (1, 3):
            assert native(0x08179D3C, kind)
            rolls = Counter(native(0x08179A78, 1, kind) for _ in range(48))
            assert set(rolls) == expected, (number, badges, kind, rolls)
            for species in rolls:
                assert native(0x081755C4, 96, number, species)
                assert native(0x081799F4, species)
            result[f"{badges}-{kind}"] = dict(rolls)
    return result


def surf(t):
    # Toda a busca fica em duas casas contíguas dentro do mapa novo.
    for key in "RL" * 200:
        if t.move(key, search=True):
            break
    else:
        raise AssertionError("Sem encontro de Surf")
    t.c.frames(500, 0)
    for _ in range(75):
        if fingerprint(t.g, (154, 126, 233, 151)) == ACTION:
            return len(t.track), t.c.read16(0x02000460)
        t.g.press(1, wait=45)
    raise AssertionError("Menu de batalha")


def field(t, number, item):
    _, x, y, _ = START[number]
    g, c = t.g, t.c
    native = t.svc.native
    start = (0x6000 + number, x, y, 8)
    assert t.state() == start and native(0x081799CC) == 0
    text = c.read32(0x030052D0) + 30
    c.write8(text, (c.read8(text) & ~7) | 2)
    enable_dex(g)
    stock_ball(g)
    t.repel(0)
    phase(t, 12 if item == 711 else 0)
    t.shot("inicio")
    if item:
        if inventory(g, item) == (0, 0):
            assert native(0x0816869C, item, 1)
        attempts, dex = cast(g, item)
    else:
        attempts, dex = surf(t)
    assert dex == (171 if item == 711 else 170), (item, dex)
    t.shot("batalha")
    throw(g)
    c.frames(120, 0)
    assert g.unlocked() and native(DEX, dex, 1)
    pos = t.state()
    assert pos == start or (not item and pos == (start[0], x + 1, y, 8))
    t.shot("captura")
    sha = t.svc.save_and_continue(t.dest / "captura.sav")
    assert t.state() == pos and g.unlocked() and native(DEX, dex, 1)
    t.shot("continue")
    if pos != start:
        t.repel(250)
        t.move("L")
    assert t.state() == start
    return dict(
        especie=dex,
        posicao=pos,
        save=sha,
        imagens=t.frames,
        tentativas=attempts,
        passos=t.track,
    )


def dex(c, rom, seed, tmp, points, out):
    def after_continue(*args):
        game = Run(*args)
        assert game.location() == (96, 8) and game.position() == START[8][1:3]
        enable_dex(game)
        return game

    results = {}
    with patch.object(verificar, "Run", after_continue):
        for species in (170, 171):
            report = visit(
                c,
                rom,
                seed,
                tmp,
                species,
                points[species],
                "campanha",
                out,
                focus_maps=(29,),
            )
            assert [r[:3] for r in report["mapas"]] == [[29, 26, 71]]
            results[species] = report
    return results


def run(lib, ed, out):
    c = bridge(lib)
    rom = ROOT / "roms" / path_for(ed)
    data = rom.read_bytes()
    points = locations(data[AREA])
    report = dict(rom=digest(data), salas={}, area={})
    with ZipFile(HERE / "provas.zip") as z, TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        for number, (prefix, x, y, count) in START.items():
            entries = [
                s
                for s in z.namelist()
                if s.startswith(f"{ed}/sem/{prefix}-") and s.endswith("/local.sav")
            ]
            (name,) = entries
            log = json.loads(z.read(name.replace("local.sav", "registro.json")))
            assert log["rom"] == report["rom"]
            seed = tmp / "entrada.sav"
            seed.write_bytes(z.read(name))
            grid, _ = cells(data, 0x6000 + number)
            assert Counter(cell[2] for cell in grid.values() if cell[2]) == {3: count}
            assert grid[x, y][2] == grid[x + 1, y][2] == 3
            row = dict(
                origem=name, sha=digest(seed.read_bytes()), agua=count, capturas={}
            )
            report["salas"][number] = row
            for item in (None, 0, 709, 710, 711):
                folder = out / f"96-{number}" / str(item)
                folder.mkdir(parents=True, exist_ok=True)
                g = Run(c, rom, seed, tmp, FIELD)
                try:
                    t = Trip(g, folder)
                    assert t.state() == (0x6000 + number, x, y, 8)
                    if item is None:
                        row["sorteios"] = samples(t, number)
                    else:
                        row["capturas"][item] = field(t, number, item)
                        print(
                            ed,
                            number,
                            item,
                            row["capturas"][item]["especie"],
                            flush=True,
                        )
                finally:
                    c.stop()
        report["area"] = dex(c, rom, seed, tmp, points, out)
    return report


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Execute sem -O")
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("lib", type=Path)
    p.add_argument("ed", choices=["Normal", "Hard"])
    p.add_argument("out", type=Path)
    a = p.parse_args()
    dest = a.out / a.ed
    result = run(a.lib, a.ed, dest)
    (dest / "resultados.json").write_text(json.dumps(result, indent=2) + "\n")
