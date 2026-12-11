"""Complete native battles while boosting the disposable player party."""

UP, DOWN, LEFT, RIGHT = 64, 128, 32, 16


def finish_battle(r, trainer=None):
    fought = None if trainer is None else 0x1000 + trainer - 1760
    assert fought is None or not r.flag(fought)
    c = r.c
    # Restore the starting team in this test copy for each encounter. Keep
    # a fixed large HP pool in the party so consecutive gyms cannot exhaust it.
    for offset, value in enumerate(r.initial_party):
        c.write8(0x020365CC + offset, value)
    for slot in range(6):
        mon = 0x020365CC + 100 * slot
        if c.read16(mon + 0x58):
            c.write32(mon + 0x50, 0)
            c.write16(mon + 0x56, 1200)
            c.write16(mon + 0x58, 1200)
            for stat in (0x5A, 0x5C, 0x5E, 0x60, 0x62):
                c.write16(mon + stat, 16000)
    seen = False
    cursor_moves = 0
    preferred = 2  # Surf on this campaign Swampert
    for turn in range(1000):
        callback = c.read32(0x030067D8)
        if callback == 0x080853FD:
            seen = True
            # Buff the player's battle statistics; the engine resolves damage and victory.
            for offset in [2, 4, 6, 8, 10]:
                c.write16(0x020003D4 + offset, 16000)
            handler = c.read32(0x030024FC)
            if handler == 0x0805DC99:
                slots = [
                    i
                    for i in range(4)
                    if c.read8(0x020003D4 + 0x25 + i)
                    and c.read16(0x020003D4 + 12 + 2 * i)
                ]
                assert slots, ("No moves", trainer)
                slot = preferred if preferred in slots else slots[0]
                cur = c.read8(0x02000364)
                if (slot & 1) != (cur & 1):
                    r.press(RIGHT if slot & 1 else LEFT, wait=9)
                elif (slot >> 1) != (cur >> 1):
                    r.press(DOWN if slot >> 1 else UP, wait=9)
                else:
                    r.press(1, wait=85)
                    cursor_moves += 1
                    if cursor_moves % 3 == 0:
                        preferred = (preferred + 1) % 4
            elif handler in (0x080597E1, 0x0805ED8D, 0x08061411):
                r.press(UP, wait=9)
                r.press(LEFT, wait=9)
                r.press(1, wait=25)
            else:
                r.press(1, wait=62)
        elif seen and r.unlocked():
            assert (fought is None or r.flag(fought)) and c.read8(0x02000148) == 1, (
                trainer,
                turn,
            )
            return
        elif callback in (0x081AAF35, 0x081B3AA9):
            r.press(2, wait=40)
            if c.read32(0x030067D8) == 0x081AAF35:
                r.press(DOWN, wait=15)
                r.press(1, wait=35)
                r.press(1, wait=85)
        else:
            r.press(1, wait=72)
    raise AssertionError(
        (
            "Battle did not finish",
            trainer,
            hex(callback),
            hex(handler) if seen else "dialogue",
        )
    )
