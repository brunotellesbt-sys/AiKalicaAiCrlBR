"""Synchronize controller tests with mGBA map loading and optional story dialogue."""


def field_ready(run, *, dialogue=False):
    for _ in range(10):
        if run.unlocked():
            return True
        run.c.frames(48, 0)
    if dialogue:
        for _ in range(48):
            if run.unlocked():
                return True
            run.press(1, wait=45)
    return run.unlocked()


def place_outside(run, location, x, y, *, dialogue=False):
    assert run.unlocked()
    try:
        run.warp(location, x, y)
    except AssertionError:
        # The parent driver allows 210 frames. Some maps are still loading
        # or open a story conversation on arrival at that deadline.
        assert run.location() == location
        assert field_ready(run, dialogue=dialogue)
        assert run.location() == location and run.position() == (x, y)


def cross(run, destination, direction):
    origin = run.location()
    for _ in range(3):
        run.press(direction, hold=11, wait=145)
        if run.location() != origin:
            return run.location() == destination and field_ready(run)
    return False
