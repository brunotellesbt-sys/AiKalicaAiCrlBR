"""Exercise the new counter, shop, Bag, party and battery Continue with mGBA controls."""

import argparse
import ctypes
import hashlib
import json
import struct
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "mods/hoenn/porygon-prayer"))
from test_native import Run

MART, BAG, POCKETS, PARTY = 0x020397D8, 0x02006BA4, 0x02006B74, 0x020365CC
STOCK = [*range(65, 71), *range(534, 540), 812]


class CounterTest:
    def __init__(self, run):
        self.run = run
        self.c = run.c

    def key(self, button, times=1):
        for _ in range(times):
            self.run.press(button, 2, 65)

    def balance(self):
        sb1, sb2 = self.c.read32(0x030052CC), self.c.read32(0x030052D0)
        return (self.c.read32(sb1 + 0x490) ^ self.c.read32(sb2 + 0xB4)) & 0xFFFFFFFF

    def slots(self, pocket):
        base = self.c.read32(POCKETS + 8 * pocket)
        size = self.c.read16(POCKETS + 8 * pocket + 4) & 1023
        key = self.c.read16(self.c.read32(0x030052D0) + 0xB4)
        return [
            (self.c.read16(base + 4 * i), self.c.read16(base + 4 * i + 2) ^ key) for i in range(size)
        ]

    def quantity(self, item):
        return sum(n for p in (0, 3) for i, n in self.slots(p) if i == item)

    def pokemon(self):
        pid = self.c.read32(PARTY) & 0xFFFFFFFF
        key = pid ^ self.c.read32(PARTY + 4)
        raw = b"".join(
            ((self.c.read32(PARTY + 32 + 4 * i) ^ key) & 0xFFFFFFFF).to_bytes(4, "little")
            for i in range(12)
        )
        assert sum(struct.unpack("<24H", raw)) % 65536 == self.c.read16(PARTY + 28)

        def block(n):
            index = self.c.read8(0x08AAEE30 + 24 * n + pid % 24) * 12
            return raw[index : index + 12]

        inherited = int.from_bytes(block(3)[4:8], "little")
        return dict(pid=pid, ev=list(block(2)[:6]), iv=[(inherited >> (5 * i)) & 31 for i in range(6)])

    def talk(self):
        self.run.press(64, 2, 12)
        self.key(1)

    def fetch(self):
        self.talk()
        self.key(1, 2)
        count = self.c.read16(MART + 12)
        base = self.c.read32(MART + 8)
        stock = [self.c.read16(base + 2 * i) for i in range(count)]
        assert set(stock) == set(STOCK) and count == len(STOCK), stock
        return stock

    def purchase(self, stock, item, price, accept):
        data = self.c.read32(0x020397D4)
        selected = self.c.read16(data + 0x2006) + self.c.read16(data + 0x2008)
        delta = stock.index(item) - selected
        self.key(128 if delta >= 0 else 64, abs(delta))
        before = self.balance(), self.quantity(item)
        self.key(1, 2)  # select item and confirm quantity one
        self.key(1 if accept else 2)
        if accept:
            self.key(1)
        after = self.balance(), self.quantity(item)
        assert after == ((before[0] - price, before[1] + 1) if accept else before), (
            item,
            accept,
            before,
            after,
        )
        return {
            "item": item,
            "comprou": accept,
            "saldo": list((before[0], after[0])),
            "quantidade": [before[1], after[1]],
        }

    def close(self):
        # Shop text and the native Bag/party return flows have different numbers of screens.
        for _ in range(18):
            if self.run.unlocked():
                return
            self.key(2)
        raise AssertionError("Os controles de campo não voltaram")

    def open_bag(self):
        self.key(8)
        actions = [self.c.read8(0x0203AEA0 + i) for i in range(self.c.read8(0x0203AEAE))]
        delta = actions.index(2) - self.c.read8(0x0203AE9C)
        self.key(128 if delta >= 0 else 64, abs(delta))
        self.key(1)
        assert self.c.read32(0x02006BC0)

    def use(self, item, expected, accept=True):
        self.open_bag()
        pocket = 3 if 534 <= item <= 539 else 0
        for _ in range(5):
            if self.c.read8(BAG + 5) == pocket:
                break
            self.key(16)
        assert self.c.read8(BAG + 5) == pocket
        target = next(i for i, (n, q) in enumerate(self.slots(pocket)) if n == item and q)
        current = self.c.read16(BAG + 8 + 2 * pocket) + self.c.read16(BAG + 18 + 2 * pocket)
        delta = target - current
        self.key(128 if delta >= 0 else 64, abs(delta))
        self.key(1)
        assert self.c.read16(0x02006BC4) == item, (item, self.c.read16(0x02006BC4), target, current)
        if pocket == 3:
            self.key(128)  # CHECK TAG is above USE in the berry pocket
        self.key(1)  # Bag > USE, open party selector
        before, quantity = self.pokemon(), self.quantity(item)
        self.key(1 if accept else 2)  # first party member or B
        self.close()
        after, remaining = self.pokemon(), self.quantity(item)
        assert after["pid"] == before["pid"] and after["iv"] == before["iv"]
        assert after["ev"] == expected and remaining == quantity - int(before["ev"] != expected), (
            item,
            before,
            after,
            quantity,
            remaining,
        )
        return dict(
            item=item,
            confirmou=accept,
            antes=before["ev"],
            depois=after["ev"],
            quantidade=[quantity, remaining],
        )

    def prepare_limit(self, values):
        # Disposable party fixture after the cold Continue. Set only EVs and their checksum.
        pid = self.c.read32(PARTY) & 0xFFFFFFFF
        key = (pid ^ self.c.read32(PARTY + 4)) & 0xFFFFFFFF
        raw = bytearray().join(
            ((self.c.read32(PARTY + 32 + 4 * i) ^ key) & 0xFFFFFFFF).to_bytes(4, "little")
            for i in range(12)
        )
        start = 12 * self.c.read8(0x08AAEE30 + 48 + pid % 24)
        raw[start : start + 6] = bytes(values)
        for i, (word,) in enumerate(struct.iter_unpack("<I", raw)):
            self.c.write32(PARTY + 32 + 4 * i, word ^ key)
        self.c.write16(PARTY + 28, sum(struct.unpack("<24H", raw)) % 65536)
        assert self.pokemon()["ev"] == values

    def from_harbor(self):
        assert self.run.location() == (76, 59) and self.run.position() == (11, 14)
        self.run.press(128, 12, 180)
        assert self.run.location() == (0, 22) and self.run.position() == (5, 3)
        self.run.walk("down", 13)
        self.run.walk("left", 4)
        assert self.run.position() == (1, 16)
        stock = self.fetch()
        purchase = self.purchase(stock, 812, 300, True)
        self.close()
        return dict(
            origem="JourneyDewfordHarbor",
            posicao_inicial=[11, 14],
            chegada=[1, 16],
            insignias_hoenn=sum(self.run.flag(0xB5D + i) for i in range(8)),
            passos_apos_sair_do_porto=["sul × 13", "oeste × 4"],
            compra=purchase,
        )

    def run_case(self, folder):
        self.run.warp((0, 22), 1, 16)
        self.talk()
        self.key(2)
        assert self.run.unlocked()
        self.talk()
        self.key(128)
        self.key(1)
        for _ in range(12):
            choosing = any(
                self.c.read8(0x03006D3C + 40 * i + 4)
                and self.c.read32(0x03006D3C + 40 * i) == 0x081B298D
                for i in range(16)
            )
            if choosing:
                break
            self.key(1)
        assert choosing, "Hyper Training não abriu a seleção da equipe"
        self.close()
        stock = self.fetch()
        purchases = []
        for item, price, accept in [
            (65, 10000, False),
            (65, 10000, True),
            (534, 20, True),
            (812, 300, True),
            (812, 300, True),
        ]:
            purchases.append(self.purchase(stock, item, price, accept))
        self.close()
        initial = self.pokemon()
        raised = initial["ev"].copy()
        raised[0] += 10
        uses = [
            self.use(65, initial["ev"], False),
            self.use(65, raised),
            self.use(534, initial["ev"]),
            self.use(812, [0] * 6),
            self.use(812, [0] * 6),
        ]
        expected = self.pokemon(), self.balance(), self.quantity(812)
        self.run.save_continue(folder / "dewford.sav")
        assert (self.pokemon(), self.balance(), self.quantity(812)) == expected
        assert self.run.location() == (0, 22)
        limits = []
        stock = self.fetch()
        for _ in range(3):
            self.purchase(stock, 65, 10000, True)
        self.close()
        for start, maximum in [
            ([250, 0, 0, 0, 0, 0], [252, 0, 0, 0, 0, 0]),
            ([8, 252, 246, 0, 0, 0], [12, 252, 246, 0, 0, 0]),
        ]:
            self.prepare_limit(start)
            limits.append(self.use(65, maximum))
            limits.append(self.use(65, maximum))
        return dict(
            estoque=stock,
            compras=purchases,
            uso=uses,
            pokemon_inicial=initial,
            apos_continue=dict(pokemon=expected[0], saldo=expected[1], mochi=expected[2]),
            cancelou_balcao=True,
            limites_com_evs_preparados=limits,
        )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("edition", choices=["Normal", "Hard"])
    for name in ("rom", "library", "output"):
        p.add_argument(name, type=Path)
    args = p.parse_args()
    rom_digest = hashlib.sha256(args.rom.read_bytes()).hexdigest()
    manifest = json.loads(Path(__file__).with_name("validation.json").read_text())
    edition = manifest[args.edition]
    if rom_digest not in (edition["rom_sha256"], edition["coast_169"]["rom_sha256"]):
        raise ValueError("Use o patch de Dewford da edição selecionada")
    save = ROOT / f"Aqui/provas-ia2-gen1-4/24-insignias/{args.edition.lower()}-24-insignias.sav"
    core = ctypes.CDLL(str(args.library.resolve()))
    core.image.restype = ctypes.c_void_p
    with tempfile.TemporaryDirectory() as directory:
        folder = Path(directory)
        run = Run(core, args.rom, save, folder, field_callback=0x081A7A31)
        try:
            data = CounterTest(run).run_case(folder)
        finally:
            core.stop()
        harbor_save = (
            ROOT / f"Aqui/provas-ia2-gen1-4/frontier-campanha/{args.edition.lower()}-chegada-dewford.sav"
        )
        run = Run(core, args.rom, harbor_save, folder, field_callback=0x081A7A31)
        try:
            data["porto_ate_balcao"] = CounterTest(run).from_harbor()
            data["porto_ate_balcao"]["save_sha256"] = hashlib.sha256(
                harbor_save.read_bytes()
            ).hexdigest()
        finally:
            core.stop()
    data.update(
        edicao=args.edition,
        rom_sha256=rom_digest,
        save_origem_sha256=hashlib.sha256(save.read_bytes()).hexdigest(),
    )
    args.output.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")
