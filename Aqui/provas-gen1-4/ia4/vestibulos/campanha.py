"""Recheck the encounters at their current campaign addresses."""

import json
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

# isort: off
from salas import settings, ROOT
from interiores_teste import (
    rows,
    SAVE_FLAGS,
    campaign_maps,
    legacy,
    capture_order,
    check,
)
# isort: on


def main():
    a = settings()
    a.out = a.out / "campanha"
    a.out.mkdir(exist_ok=True)
    data = a.rom.read_bytes()
    records = {r["national_dex"]: r for r in rows() if r["national_dex"] in SAVE_FLAGS}
    cart = campaign_maps(data, records.values())
    low = (
        ROOT / "Aqui/provas-ia2-gen1-4/24-insignias" / (a.ed.lower() + "-23-norman.sav")
    )
    with TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        locked = {
            dex: check(a.core, cart, a.rom, low, tmp, row, False)
            for dex, row in records.items()
        }
        old = legacy(a.core, a.rom, cart, records, a.ed, tmp)
        paths = [
            capture_order(a.core, a.rom, a.save, cart, records, order, tmp, a.out)
            for order in [(488, 491), (491, 488), (492,)]
        ]
    result = {
        "edition": a.ed,
        "rom_sha256": sha256(data).hexdigest(),
        "locked": locked,
        "legacy": old,
        "paths": paths,
    }
    (a.out / "resultado.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    )
    print(a.ed, "OK")


if __name__ == "__main__":
    main()
