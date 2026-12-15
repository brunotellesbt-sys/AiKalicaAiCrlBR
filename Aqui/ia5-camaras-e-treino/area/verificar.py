"""Test the existing and paged Pokédex in the real campaign. Use disposable saves."""

import argparse
import ctypes
from hashlib import sha256
import json
from pathlib import Path
import struct
import sys
import tempfile
from zipfile import ZipFile, ZIP_DEFLATED

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PACK = ROOT / "mods/hoenn/gen1-4-area-paginas"
sys.path[:0] = [str(HERE.parent / "lavender"), str(ROOT / "tools/unova")]
from provas import FIELD, Run, Services, open_area
from testar import screen
from bps import apply

AREA = slice(0x90495C, 0x9098B4)
ENTRY = struct.Struct("<HHBBBB")
FISH = (456, 457)
CONTROLS = (152, 153, 154, 284, 320, 321, 333, 334, 385, 386, 485, 488, 489, 490, 491, 492)
PILOTS = ROOT / "Aqui/provas-gen1-4/ia3/pilotos/provas.zip"


def digest(buf):
    return sha256(buf).hexdigest()


def locations(data):
    rows = {n: [] for n in range(1, 494)}
    for s, mid, x, y, _, cap in ENTRY.iter_unpack(data):
        if s in rows and cap in (0, 4):
            rows[s].append((mid, x, y))
    return rows


def future_table(ed, data):
    """Dry run of the IA 3 delta. Never transfer the entire table or ship this fixture."""
    with ZipFile(PILOTS) as z:
        before, after = [z.read(f"{ed}/area/v{version}/locations.bin") for version in (11, 12)]
    changes = [
        (a, b) for a, b in zip(ENTRY.iter_unpack(before), ENTRY.iter_unpack(after), strict=True) if a != b
    ]
    assert changes == [((n, 24417, 176, 99, 0, 4), (n, 24417, 178, 99, 0, 4)) for n in FISH]
    result = data
    for old, new in changes:
        (index,) = [i for i, r in enumerate(ENTRY.iter_unpack(result)) if r == old]
        pos = index * ENTRY.size
        result = result[:pos] + ENTRY.pack(*new) + result[pos + ENTRY.size :]
    assert sum(a != b for a, b in zip(data, result, strict=True)) == 2
    return result


def census(core, rom, seed, folder, rows):
    run = Run(core, rom, seed, folder, FIELD)
    try:
        svc = Services(run)
        counts = [svc.native(0x0817A0F8, n) for n in range(1, 494)]
        assert counts == list(map(len, rows.values()))
        assert [s for s, n in enumerate(counts, 1) if n > 32] == list(FISH)
        assert [s for s, n in enumerate(counts, 1) if n == 0] == [489]
        assert counts[319:321] == [29, 29] and counts[455:457] == [130, 130]
        assert sum(counts) == 975 and sum(min(32, n) for n in counts) == 779
        return counts
    finally:
        core.stop()


def visit(core, rom, seed, folder, n, records, phase, pics, *, focus_maps=()):
    run = Run(core, rom, seed, folder, FIELD)
    try:
        state = open_area(run, n)
        assert state
        points = [(x, y) for mid, x, y in records]
        active = points if phase != "antes" else points[:32]
        pages = [active[i : i + 32] for i in range(0, len(active), 32)] or [[]]
        summary = dict(
            registros=len(points), paginas=list(map(len, pages)), posicoes_distintas=len(set(active))
        )
        captions = []

        def check(index, zoom):
            page, focus = divmod(index, 32)
            assert core.read32(0x02009A74) == state and core.read16(state + 4) == n
            if phase != "antes":
                assert (core.read16(state + 48), core.read16(state + 50)) == (
                    page,
                    len(pages) if points else 0,
                )
            count = core.read8(state + 38)
            assert count == len(pages[page]) and count <= 32
            ids = [core.read8(state + 6 + i) for i in range(count)]
            assert len(set(ids)) == count and all(i < 64 for i in ids)
            sprites = [0x02039D50 + 68 * i for i in ids]
            coords = [(core.read16(s + 50), core.read16(s + 52)) for s in sprites]
            assert coords == pages[page], (n, phase, page, coords)
            assert (core.read8(state + 40), core.read8(state + 41)) == (zoom, focus), (
                n,
                phase,
                index,
                zoom,
            )
            if not points:
                return
            x, y = active[index]
            left, top = core.read8(state + 42), core.read8(state + 43)
            sprite = sprites[focus]
            pos = core.read16(sprite + 32), core.read16(sprite + 34)
            assert pos == ((x - left) * (1 + zoom) + 8, (y - top) * (1 + zoom) + 24), (n, index, pos)
            assert 0 <= pos[0] < 240 and 24 <= pos[1] < 136
            return pos

        def shot(tag):
            path = pics / f"{phase}-{n}-{tag}.png"
            screen(core).save(path)

        def focus_visible(pos):
            # Adjacent pins can overlap. Distinguish the yellow centre from the orange rim.
            for _ in range(49):
                if screen(core).getpixel(pos) == (255, 214, 33):
                    return True
                core.frames(1, 0)
            return False

        def footer():
            image = screen(core).crop((8, 136, 232, 160))
            ink = image.convert("L").point(lambda v: 255 if v > 150 else 0)
            assert ink.crop((0, 0, 224, 12)).getbbox() and ink.crop((0, 12, 224, 22)).getbbox()
            assert not ink.crop((0, 22, 224, 24)).getbbox()
            # The blinking markers near the southern edge can cover row 136.
            # Hash the actual text tiles, independently of sprite animation.
            window = 0x0203BD68 + 12 * core.read8(state + 39)
            assert (core.read8(window + 3), core.read8(window + 4)) == (28, 3)
            addr = core.read32(window + 8)
            assert 0x02000000 <= addr < 0x02040000
            return digest(bytes(core.read8(addr + i) for i in range(28 * 3 * 32)))

        for i in range(len(pages)):
            check(32 * i, 0)
            captions.append(footer())
            if n in FISH or phase == "campanha":
                shot(f"pagina-{i + 1}")
            run.press(128, wait=36)
        check(0, 0)
        assert len(set(captions)) == len(pages) and footer() == captions[0]
        summary["rodapes"] = captions
        if len(pages) > 1:
            for i in range(len(pages) - 1, -1, -1):
                run.press(64, wait=36)
                check(32 * i, 0)
                assert footer() == captions[i]
        if active:
            run.press(1, wait=60)
            directions = [(128, 1)]
            if phase != "antes" and len(active) > 1:
                directions.append((64, -1))
            steps = 0
            visible = 0
            for key, sign in directions:
                for step in range(len(active)):
                    index = (step * sign) % len(active)
                    pos = check(index, 1)
                    if sign == 1 and records[index][0] in focus_maps:
                        mid, x, y = records[index]
                        assert focus_visible(pos), (n, mid, index, pos)
                        summary.setdefault("mapas", []).append([mid, x, y, index + 1, *pos])
                        shot(f"mapa-{mid}")
                    if n in FISH and phase != "antes" and sign == 1:
                        assert focus_visible(pos), (phase, n, index, pos)
                        visible += 1
                        if index in (98, 129) or (phase == "v13" and index == 130):
                            shot(f"zoom-{index + 1}")
                    if n in FISH and sign == 1 and index == 31:
                        assert points[index] == (203, 86)
                        yellow = focus_visible(pos)
                        assert yellow == (phase != "antes")
                        summary["centro_amarelo_32"] = yellow
                        shot("zoom-32")
                    steps += 1
                    run.press(key, wait=24)
                check(0, 1)
            summary["passos_zoom"] = steps
            if n in FISH and phase != "antes":
                assert visible == len(points)
                summary["centros_conferidos"] = visible
            run.press(1, wait=48)
            check(0, 0)
            assert footer() == captions[0]
        run.press(2, wait=160)
        assert not core.read32(0x02009A74)
        return summary
    finally:
        core.stop()


def format_report(proof):
    text = json.dumps(proof, ensure_ascii=False, indent=2)
    # Retain all 493 counts without expanding the two lists to 986 lines.
    counts = proof["campanha"]["contagem"]
    return text.replace(json.dumps(counts, indent=2).replace("\n", "\n    "), json.dumps(counts)) + "\n"


def test(ed, source, bridge, output, quick=False):
    meta = json.loads((PACK / "manifest.json").read_bytes())[ed]
    base = source.read_bytes()
    delta = (PACK / f"{ed}.bps").read_bytes()
    assert digest(base) == meta["parent_sha256"] and digest(delta) == meta["bps_sha256"]
    new = apply(delta, base)
    assert digest(new) == meta["rom_sha256"]
    assert new[AREA] == base[AREA] and digest(new[AREA]) == meta["locations_sha256"]
    future = future_table(ed, new[AREA])
    seed = ROOT / f"Aqui/provas-ia2-gen1-4/24-insignias/{ed.lower()}-24-insignias.sav"
    core = ctypes.CDLL(str(bridge.resolve()))
    core.image.restype = ctypes.c_void_p
    proof = dict(edicao=ed, partida=digest(seed.read_bytes()), tabela=digest(new[AREA]))
    with tempfile.TemporaryDirectory() as td:
        folder = Path(td)
        pics = folder / "imagens"
        pics.mkdir()
        testdata = new[: AREA.start] + future + new[AREA.stop :]
        for phase, buf in (("antes", base), ("campanha", new), ("simulacao", testdata)):
            path = folder / f"{phase}.gba"
            path.write_bytes(buf)
            rows = locations(buf[AREA])
            result = dict(sha256=digest(buf), entradas={})
            if phase != "simulacao":
                counts = census(core, path, seed, folder, rows)
                result["contagem"] = counts
                result["total"] = sum(min(32, k) for k in counts) if phase == "antes" else sum(counts)
            species = FISH + CONTROLS if phase != "simulacao" else FISH
            for n in species if not quick else tuple(s for s in species if s in (456, 320, 489)):
                print(ed, phase, n, flush=True)
                case = visit(core, path, seed, folder, n, rows[n], phase, pics)
                if n in FISH:
                    assert rows[n][98] == (24417, 178 if phase == "simulacao" else 176, 99)
                    case["registro_99"] = rows[n][98]
                    assert case["paginas"] == ([32] if phase == "antes" else [32, 32, 32, 32, 2])
                elif phase == "campanha":
                    assert case["rodapes"] == proof["antes"]["entradas"][n]["rodapes"]
                result["entradas"][n] = case
            proof[phase] = result
        assert proof["antes"]["contagem"] == proof["campanha"]["contagem"]
        proof["imagens"] = {}
        with ZipFile(output.with_suffix(".zip"), "w", compression=ZIP_DEFLATED) as z:
            for path in sorted(pics.glob("*.png")):
                proof["imagens"][path.name] = digest(path.read_bytes())
                z.write(path, path.name)
        output.write_text(format_report(proof))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Use Python sem -O para ativar as verificações")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ed", choices=["Normal", "Hard"])
    for key in ("source", "bridge", "output"):
        parser.add_argument(key, type=Path)
    parser.add_argument("--quick", action="store_true")
    test(**vars(parser.parse_args()))
