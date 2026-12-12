"""Exercise the #188 regression, migration, ticket, ferry and both Birth Island maps."""

import argparse
import ctypes
import json
import struct
import sys
import tempfile
from contextlib import contextmanager
from hashlib import sha256
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "Aqui/ia5-camaras-e-treino/bilhetes"))
from bilhetes import collect, distribution, gift_state
from provas import (
    DEX,
    FIELD,
    HARBOR,
    Run,
    Services,
    battle,
    end_without_catching,
    hall_of_fame,
    place,
    route,
    stock_ball,
    throw,
    transfer,
)
from testar import (
    BAG,
    BAG_POCKET,
    ChamberMaps,
    catch,
    check_area,
    enter_and_approach,
    go_out,
    rows,
    screen,
)

PATCH = ROOT / "mods/hoenn/gen1-4-birth-island"
ISLANDS = [(26, 58), (36, 56)]
RUSTURF, OLD = (24, 4), (98, 32)
SEEDS = ROOT / "Aqui/provas-ia2-gen1-4/24-insignias"
AURORA, PERMIT, SHOWN = 730, 0xBCB, 0x1AF


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def count(c):
    # Decrypt the growth substructure, then validate all four substructures.
    pc = c.read32(0x030052D8)
    found = []
    for kind, base, size, qty in [
        ("party", 0x020365CC, 100, 6),
        ("pc", pc + 4, 80, 420),
    ]:
        for i in range(qty):
            addr = base + i * size
            pid = c.read32(addr) & 0xFFFFFFFF
            if not pid:
                continue
            key = (pid ^ c.read32(addr + 4)) & 0xFFFFFFFF
            growth = c.read8(0x08AAEE30 + pid % 24)
            value = (c.read32(addr + 32 + 12 * growth) ^ key) & 0x7FF
            if value != 386:
                continue
            data = struct.pack(
                "<12I",
                *((c.read32(addr + 32 + 4 * j) ^ key) & 0xFFFFFFFF for j in range(12)),
            )
            checksum = sum(struct.unpack("<24H", data)) & 0xFFFF
            assert checksum == c.read16(addr + 28)
            found.append(
                {
                    "storage": kind,
                    "slot": i + 1,
                    "species": value,
                    "pid": hex(pid),
                    "checksum": hex(checksum),
                }
            )
    return found


def boot(core, rom, seed, tmp):
    @contextmanager
    def load(save=seed, cartridge=rom):
        run = Run(core, cartridge, save, tmp, FIELD)
        try:
            yield run, Services(run)
        finally:
            core.stop()

    return load


def talk(run, out=None, cancel=False):
    run.press(64, 2, 22)
    run.press(1, wait=165)
    assert not run.unlocked()
    for i in range(55):
        if run.unlocked():
            return
        if out is not None and i == 0:
            screen(run.c).save(out)
        run.press(2 if cancel else 1, wait=78)
    raise AssertionError((run.location(), run.position()))


def quantity(svc, item=AURORA):
    return svc.native(0x08168450, item)


def availability(run, expected):
    for room in ISLANDS:
        place(run, room, (15, 13))
        assert (1 in run.visible()) == expected, (room, expected, run.visible())
        assert run.var(0x4035) == 0


def voyage(load, out):
    with load() as (run, svc):
        assert run.var(0x40FE) == 7 and not run.flag(PERMIT)
        assert not quantity(svc, 727) and not quantity(svc)
        place(run, (1, 0), (8, 8))
        run.walk("left", 6)
        run.walk("up", 1)
        talk(run)
        assert quantity(svc, 727) == 1
        place(run, (0, 6), (64, 16))
        transfer(run, 64, (14, 9))
        run.walk("up", 6)
        run.walk("left", 5)
        assert run.position() == (2, 3)
        talk(run, out / "sinal.png", cancel=True)
        assert not quantity(svc) and not run.flag(PERMIT)
        talk(run)
        assert run.flag(PERMIT) and quantity(svc) == 1
        ticket_save = svc.save_and_continue(out / "bilhete.sav")
        assert run.flag(PERMIT) and not run.flag(SHOWN)
        talk(run, out / "bilhetes.png")
        assert quantity(svc) == quantity(svc, 727) == 1
        run.walk("right", 5)
        run.walk("down", 6)
        transfer(run, 128, (0, 6))
        assert run.position() == (64, 16)
        place(run, (0, 5), (12, 33))
        transfer(run, 64, HARBOR)
        run.walk("up", 3)
        run.walk("left", 3)
        assert run.position() == (8, 11)
        talk(run)
        run.c.frames(180, 0)
        assert (
            run.location() == (26, 59) and run.position() == (8, 4) and run.flag(SHOWN)
        )
        screen(run.c).save(out / "desembarque.png")
        trip = route(run, "Birth", out / "hoenn.sav")
        run.walk("right", 3)
        run.walk("down", 3)
        transfer(run, 128, (0, 5))
        assert run.position() == (12, 33)
        received = count(run.c)
        assert len(received) == 1 and run.flag(0x1AD)
        availability(run, False)
        assert received == count(run.c)
        check_area(run, 386, (198, 107), out)
        return {
            "bilhete_sha256": ticket_save,
            "viagem": trip,
            "deoxys": received,
            "area": [198, 107],
        }


def original_scene(load, parent, rom, var, stage):
    # Compare the original dialogue frame under the same story condition.
    frames = []
    for cartridge in (parent, rom):
        with load(cartridge=cartridge) as (run, svc):
            place(run, (14, 9), (2, 3))
            run.c.write16(run.c.read32(0x030052CC) + 0x2198 + 2 * (var - 0x4000), stage)
            run.press(64, 2, 22)
            run.press(1, wait=165)
            assert not run.unlocked()
            frames.append(screen(run.c).crop((0, 110, 240, 160)).tobytes())
            for _ in range(30):
                if run.unlocked():
                    break
                run.press(1, wait=80)
            assert not quantity(svc) and not run.flag(PERMIT)
    assert frames[0] == frames[1]
    return sha256(frames[0]).hexdigest()


def tickets(load, edition, out):
    # A campaign save after Galactic, with one Hoenn gym still outstanding.
    early = SEEDS / f"{edition.lower()}-23-norman.sav"
    with load(early) as (run, svc):
        place(run, (14, 9), (2, 3))
        talk(run, out / "bloqueio.png")
        assert not quantity(svc) and not run.flag(PERMIT)
        for room in ISLANDS:
            place(run, room, (15, 13))
            talk(run)
            assert run.var(0x4035) == 0 and not svc.native(DEX, 386, 1)
    with load() as (run, svc):
        place(run, (14, 9), (2, 3))
        c = run.c
        pocket = 0x02006B74 + 4 * 8
        start = c.read32(pocket)
        key = c.read16(c.read32(0x030052D0) + 0xB4)
        saved = []
        for i in range(c.read8(pocket + 4)):
            q = start + 4 * i
            if not c.read16(q):
                saved.append((q, c.read32(q)))
                c.write16(q, 727)
                c.write16(q + 2, key ^ 1)
        assert saved
        talk(run)
        assert not quantity(svc) and not run.flag(PERMIT)
        for q, d in saved:
            c.write32(q, d)
        talk(run)
        assert quantity(svc) == 1 and run.flag(PERMIT)
        # An older ticket without the permission bit should work after one conversation.
        svc.native(0x0811E848, PERMIT)
        assert not run.flag(PERMIT)
        talk(run)
        assert quantity(svc) == 1 and run.flag(PERMIT)
        return {
            "slots_preenchidos": len(saved),
            "nova_tentativa": True,
            "reparou_permissao": True,
        }


def secondary(load, out):
    with load() as (run, svc):
        for room in ISLANDS:
            place(run, room, (15, 13))
            battle(run, 386, "Birth")
            assert end_without_catching(run, True) == 4
            assert not svc.native(DEX, 386, 1)
            place(run, (26, 59), (8, 4))
            place(run, room, (15, 13))
            assert 1 in run.visible() and run.var(0x4035) == 0
        stock_ball(run)
        battle(run, 386, "Birth")
        screen(run.c).save(out / "batalha.png")
        throw(run)
        saved = svc.save_and_continue(out / "kanto.sav")
        assert run.flag(0x1A5A) and svc.native(DEX, 386, 1)
        received = count(run.c)
        assert len(received) == 1
        availability(run, False)
        assert received == count(run.c)
        return {
            "fuga_e_nova_tentativa": ISLANDS,
            "save_sha256": saved,
            "deoxys": received,
        }


def knockout(load, tmp):
    with load() as (run, svc):
        svc.native(0x0820E47C)
        place(run, ISLANDS[0], (15, 13))
        battle(run, 386, "Birth")
        assert end_without_catching(run, False) == 1
        svc.save_and_continue(tmp / "nocaute.sav")
        assert run.flag(0x1AC) and not svc.native(DEX, 386, 1)
        place(run, ISLANDS[0], (15, 13))
        assert 1 not in run.visible()
        return hall_of_fame(run, "Birth", 386)


def second_ball(run):
    # A repeat catch skips the Dex registration. Decline the nickname with B.
    run.press(16, wait=15)
    run.press(1, wait=200)
    assert run.c.read32(0x030067D8) == BAG
    for _ in range(8):
        if run.c.read8(BAG_POCKET) == 1:
            break
        run.press(16, wait=150)
    assert run.c.read8(BAG_POCKET) == 1
    for _ in range(3):
        run.press(64, wait=30)
    run.press(1, wait=110)
    run.press(1, wait=760)
    for _ in range(60):
        if run.unlocked():
            break
        run.press(2, wait=85)
    assert run.unlocked() and run.c.read8(0x02000148) == 7


def reproduce(load, parent, cart, row, tmp):
    # Save the failing #188 route at each boundary, with the cartridge's own SAVE.
    with load(cartridge=parent) as (run, svc):
        place(run, RUSTURF, (31, 16))
        svc.save_and_continue(tmp / "escada.sav")
        enter_and_approach(run, cart, row, (31, 16))
        svc.save_and_continue(tmp / "camara.sav")
        catch(run, row, tmp, 0x1AD9)
        svc.save_and_continue(tmp / "rusturf.sav")
        first = count(run.c)
        assert len(first) == 1
        go_out(run, cart, row)
        place(run, ISLANDS[1], (15, 13))
        svc.save_and_continue(tmp / "triangulo.sav")
        stock_ball(run)
        battle(run, 386, "Birth")
        second_ball(run)
        svc.save_and_continue(tmp / "duplo.sav")
        double = count(run.c)
        assert (
            len(double) == 2
            and len({p["pid"] for p in double}) == 2
            and first[0] in double
        )
        return double


def migrate(load, parent, tmp, out):
    row = next(row for row in rows() if row["national_dex"] == 386)
    cart = ChamberMaps(parent.read_bytes(), [row])
    double = reproduce(load, parent, cart, row, tmp)
    report = {}
    for name, n in [
        ("escada", 0),
        ("camara", 0),
        ("rusturf", 1),
        ("triangulo", 1),
        ("duplo", 2),
    ]:
        old = tmp / (name + ".sav")
        with load(old) as (run, svc):
            pos = run.position()
            room = run.location()
            received = count(run.c)
            assert len(received) == n and received == double[:n]
            screen(run.c).save(out / (name + ".png"))
            if name == "triangulo":
                talk(run, out / "recusa.png")
                assert run.var(0x4035) == 0 and run.c.read16(0x02001506) == 2
            if room == OLD:
                assert 1 not in run.visible() and run.flag(0x1AD9) == bool(n)
                svc.save_and_continue(tmp / "segundo.sav")
                assert 1 not in run.visible() and run.flag(0x1AD9) == bool(n)
                assert go_out(run, cart, row) == (31, 15)
                run.walk("down", 1)
            if run.location() == RUSTURF:
                c = run.c
                grid = c.read32(0x03002618)
                assert (
                    c.read32(0x03002610) == 51
                    and c.read16(grid + 2 * (51 * 22 + 38)) == 0x3201
                )
                assert run.position() == (31, 16)
                run.walk("up", 1)
                # Let any random encounter settle before walking to the town exit.
                c.frames(120, 0)
                run.resume_walk()
                assert run.location() == RUSTURF and run.position() == (31, 15)
                run.walk("left", 2)
                transfer(run, 128, (0, 14))
                assert run.position() == (8, 2)
            availability(run, not n)
            svc.save_and_continue(tmp / "migrado.sav")
            assert count(run.c) == received and bool(svc.native(DEX, 386, 1)) == bool(n)
            report[name] = {
                "origem": digest(old),
                "mapa": room,
                "posicao": pos,
                "deoxys": received,
                "triangulo_disponivel": not n,
            }
    return report


def recovered_ticket(load, edition, folder):
    # The #191 save already consumed the Oldale event but has no ticket.
    base = ROOT / "Aqui/ia5-camaras-e-treino/bilhetes" / f"migracao-{edition}"
    record = json.loads(base.with_suffix(".json").read_text())["apos-191"]
    seed = folder / "oldale.sav"
    with ZipFile(base.with_suffix(".zip")) as archive:
        seed.write_bytes(archive.read(f"{edition}/apos-191.sav"))
    assert digest(seed) == record["save"]
    expected = {"pendente": 0, "autorizado": True, "quantidade": 1}
    with load(seed) as (run, svc):
        assert (
            gift_state(run) == record["estado"] and record["estado"]["quantidade"] == 0
        )
        assert not collect(run) and gift_state(run) == expected
        saved = svc.save_and_continue(folder / "recuperado.sav")
        assert gift_state(run) == expected
        if 4 in run.visible():
            assert not collect(run) and gift_state(run) == expected
        return {"original": record, "save": saved, "estado": gift_state(run)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("edition", choices=["Normal", "Hard"])
    parser.add_argument("parent", type=Path)
    parser.add_argument("rom", type=Path)
    parser.add_argument("bridge", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument(
        "--lavaridge", action="store_true", help="Require the Lavaridge build"
    )
    args = parser.parse_args()
    manifest = json.loads((PATCH / "manifest.json").read_text())[args.edition]
    if args.lavaridge:
        file = PATCH.parent / "gen1-4-lavaridge/manifest.json"
        current = json.loads(file.read_text())[args.edition]
        assert current["birth"] == manifest["target"]
        manifest = {
            "parent": manifest["parent"],
            "birth": current["birth"],
            "target": current["target"],
        }
    assert (
        digest(args.parent) == manifest["parent"]
        and digest(args.rom) == manifest["target"]
    )
    seed = SEEDS / (args.edition.lower() + "-24-insignias.sav")
    args.out.mkdir(parents=True, exist_ok=True)
    core = ctypes.CDLL(str(args.bridge.resolve()))
    core.image.restype = ctypes.c_void_p
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        load = boot(core, args.rom, seed, tmp)
        result = {"edicao": args.edition, "rom": manifest, "partida": digest(seed)}
        if args.lavaridge:
            result["reposicao_eon"] = recovered_ticket(load, args.edition, tmp)
        result["migracao"] = migrate(load, args.parent, tmp, args.out)
        print("Migração", args.edition, flush=True)
        result["antes_galactic"] = original_scene(
            load, args.parent, args.rom, 0x40FE, 6
        )
        result["magma"] = original_scene(load, args.parent, args.rom, 0x405D, 2)
        result["bilhete"] = tickets(load, args.edition, args.out)
        result["hoenn"] = voyage(load, args.out)
        print("Viagem", args.edition, flush=True)
        # From the actual ticket save, try the #189 Oldale gift with a full Bag.
        with load(args.out / "bilhete.sav") as (run, svc):
            result["eon"] = distribution(run, patched=True, full=True)
            assert quantity(svc) == 1 and run.flag(PERMIT)
        result["kanto"] = secondary(load, args.out)
        result["nocaute_hoenn"] = knockout(load, tmp)
        with ZipFile(
            args.out / "partidas.zip", "w", compression=ZIP_DEFLATED
        ) as archive:
            for case in ("escada", "camara", "rusturf", "triangulo", "duplo"):
                archive.write(tmp / (case + ".sav"), "188/" + case + ".sav")
            for case in ("bilhete", "hoenn", "kanto"):
                save = args.out / (case + ".sav")
                archive.write(save, "atual/" + save.name)
                save.unlink()
        (args.out / "resultado.json").write_text(
            json.dumps(result, indent=2, ensure_ascii=False) + "\n"
        )


if __name__ == "__main__":
    main()
