"""Capture after crossing a map border, save, restart and walk back through that border."""

import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from area_234 import bridge, game, digest
from capturas import ACTION, BATTLE, DEX, FIELD, Run, Services, fingerprint, screen, stock_ball, throw
from costa import LANES, KEYS, WATER, ROUTE, reverse
from liga import duel

MAIN = 0x030067D8
AVATAR = 0x02001560


def trainer(g, state):
    c = g.c
    flags = c.read32(0x020000C8)
    assert flags & 8, ("Treinador esperado", state, flags)
    if not flags & 1:
        return duel(g, state)
    # Two trainers may see the player together. Advance both action menus.
    # Buff the active pair only in the disposable battle, including the ally
    # hit by Earthquake. Neither map positions nor trainer flags are written.
    turns = []
    for _ in range(360):
        if c.read32(MAIN) == BATTLE:
            handler = c.read32(0x030024FC)
            if handler == 0x0805ED8D:
                lead = 0x020003D4
                assert c.read16(lead + 12) == 89
                turns.append(c.read16(lead + 140))
                for offset in (2, 6, 8):
                    c.write16(lead + offset, 1400)
                c.write8(lead + 37, 10)
                c.write16(lead + 2 * 140 + 4, 4000)
                g.press(1, wait=28)
            else:
                g.press(1, wait=120 if handler == 0x0805DC99 else 46)
        elif g.unlocked():
            assert turns and c.read8(0x02000148) == 1
            return dict(sala=state, adversario_por_turno=turns, resultado=1, dupla=True)
        else:
            g.press(1, wait=60)
    raise AssertionError(("Dupla", state, turns))


class Trip:
    def __init__(self, run, folder):
        self.g, self.c, self.dest = run, run.c, folder
        self.track, self.frames, self.duels = [], {}, []
        self.svc = Services(run)

    def state(self):
        g, n = self.g.location()
        return g * 256 + n, *self.g.position(), self.c.read8(AVATAR) & 31

    def shot(self, name):
        file = self.dest / (name + ".png")
        screen(self.c).save(file)
        self.frames[name] = digest(file.read_bytes())

    def repel(self, amount):
        self.c.write16(self.c.read32(0x030052CC) + 0x2198 + 2 * 0x21, amount)
        assert self.g.var(0x4021) == amount

    def move(self, key, *, border=None, search=False, retry=True):
        g, c = self.g, self.c
        mid, x, y, _ = self.state()
        button, dx, dy = KEYS[key]
        goal = border[:3] if border else (mid, x + dx, y + dy)
        # A direction alone must stop on dry land before boarding.
        surf = (mid, x, y, key) in ((WATER, 15, 8, "R"), (WATER, 18, 19, "R"), (ROUTE, 10, 34, "L"))
        if surf:
            g.press(button, 20, 40)
            assert self.state() == (mid, x, y, 1) and g.unlocked()
            self.shot("margem")
            g.press(1, 2, 75)
            assert not g.unlocked()
            for _ in range(30):
                if g.unlocked():
                    break
                g.press(1, wait=55)
            c.frames(120, 0)
        else:
            for _ in range(3):
                g.press(button, 2, 40)
                if self.state()[:3] != (mid, x, y) or not g.unlocked():
                    break
        for _ in range(60):
            if g.unlocked() or c.read32(MAIN) == BATTLE:
                break
            c.frames(20, 0)
        battle = c.read32(MAIN) == BATTLE
        if not battle and not g.unlocked():
            for _ in range(32):
                if g.unlocked() or c.read32(MAIN) == BATTLE:
                    break
                g.press(2, wait=50)
        if not search and c.read32(MAIN) == BATTLE:
            report = trainer(g, self.state())
            report.update(passo=len(self.track) + 1, treinador=c.read16(0x0200081A))
            self.duels.append(report)
            print("duelo", report, flush=True)
            if self.state()[:3] == (mid, x, y):
                # The trainer can interrupt the turn before the first step.
                assert retry
                return self.move(key, border=border, retry=False)
            battle = False
        if not battle:
            assert g.unlocked(), (self.state(), key, hex(c.read32(MAIN)))
        else:
            assert search and not g.var(0x4021), (self.state(), key, self.dest)
        state = self.state()
        if battle and state[:3] == (mid, x, y):
            return True  # turning in place can start an encounter
        assert state[:3] == goal, (mid, x, y, key, state, goal, g.visible())
        self.track.append([key, *state])
        return battle

    def travel(self, lane, rom, seed):
        g, c = self.g, self.c
        text = c.read32(0x030052D0) + 30
        c.write8(text, (c.read8(text) & ~7) | 2)
        assert c.read8(text) & 7 == 2
        mid, x, y, _ = lane.start
        g.warp(divmod(mid, 256), x, y)
        c.frames(120, 0)
        assert self.state() == lane.start and g.unlocked()
        stock_ball(g)
        self.repel(250)
        self.shot("vizinho")
        self.move(lane.cross, border=lane.entry)
        assert self.state() == lane.entry
        self.shot("entrada")
        for key in lane.approach:
            self.move(key)
        wet = int(self.state()[3] == 8)
        assert self.svc.native(0x081799CC) == 2 and self.svc.native(0x08179D3C, wet)
        self.repel(0)
        self.shot("habitat")
        cycle = lane.search + reverse(lane.search)
        for key in cycle * 160:
            if self.move(key, search=True):
                break
        else:
            raise AssertionError("Sem encontro")
        reached = len(self.track)
        c.frames(500, 0)
        for _ in range(75):
            if fingerprint(g, (154, 126, 233, 151)) == ACTION:
                break
            g.press(1, wait=45)
        else:
            raise AssertionError("Menu de batalha")
        dex = c.read16(0x02000460)
        assert dex in lane.allowed, dex
        self.shot("encontro")
        throw(g)
        c.frames(120, 0)
        assert self.svc.native(DEX, dex, 1) and g.unlocked()
        before = self.state()
        assert list(before) == self.track[-1][1:], (self.track[-1], before)
        self.shot("captura")
        sha = self.svc.save_and_continue(self.dest / "captura.sav")
        assert self.state() == before and self.svc.native(DEX, dex, 1) and g.unlocked()
        self.shot("continue")
        self.repel(250)
        # Undo the whole approach by input. Complete cycles in the habitat need no replay.
        prefix = (reached - 1 - len(lane.approach)) % len(cycle)
        for key in reverse(lane.approach + cycle[:prefix]):
            self.move(key)
        assert self.state() == lane.entry
        self.move(reverse(lane.cross), border=lane.start)
        assert self.state() == lane.start and g.unlocked()
        self.shot("volta")
        return dict(
            rom=digest(rom.read_bytes()),
            semente=digest(seed.read_bytes()),
            mapa=before[0],
            agua=wet,
            especie=dex,
            batalha=before[1:3],
            save=sha,
            ida=reached,
            passos=self.track,
            imagens=self.frames,
            duelos=self.duels,
        )


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("lib", type=Path)
    p.add_argument("ed", choices=["Normal", "Hard"])
    p.add_argument("out", type=Path)
    p.add_argument("casos", nargs="*")
    a = p.parse_args()
    core = bridge(a.lib)
    rom, seed = game(a.ed)
    for name in a.casos or LANES:
        print(a.ed, name, flush=True)
        out = a.out / a.ed / name
        out.mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory() as tmp:
            run = Run(core, rom, seed, Path(tmp), FIELD)
            try:
                row = Trip(run, out).travel(LANES[name], rom, seed)
                (out / "viagem.json").write_text(json.dumps(row, separators=(",", ":")) + "\n")
                print(row["especie"], row["batalha"], row["ida"], len(row["passos"]), flush=True)
            finally:
                core.stop()


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Use Python sem -O")
    main()
