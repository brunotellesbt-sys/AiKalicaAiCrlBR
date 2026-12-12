"""Run the complete private #207 coastal scenario alongside the real caves."""

from types import SimpleNamespace

# isort: off
from vistas import settings
from cavernas import relocate
from costa_teste import BEACH, ENTRY, fixture
from fachadas import transform
from teste import exercise
# isort: on


def pilot(data):
    return relocate(fixture(data), BEACH, 0, ENTRY)


def main():
    a = settings()
    base, candidate = a.old.read_bytes(), a.rom.read_bytes()
    both = pilot(candidate)
    assert both == transform(pilot(base))[0]
    out = a.out / "piloto"
    out.mkdir(exist_ok=True)
    args = SimpleNamespace(edition=a.ed, rom=a.rom, bridge=a.bridge)
    exercise(args, out, candidate, both)


if __name__ == "__main__":
    main()
