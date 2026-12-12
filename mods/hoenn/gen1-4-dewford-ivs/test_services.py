"""Exercise the counter, live stats, native egg inheritance, and battery Continue in mGBA."""

import argparse
import ctypes
import hashlib
import json
from pathlib import Path
import struct
import sys
import tempfile
from zipfile import ZipFile
import os

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "mods/hoenn/gen1-4-dewford-training"))
from test_counter import CounterTest, Run, PARTY, MART

FIELD = 0x081A7A31
MULTI, PARTY_MENU, YESNO = 0x0820C6F1, 0x081B298D, 0x0820CA29
DAYCARE = 0x3F44
SLOT = 0x8C


class Services(CounterTest):
    def task(self, function):
        return any(
            self.c.read8(at + 4) and self.c.read32(at) == function
            for at in range(0x03006D3C, 0x03006D3C + 640, 40)
        )

    def until(self, function):
        for _ in range(24):
            if self.task(function):
                return
            self.key(1)
        raise AssertionError(("menu", hex(function), self.run.position(), self.run.unlocked()))

    def native(self, function, *args):
        # Scratch space in gStringVar4. Mirrors the repository's validate_crossing fixture.
        # The UI, inventory, daycare and inheritance functions run through their normal scripts.
        assert self.run.unlocked()
        addr = 0x0203AEC0 + 256
        code = bytes.fromhex("00b505480549064a064b00f003f80649086000bd1847c046")
        code += struct.pack("<5I", *(list(args) + [0] * 3)[:3], function | 1, addr + 80)
        for i, b in enumerate(code):
            self.c.write8(addr + i, b)
        script = b"\x23" + struct.pack("<I", addr | 1) + b"\x02"
        ctx = 0x030017D0
        self.c.write32(ctx, 0x100)
        for i, b in enumerate(script):
            self.c.write8(ctx + 16 + i, b)
        self.c.write32(ctx + 8, ctx + 16)
        self.c.write8(ctx - 4, 1)
        self.c.write8(ctx - 3, 0)
        self.c.frames(6, 0)
        assert self.run.unlocked()
        return self.c.read32(addr + 80) & 0xFFFFFFFF

    def block(self, mon, index):
        pid = self.c.read32(mon) & 0xFFFFFFFF
        key = (pid ^ self.c.read32(mon + 4)) & 0xFFFFFFFF
        start = mon + 32 + 12 * self.c.read8(0x08AAEE30 + 24 * index + pid % 24)
        return (
            start,
            key,
            bytearray().join(
                struct.pack("<I", (self.c.read32(start + i) ^ key) & 0xFFFFFFFF) for i in (0, 4, 8)
            ),
        )

    def fixture(self):
        # The campaign mon starts below level 50. Prepare XP and a Power Bracer for the
        # separate inheritance test. All IVs, hyper flags and EVs come from the save.
        start, key, growth = self.block(PARTY, 0)
        original = bytes(growth)
        exp = struct.unpack_from("<I", growth, 4)[0]
        struct.pack_into("<I", growth, 4, (exp & ~0x1FFFFF) | 400000)
        held = struct.unpack_from("<H", growth, 2)[0]
        struct.pack_into("<H", growth, 2, (held & ~1023) | 420)
        difference = sum(struct.unpack("<6H", growth)) - sum(struct.unpack("<6H", original))
        self.c.write16(PARTY + 28, (self.c.read16(PARTY + 28) + difference) & 65535)
        for i, (word,) in enumerate(struct.iter_unpack("<I", growth)):
            self.c.write32(start + i * 4, word ^ key)
        self.native(0x081C7CE4, PARTY)
        assert self.c.read8(PARTY + 84) >= 50
        # Money is a purchase fixture. The shop verifies all debits and quantities.
        sb1, sb2 = self.c.read32(0x030052CC), self.c.read32(0x030052D0)
        self.c.write32(sb1 + 0x490, (950000 ^ self.c.read32(sb2 + 0xB4)) & 0xFFFFFFFF)

    def observe(self):
        result = self.pokemon()
        result["effective"] = [self.native(0x081E9A4C, PARTY, stat) for stat in range(6)]
        # The Skills / IV page uses its own compiled (inlined) equivalent of GetAdjustedIvData.
        dest = 0x0203AEC0 + 640
        self.native(0x081EA4F4, PARTY, dest)
        shown = [self.c.read16(dest + i) for i in (32, 36, 38, 44, 40, 42)]
        assert shown == result["effective"]
        result["stats"] = [self.c.read16(PARTY + 88 + 2 * i) for i in range(6)]
        return result

    def buy_cap(self, stock, item, price):
        data = self.c.read32(0x020397D4)
        selected = self.c.read16(data + 0x2006) + self.c.read16(data + 0x2008)
        delta = stock.index(item) - selected
        self.key(128 if delta >= 0 else 64, abs(delta))
        before = self.balance(), self.quantity(item)
        self.key(1)
        for _ in range(20):
            if self.quantity(item) > before[1]:
                break
            self.key(1)
        self.until(0x08213D29)  # Native Buy menu after completing the transaction
        after = self.balance(), self.quantity(item)
        assert after == (before[0] - price, before[1] + 1), (item, before, after)
        return {"item": item, "saldo": [before[0], after[0]], "quantidade": [before[1], after[1]]}

    def shop(self):
        self.run.warp((26, 4), 38, 43)
        self.talk()
        self.until(MULTI)
        self.key(128, 4)
        self.key(1, 2)
        count = self.c.read16(MART + 12)
        ptr = self.c.read32(MART + 8)
        stock = [self.c.read16(ptr + 2 * i) for i in range(count)]
        assert stock == [133, 134]
        sales = [self.buy_cap(stock, 133, 100000) for _ in range(4)]
        sales.append(self.buy_cap(stock, 134, 500000))
        self.close()
        return sales

    def choose(self, mode, stat, *, slot=0):
        self.talk()
        self.until(MULTI)
        self.key(128, mode)
        self.key(1)
        self.until(PARTY_MENU)
        if slot:
            self.key(128, slot)
        self.key(1)
        self.until(MULTI)
        if mode == 1:
            self.key(1 if stat != 6 else 128)
            if stat == 6:
                self.key(1)
                return
            self.until(MULTI)
        self.key(128, stat)
        self.key(1)

    def reject(self, mode, stat, status, slot=0):
        self.choose(mode, stat, slot=slot)
        assert self.c.read16(0x02001506) == status, (mode, stat, slot, self.c.read16(0x02001506))
        self.close()

    def adjust(self, mode, stat, confirm=True):
        before = self.observe()
        item = 134 if stat == 6 else 133
        count = self.quantity(item)
        self.choose(mode, stat)
        self.until(YESNO)
        self.c.frames(48, 0)  # the confirmation window suppresses its first inputs
        target = 31 if mode == 1 else before["iv"][stat] if mode == 2 else 0
        if mode != 1:

            def displayed(address):
                digits = []
                while 0xA1 <= self.c.read8(address) <= 0xAA:
                    digits.append(str(self.c.read8(address) - 0xA1))
                    address += 1
                return int("".join(digits))

            assert (displayed(0x0203B3A8), displayed(0x0203B2A8)) == (before["effective"][stat], target)
        self.key(1 if confirm else 2)
        self.close()
        after = self.observe()
        expected = before["effective"].copy()
        if confirm:
            if stat == 6:
                expected = [31] * 6
            else:
                expected[stat] = target
        assert (
            after["iv"] == before["iv"]
            and after["ev"] == before["ev"]
            and after["effective"] == expected
        ), (mode, stat, expected, before, after, count, self.quantity(item))
        assert self.quantity(item) == count - (1 if confirm and mode != 2 else 0)
        return {
            "operation": {1: "maximum", 2: "restore", 3: "zero"}[mode],
            "stat": stat,
            "confirmed": confirm,
            "before": before,
            "after": after,
            "caps": [count, self.quantity(item)],
        }

    def save_and_continue(self, path):
        before = self.run.location(), self.run.position()
        self.key(8)
        actions = [self.c.read8(0x0203AEA0 + i) for i in range(self.c.read8(0x0203AEAE))]
        delta = actions.index(5) - self.c.read8(0x0203AE9C)
        self.key(128 if delta >= 0 else 64, abs(delta))
        self.key(1)
        success = False
        for _ in range(120):
            callback = self.c.read32(0x0203AE94) & ~1
            if callback == 0x0821E9C0:
                self.key(64)
            success |= callback == 0x0821DB14
            if success and self.run.unlocked():
                break
            self.run.press(1, 2, 20)
        assert success and self.c.export_save(os.fsencode(path))
        self.c.stop()
        self.run.boot(path)
        assert (self.run.location(), self.run.position()) == before
        return hashlib.sha256(path.read_bytes()).hexdigest()

    def daycare(self):
        return self.c.read32(0x030052CC) + DAYCARE

    def breed(self, parent_iv):
        self.run.warp((22, 0), 2, 4)
        self.talk()
        for _ in range(125):
            if self.c.read8(self.daycare() + SLOT + 19) & 2 and self.run.unlocked():
                break
            in_storage = self.c.read32(0x030067D8) == 0x081DD591
            self.key(64 if in_storage and self.c.read8(0x02036F38) in (0, 2) else 1)
        dc = self.daycare()
        parent = [self.block(dc + i * SLOT, 0)[2] for i in (0, 1)]
        assert [int.from_bytes(g[:2], "little") & 2047 for g in parent] == [490, 132]
        assert (int.from_bytes(parent[0][2:4], "little") & 1023) == 420
        assert int.from_bytes(parent[0][2:4], "little") >> 10 & 2
        for i in range(2200):
            if self.c.read32(self.daycare() + 2 * SLOT):
                break
            self.c.frames(192, 16 if i % 2 == 0 else 32)
            self.c.frames(1, 0)
        assert self.c.read32(self.daycare() + 2 * SLOT)
        self.run.warp((0, 32), 48, 6)
        self.run.press(32, 2, 15)
        self.key(1)
        for _ in range(100):
            if self.c.read8(PARTY + 2 * 100 + 19) & 4 and self.run.unlocked():
                break
            self.key(1)
        egg = PARTY + 2 * 100

        def offspring():
            growth = self.block(egg, 0)[2]
            hereditary = int.from_bytes(self.block(egg, 3)[2][4:8], "little")
            return {
                "species": int.from_bytes(growth[:2], "little") & 2047,
                "egg": bool(self.c.read8(egg + 19) & 4),
                "attack_iv": (hereditary >> 5) & 31,
                "zero_mask": int.from_bytes(growth[2:4], "little") >> 10,
            }

        result = offspring()
        assert result == {"species": 489, "egg": True, "attack_iv": parent_iv, "zero_mask": 0}, result
        self.save_and_continue(self.run.folder / "with-egg.sav")
        assert result == offspring()
        return result


def verify_previous_counter(core, edition, rom, folder):
    proofs = ROOT / "Aqui/ia5-camaras-e-treino"
    expected = json.loads((proofs / f"loja-{edition}.json").read_text())
    origins = ROOT / "Aqui/provas-ia2-gen1-4"
    save = origins / f"24-insignias/{edition.lower()}-24-insignias.sav"
    run = Run(core, rom, save, folder, field_callback=FIELD)
    try:
        observed = CounterTest(run).run_case(folder)
        assert observed == {k: expected[k] for k in observed}
    finally:
        core.stop()
    harbor = origins / f"frontier-campanha/{edition.lower()}-chegada-dewford.sav"
    run = Run(core, rom, harbor, folder, field_callback=FIELD)
    try:
        observed = CounterTest(run).from_harbor()
        assert observed == {k: expected["porto_ate_balcao"][k] for k in observed}
    finally:
        core.stop()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("edition", choices=["Normal", "Hard"])
    for name in ("rom", "library", "output"):
        p.add_argument(name, type=Path)
    p.add_argument("--egg-save", type=Path, help="Export the battery collected from the Day Care")
    p.add_argument("--campanha-v11", action="store_true")
    args = p.parse_args()
    rom_hash = hashlib.sha256(args.rom.read_bytes()).hexdigest()
    reference = json.loads(Path(__file__).with_name("validation.json").read_text())["editions"][
        args.edition
    ]
    candidates = (reference, *reference["alternate_inputs"].values())
    if args.campanha_v11:
        manifest = ROOT / "mods/hoenn/gen1-4-campaign-v11/validation.json"
        if rom_hash != json.loads(manifest.read_bytes())[args.edition]["rom_sha256"]:
            raise ValueError("A ROM diverge da campanha v11")
    elif not any(c["candidate_sha256"] == rom_hash for c in candidates):
        raise ValueError("Use uma candidata de IVs autenticada da edição selecionada")
    core = ctypes.CDLL(str(args.library.resolve()))
    core.image.restype = ctypes.c_void_p
    with tempfile.TemporaryDirectory() as directory:
        folder = Path(directory)
        with ZipFile(ROOT / f"mods/hoenn/phione-egg/provas-{args.edition}.zip") as z:
            battery = z.read("creche/forward/initial.sav")
        save = folder / "daycare.sav"
        save.write_bytes(battery)
        run = Run(core, args.rom, save, folder, field_callback=FIELD)
        try:
            t = Services(run)
            run.warp((0, 22), 1, 16)
            t.reject(3, 1, 2)
            t.fixture()
            ref = t.observe()
            assert 0 < ref["iv"][1] < 31 and ref["effective"] == ref["iv"]
            t.reject(2, 1, 3)
            t.reject(3, 1, 5)
            sales = t.shop()
            run.warp((0, 22), 1, 16)
            original = folder / "counter-ready.sav"
            t.save_and_continue(original)
            results = [t.adjust(3, 1, False), t.adjust(3, 1)]
            assert results[-1]["after"]["stats"][1] < ref["stats"][1]
            t.reject(3, 1, 3)
            state = t.observe()
            t.save_and_continue(folder / "zero.sav")
            assert t.observe() == state
            results += [t.adjust(2, 1, False), t.adjust(2, 1)]
            assert t.observe() == ref
            results += [t.adjust(1, 6), t.adjust(2, 1), t.adjust(3, 1)]
            assert t.observe()["effective"][1] == 0
            results += [t.adjust(1, 1)]
            assert t.observe()["effective"] == [31] * 6
            results += [t.adjust(2, 1)]
            # The first parent goes to the Day Care with zero effective Attack.
            results += [t.adjust(3, 1)]
            egg = t.breed(ref["iv"][1])
            run.warp((0, 22), 1, 16)
            caps_before = t.quantity(133)
            t.reject(3, 1, 4, slot=2)
            assert t.quantity(133) == caps_before
            individual = []
            for stat in range(6):
                core.stop()
                run.boot(original)
                changed = t.adjust(3, stat)
                restored = t.adjust(2, stat)
                assert restored["after"] == ref
                individual.append(
                    {
                        "stat": stat,
                        "iv_zero": changed["after"]["effective"][stat],
                        "stat_zero": changed["after"]["stats"][stat],
                        "restored_iv": restored["after"]["effective"][stat],
                    }
                )
                if stat == next((i for i, iv in enumerate(ref["iv"]) if iv == 31), None):
                    t.adjust(3, stat)
                    maximized = t.adjust(1, stat)  # A natural 31 with effective zero accepts a cap.
                    assert maximized["after"]["effective"][stat] == 31
            core.stop()
            run.boot(original)
            t.adjust(3, 1)
            t.adjust(3, 3)
            pair = t.observe()
            t.save_and_continue(folder / "two-adjustments.sav")
            assert t.observe() == pair and pair["effective"][1] == pair["effective"][3] == 0
            t.adjust(2, 1)
            assert t.observe()["effective"][3] == 0
            compact = [
                {
                    "operation": r["operation"],
                    "stat": r["stat"],
                    "confirmed": r["confirmed"],
                    "effective_before": r["before"]["effective"],
                    "effective_after": r["after"]["effective"],
                    "caps": r["caps"],
                }
                for r in results
            ]
            egg_save = (folder / "with-egg.sav").read_bytes()
            if args.egg_save:
                with args.egg_save.open("xb") as target:
                    target.write(egg_save)
            data = dict(
                edition=args.edition,
                rom_sha256=rom_hash,
                save_sha256=hashlib.sha256(battery).hexdigest(),
                initial=ref,
                purchases=sales,
                adjustments=compact,
                egg_save_sha256=hashlib.sha256(egg_save).hexdigest(),
                zero_after_continue=state,
                offspring_after_continue=egg,
                per_stat=individual,
                attack_and_speed_after_continue=pair["effective"],
                rejected_egg=True,
                rejected_level_30=True,
                rejected_missing_cap=True,
            )
        finally:
            core.stop()
        verify_previous_counter(core, args.edition, args.rom, folder)
        data["ev_shop_and_harbor_match_pr170"] = True
    args.output.write_text(json.dumps(data, indent=2) + "\n")


if __name__ == "__main__":
    main()
