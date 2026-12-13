"""Prepare public saves, then test each battery on the public game and the private landing."""

import argparse
import ctypes
import json
from pathlib import Path
from runpy import run_path
import struct
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile

from encontros_lavender import DEX, ROOT, Services, candidate, digest, maps, play
from build_gen1_4_good_rod import FUCHSIA_GIFT, GOOD_ROD, ROUTE118_GIFT
from cavernas import HALL
from interiores_teste import HALL as ORIGINAL, campaign_maps
from provas import battle
from teste import MOON, OLD, SAVE_FLAGS, enter_branch, go_out, place

SEEDS = ROOT / "Aqui/provas-ia2-gen1-4"
latest = run_path(str(ROOT / "Aqui/ia5-camaras-e-treino/varas/conferir.py"))["latest"]


def badges(run):
    return [sum(run.flag(first + i) for i in range(8)) for first in (0xB5D, 0x1AB0, 0x1040)]


def parent(core, rom, save, tmp):
    with play(core, rom, save, tmp) as run:
        svc = Services(run)
        assert badges(run) == [0, 0, 0] and run.location() == (38, 0)
        assert run.position() == (2, 5) and run.var(0x40DC) == 12
        starter = int.from_bytes(svc.block(0x020365CC, 0)[2][:2], "little") & 0x7ff
        assert starter == 7
        amounts = []
        for n in range(3):
            amounts.append(svc.native(0x08168450, GOOD_ROD))
            assert run.flag(FUCHSIA_GIFT) == run.flag(ROUTE118_GIFT) == bool(n)
            run.press(64, 2, 22)
            run.press(1, wait=165)
            assert not run.unlocked()
            for _ in range(55):
                if run.unlocked():
                    break
                run.press(1, wait=78)
            assert run.unlocked()
            if n == 1:
                svc.save_and_continue(tmp / "father.sav")
        amounts.append(svc.native(0x08168450, GOOD_ROD))
        assert amounts == [0, 1, 1, 1]
        return dict(inicial=starter, quantidades=amounts)


def gate(core, rom, save, tmp, cart, record, eligible):
    with play(core, rom, save, tmp) as run:
        if eligible:
            place(run, HALL, (14, 19))
        assert run.location() == HALL and run.position() == (14, 19)
        assert badges(run) == ([8, 8, 8] if eligible else [7, 8, 8])
        steps = enter_branch(run, cart, record)
        dex = record["national_dex"]
        assert not run.flag(SAVE_FLAGS[dex]) and 1 in run.visible()
        if eligible:
            battle(run, dex, str(dex))
            result = "batalha"
        else:
            run.press(64, 2, 13)
            run.press(1, wait=67)
            assert not run.unlocked()
            start = cart.symbols["JourneySanctuary_LockedText"] - 0x08000000
            text = cart.rom[start:cart.rom.index(b"\xff", start) + 1]
            assert text == bytes(core.read8(0x0203AEC0 + i) for i in range(len(text)))
            run.press(1, wait=80)
            assert run.unlocked() and core.read16(0x02001506) == 0
            go_out(run, cart, record)
            assert run.location() == HALL
            result = "bloqueio"
        return dict(dex=dex, passos=steps, resultado=result)


def specimen(core, species):
    """Compare all 80 bytes of the captured Pokémon, including EVs and IVs."""
    pc = core.read32(0x030052D8)
    found = []
    for where, base, size, qty in (("equipe", 0x020365CC, 100, 6), ("PC", pc + 4, 80, 420)):
        for i in range(qty):
            addr = base + size * i
            pid = core.read32(addr) & 0xFFFFFFFF
            if not pid:
                continue
            key = (pid ^ core.read32(addr + 4)) & 0xFFFFFFFF
            growth = core.read8(0x08AAEE30 + pid % 24)
            if (core.read32(addr + 32 + 12 * growth) ^ key) & 0x7FF != species:
                continue
            data = struct.pack("<12I", *((core.read32(addr + 32 + 4 * j) ^ key) & 0xFFFFFFFF
                                         for j in range(12)))
            assert sum(struct.unpack("<24H", data)) & 0xFFFF == core.read16(addr + 28)
            found.append(dict(local=where, posicao=i + 1, dex=species,
                              sha256=digest(bytes(core.read8(addr + j) for j in range(80)))))
    assert len(found) == 1, found
    return found[0]


def old_capture(core, rom, save, tmp, cart, record, pilot):
    with play(core, rom, save, tmp) as run:
        svc = Services(run)
        before = specimen(core, 491)
        for step in range(2):
            if step:
                svc.save_and_continue(tmp / "darkrai.sav")
            assert run.location() == (97, 16) and run.position() == (15, 5)
            assert run.flag(SAVE_FLAGS[491]) and 1 not in run.visible() and svc.native(DEX, 491, 1)
            assert specimen(core, 491) == before
        go_out(run, cart, record)
        go_out(run, cart, MOON if pilot else ORIGINAL)
        outside = (*run.location(), *run.position())
        assert outside == ((99, 1, 34, 20) if pilot else (92, 36, 20, 18)), outside
        run.c.frames(180, 0)  # Finish the outdoor entrance animation before opening START.
        svc.save_and_continue(tmp / "outside.sav")
        assert run.flag(SAVE_FLAGS[491]) and specimen(core, 491) == before
        return dict(darkrai=before, exterior=outside)


def prizes(save):
    key, block = latest(save.read_bytes())
    pocket = struct.iter_unpack("<HH", block[0x560:0x560 + 4 * 620])
    items = sorted((item, q ^ key) for item, q in pocket if 792 <= item <= 794)
    assert items == [(792, 1), (793, 1), (794, 1)]
    return items


def champion(core, rom, save, tmp, order, target):
    with play(core, rom, save, tmp) as run:
        party = bytes(core.read8(0x020365CC + i) for i in range(600))
        items = prizes(save)
        for step in range(2):
            if step:
                Services(run).save_and_continue(target)
                assert prizes(target) == items
            assert run.location() == (1, 1) and run.position() == (6, 6)
            assert badges(run) == [8, 8, 8] and run.var(0x40DC) == 12
            assert (run.flag(0xB5A), run.flag(0x1AC2)) == (order == "A", order == "B")
            assert run.flag(0x1050) and run.flag(0x1051) and run.var(0x40FE) == 7
            assert party == bytes(core.read8(0x020365CC + i) for i in range(600))
        return dict(titulo="Hoenn" if order == "A" else "Kanto", equipe=digest(party),
                    insignias=badges(run), itens=items)


def exercise(core, ed, games, tmp, archive):
    public = games / f"Pokemon-Journey-Gen1-4-{ed}.gba"
    original = public.read_bytes()
    pack = ROOT / "mods/hoenn/gen1-4-varas-sevii"
    meta = json.loads((pack / "manifest.json").read_bytes())[ed]
    final = json.loads((pack.parent / "gen1-4-fachadas-tutor/manifest.json").read_bytes())[ed]
    assert digest(original) == final["rom_sha256"] and final["parent_sha256"] == meta["rom_sha256"]
    trial = tmp / f"{ed}.gba"
    merged = candidate(original, ed)
    trial.write_bytes(merged)
    records, coast, _ = maps(merged, original)
    current = campaign_maps(original, records.values())
    # Only the two unchanged lunar rooms and the hall are walked in both builds.
    result = dict(publica=final["rom_sha256"], piloto=digest(merged), arquivos={}, testes={})
    first, low, legacy = (tmp / name for name in ("Pallet.sav", "Lua.sav", "Darkrai-161.sav"))
    for source, dest, room, pos in [
        (ROOT / "Aqui/ia6-kanto/saves/normal-pallet.sav", first, (38, 0), (2, 5)),
        (SEEDS / f"24-insignias/{ed.lower()}-23-norman.sav", low, HALL, (14, 19)),
    ]:
        with play(core, public, source, tmp) as run:
            place(run, room, pos)
            Services(run).save_and_continue(dest)
    case, = [r for r in json.loads((OLD / f"{ed}.json").read_bytes())["cases"] if r["dex"] == 491]
    with ZipFile(OLD / f"{ed}.zip") as z:
        legacy.write_bytes(z.read(case["save"]))
    assert digest(legacy.read_bytes()) == case["sha256"]
    hall = {}
    with ZipFile(SEEDS / f"crise-sootopolis/retorno/{ed}.zip") as z:
        for order in ("A", "B"):
            row = json.loads(z.read(f"{order}/resultado.json"))
            assert row["rom_sha256"] == meta["parent_sha256"]
            hall[order] = tmp / f"{order}-205.sav"
            hall[order].write_bytes(z.read(f"{order}/pos-jogo.sav"))
            assert digest(hall[order].read_bytes()) == row["etapas"][1]["save"]["save_sha256"]
    for label, rom in (("publica", public), ("piloto", trial)):
        cart = current if rom == public else coast
        print(ed, label, "Pallet e 23 insígnias", flush=True)
        tests = result["testes"][label] = dict(
            inicio=parent(core, rom, first, tmp),
            antes=[gate(core, rom, low, tmp, cart, records[d], False) for d in (488, 491)],
        )
        print(ed, label, "captura do #161", flush=True)
        tests["legado"] = old_capture(core, rom, legacy, tmp, cart, records[491], rom == trial)
        tests["liga"] = {}
        for order, dex in (("A", 488), ("B", 491)):
            print(ed, label, order, "pós-jogo e sala", dex, flush=True)
            target = tmp / f"{order}-atual.sav" if rom == public else tmp / "teste.sav"
            src = hall[order] if rom == public else tmp / f"{order}-atual.sav"
            state = champion(core, rom, src, tmp, order, target)
            state["sala"] = gate(core, rom, target, tmp, cart, records[dex], True)
            tests["liga"][order] = state
    a, b = result["testes"].values()
    assert all(a[k] == b[k] for k in ("inicio", "antes", "liga"))
    assert a["legado"]["darkrai"] == b["legado"]["darkrai"]
    for save in (first, low, legacy, tmp / "A-atual.sav", tmp / "B-atual.sav"):
        raw = save.read_bytes()
        assert len(raw) == 131072
        result["arquivos"][save.name] = digest(raw)
        archive.writestr(f"{ed}/{save.name}", raw)
    return result


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Execute sem -O")
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("games", "bridge", "out"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    core = ctypes.CDLL(str(args.bridge.resolve()))
    core.image.restype = ctypes.c_void_p
    args.out.mkdir(parents=True, exist_ok=True)
    report = {}
    with ZipFile(args.out / "saves.zip", "w", compression=ZIP_DEFLATED) as archive:
        for ed in ("Normal", "Hard"):
            with TemporaryDirectory() as folder:
                report[ed] = exercise(core, ed, args.games.resolve(), Path(folder), archive)
    (args.out / "referencias.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n")
