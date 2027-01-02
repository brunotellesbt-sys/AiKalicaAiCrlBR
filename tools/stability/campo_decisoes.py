"""Exercitar as decisões de Surf e as divisas de Fallarbor por controles no mGBA, nas ROMs de entrega."""

from hashlib import sha256
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from run import Session, frame, ROOT
from habitats_385 import prepare
from validate_atlas_approved_routes import capture_atlas

SYM = dict(
    gMain=0x030067D4,
    sNumStartMenuActions=0x0203AEAE,
    sCurrentStartMenuActions=0x0203AEA0,
    sStartMenuItems=0x09091950,
    StartMenuWorldMapCallback=0x0821E0E8,
    sStartMenuCursorPos=0x0203AE9C,
    CB2_JourneyWorldMap=0x0817AAC4,
    sJourneyWorldMap=0x02009A78,
)
INVERSE = str.maketrans("NOLS", "SLON")
BORDERS = {
    "sul": ([0, 44, 51, 38], "S"),
    "leste": ([0, 44, 78, 33], "L"),
    "oeste": ([94, 25, 1, 9], "O"),
}


def mata_fallarbor(s, out):
    """Ver o mesmo trecho antes e depois de atravessar cada divisa."""
    steps = {}
    for label, start, key, dest, offset in (
        ("museu", [0, 13, 0, 25], "O", [0, 29, 39, 25], 16),
        ("ginasio", [0, 13, 19, 18], "L", [0, 28, 0, 18], -16),
    ):
        prepare(s, start, False)
        path = [start]
        # A faixa abaixo dos pés exclui o sprite e a placa de nome da rota.
        x = 112 if key == "O" else 128
        expected = frame(s).crop((x, 104, x + 64, 160)).tobytes()
        for button, pos, dx in [(key, dest, offset), (key.translate(INVERSE), start, 0)]:
            s.move(button)
            s.frames(36, 0)
            s.verify(pos, surf=False)
            path.append(pos)
            pic = frame(s)
            pic.save(out / f"fallarbor-{label}-{pos[1]}.png")
            if pic.crop((x+dx, 104, x+dx+64, 160)).tobytes() != expected:
                raise ValueError(f"Mata de Fallarbor muda na travessia de {label} em {pos}")
        steps[f"fallarbor-{label}"] = path
    for x, y, button in ((1, 26, "S"), (19, 22, "L")):
        pos = [0, 13, x, y]
        prepare(s, pos, False)
        s.move(button)
        s.verify(pos, surf=False)
        frame(s).save(out / f"fallarbor-{x}-{y}.png")
    return steps


def ponte(s, out):
    """Aproximação pelos dois lados, limite do Surf e ligação a pé com o navio."""
    steps = {}
    for lado, x in (("oeste", 16), ("leste", 37)):
        pos = [37, 5, x, 32]
        prepare(s, pos, True)
        s.move("S")
        s.verify(pos)
        steps[lado] = [pos, s.position()]
        frame(s).save(out / f"{lado}.png")

    inicio = [37, 5, 23, 33]
    cais = [37, 5, 23, 34]
    navio = [35, 4, 32, 5]
    prepare(s, inicio, False)
    frame(s).save(out / "ponte.png")
    steps["ponte"] = [inicio]
    for nome, tecla, destino in (("cais", "S", cais), ("navio", "S", navio), ("volta", "N", cais)):
        s.move(tecla)
        s.frames(70, 0)
        s.verify(destino, surf=False)
        steps["ponte"].append(s.position())
        frame(s).save(out / f"{nome}.png")
    return steps


def verify(lib, edition, folder, out, historic=False):
    seed = ROOT / f"Aqui/provas-ia2-gen1-4/24-insignias/{edition.lower()}-24-insignias.sav"
    rom = folder / f"Pokemon-Journey-Gen1-4-{edition}.gba"
    out.mkdir(parents=True, exist_ok=True)
    report = dict(rom=sha256(rom.read_bytes()).hexdigest(), gps={}, steps={})
    with TemporaryDirectory() as tmp:
        s = Session(lib, rom, seed, Path(tmp), out)

        def screen(zoom):
            addr = s.read32(SYM["sJourneyWorldMap"])
            gps = [s.read8(addr + i) for i in (2060, 2061)]
            report["gps"][zoom] = gps
            frame(s).save(out / f"{zoom}.png")
            if gps != ([125, 96] if historic else [128, 96]):
                raise ValueError((edition, zoom, gps))

        def both(name, start, keys, end):
            prepare(s, start, True)
            path = [start]
            for i, key in enumerate(keys + keys[::-1].translate(INVERSE)):
                s.move(key)
                for _ in range(20):
                    if s.g.unlocked():
                        break
                    s.g.press(2, 3, 70)
                pos = s.position()
                if pos == path[-1]:
                    raise ValueError((name, i, key, pos))
                s.verify(pos)
                if pos[:2] != path[-1][:2]:
                    frame(s).save(out / f"{name}-{i + 1}.png")
                path.append(pos)
            if path[len(keys)] != end or path != path[::-1]:
                raise ValueError((name, path[len(keys)], path[-1]))
            report["steps"][name] = path
            print(edition, name, len(keys), "ida e volta", flush=True)

        try:
            for name, (pos, key) in BORDERS.items():
                prepare(s, pos, True)
                if name == "sul":
                    capture_atlas(
                        dict(
                            lib=s.c,
                            s=SYM,
                            press=lambda k: s.g.press(k, 2, 40),
                            step=lambda n: s.c.frames(n, 0),
                            picture=screen,
                        )
                    )
                    s.g.press(2, 2, 200)
                    s.g.press(2, 2, 90)
                    s.verify(pos)
                frame(s).save(out / f"{name}.png")
                s.move(key)
                if (s.position() != pos) != historic:
                    raise ValueError((name, pos, s.position()))
                s.verify(s.position())
                report["steps"][name] = [pos, s.position()]
            if not historic:
                # Só no preparo da saída, simular o nadador de 94.27 já vencido.
                # SCR_OP_SETTRAINERFLAG usa a tabela de flags do próprio jogo.
                ctx = 0x030017D0
                s.action = "setup"
                s.write32(ctx, 0x100)
                for i, byte in enumerate(bytes.fromhex("61 fc 05 02")):
                    s.write8(ctx + 16 + i, byte)
                s.write32(ctx + 8, ctx + 16)
                s.write8(ctx - 4, 1)
                s.write8(ctx - 3, 0)
                s.frames(60, 0)
                both("canal", [0, 45, 30, 39], "S" * 4 + "L" * 113 + "S" * 18, [94, 74, 4, 0])
                both("fuchsia", [91, 12, 3, 1], "NNNN", [37, 37, 11, 57])
                both("seafoam", [91, 53, 19, 1], "NNNN", [37, 38, 60, 17])
                both("lateral19", [37, 37, 22, 42], "L" * 6, [91, 41, 4, 3])
                both("rota6", [37, 24, 8, 39], "S", [37, 5, 20, 0])
                both("celadon", [96, 9, 51, 61], "L" * 5 + "S" * 10 + "L" * 12 + "S", [37, 5, 16, 32])
                both("rota11", [37, 29, 0, 12], "O" * 8 + "S" * 5 + "O" + "S" * 5 + "O" * 2, [37, 5, 37, 32])
                for i in range(6):
                    # Nos extremos, virar para leste antes ou depois do passo
                    # para sul. Repetir a mesma sequência invertida na volta.
                    curva = "LS" if i == 0 else "SL"
                    both(f"85-94-{i}", [93, 71, 11+i, 30],
                         "SSS" + curva * 9 + "S" * 15, [94, 4, 1+i, 1])
                both("encosta", [0, 8, 39, 62], "LLNN", [93, 71, 20, 55])
                both("leste94", [94, 4, 6, 1], "LL", [94, 5, 0, 1])
                both("sul94", [94, 4, 4, 6], "SS", [94, 12, 5, 0])
                both("norte85", [93, 71, 14, 0], "N", [93, 44, 4, 7])
                report["steps"].update(ponte(s, out))
                report["steps"].update(mata_fallarbor(s, out))
            if s.allocation_errors:
                raise ValueError(s.allocation_errors)
            (out / "campo.json").write_text(json.dumps(report, ensure_ascii=False) + "\n")
        finally:
            s.c.stop()


def verify_114(lib, edition, folder, out):
    """Cruzar pelos controles, abrindo o Big Map antes e depois em cada faixa."""
    seed = ROOT / f"Aqui/provas-ia2-gen1-4/24-insignias/{edition.lower()}-24-insignias.sav"
    rom = folder / f"Pokemon-Journey-Gen1-4-{edition}.gba"
    out.mkdir(parents=True, exist_ok=True)
    report = {"rom": sha256(rom.read_bytes()).hexdigest(), "pontos": {}}
    with TemporaryDirectory() as tmp:
        s = Session(lib, rom, seed, Path(tmp), out)

        def check(label, pos, expected):
            s.verify(pos)
            frames = {}
            frame(s).save(out / f"{label}.png")

            def snap(zoom):
                addr = s.read32(SYM["sJourneyWorldMap"])
                pin = [s.read8(addr + i) for i in (2060, 2061)]
                frame(s).save(out / f"{label}-{zoom}.png")
                if pin != expected:
                    raise ValueError((edition, pos, zoom, pin, expected))
                frames[zoom] = pin

            capture_atlas(dict(lib=s.c, s=SYM, press=s.g.press, step=lambda n: s.frames(n, 0), picture=snap))
            s.g.press(2, wait=200)
            s.g.press(2, wait=90)
            s.verify(pos)
            report["pontos"][label] = dict(pos=pos, gps=frames)

        try:
            for x in range(20, 25):
                shore = [92, 2, x, 7]
                pin = [23 if x == 24 else 22, 65]
                prepare(s, shore, True)
                check(f"mar-{x}", shore, pin)
                s.move("S")
                check(f"foz-{x}", [96, 7, x + 31, 0], pin)
                s.move("N")
                check(f"volta-{x}", shore, pin)

            # A saída antiga agora é uma margem contínua. O GPS acompanha
            # a posição na vertical em vez de fixar o jogador na curva.
            for y in range(17, 25):
                prepare(s, [95, 67, 6, y], True)
                s.move("L")
                check(f"oeste-{y}", [95, 67, 6, y], [13, 70 if y < 24 else 71])
            prepare(s, [95, 67, 1, 0], True)
            s.move("N")
            check("norte", [92, 0, 1, 23], [13, 67])
            prepare(s, [95, 67, 1, 24], True)
            for y in range(25, 32):
                s.move("S")
                check(f"canal-{y}", [95, 67, 1, y], [13, 71])
            s.move("S")
            check("sul", [95, 72, 1, 0], [13, 72])
            prepare(s, [96, 7, 62, 8], True)
            check("rio", [96, 7, 62, 8], [23, 66])
            s.move("L")
            check("114", [0, 29, 0, 16], [23, 66])
            if s.allocation_errors:
                raise ValueError(s.allocation_errors)
            (out / "gps.json").write_text(json.dumps(report, indent=2) + "\n")
            print(edition, "114 e 36, cinco colunas nos dois sentidos, 1× e 2×")
        finally:
            s.c.stop()


if __name__ == "__main__":
    lib, out = map(Path, sys.argv[1:3])
    for ed in sys.argv[3:] or ("Normal", "Hard"):
        verify(lib, ed, ROOT / "roms", out / ed / "depois")
        verify_114(lib, ed, ROOT / "roms", out / ed / "big-map-114")
