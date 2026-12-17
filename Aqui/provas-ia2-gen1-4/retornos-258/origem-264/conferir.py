"""Caso 14. Compara as áreas do #257 com as grades de origem, sem abrir o jogo."""

import argparse
from collections import deque
from csv import DictReader
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from struct import unpack, unpack_from
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
BASE = HERE.parents[1] / "recuo"
sys.path.insert(0, str(BASE))
from ledges import DIR, WATER, field, map_headers


def profile(tiles, attrs):
    """Mesma aproximação a pé usada em ledges.py. Não simula scripts ou teleporte."""

    def kind(t, k):
        if k in DIR:
            return k
        if t == 1023 or t & 0xC00 or k in WATER or 56 <= k <= 63:
            return -1
        return t >> 12

    return tuple(kind(t, k) for t, k in zip(tiles, attrs, strict=True))


def reach(w, h, terrain, start):
    assert 0 <= terrain[start] <= 15
    pending = deque([start])
    found = {start}
    while pending:
        i = pending.popleft()
        for dx, dy in DIR.values():
            x, y = i % w + dx, i // w + dy
            if not (0 <= x < w and 0 <= y < h):
                continue
            j = y * w + x
            if DIR.get(terrain[j]) == (dx, dy):
                x, y = x + dx, y + dy
                if not (0 <= x < w and 0 <= y < h):
                    continue
                j = y * w + x
            elif terrain[i] not in (0, 15, terrain[j]) and terrain[j] not in (0, 15):
                continue
            if 0 <= terrain[j] <= 15 and j not in found:
                pending.append(j)
                found.add(j)
    return found


def read_original(folder, files, row, w, h):
    def verified(name):
        raw = (folder / name).read_bytes()
        assert sha256(raw).hexdigest() == files[name], name
        return raw

    grid, primary, secondary = row["arquivos"]
    base = unpack(f"<{w * h}H", verified(grid))
    banks = verified(primary), verified(secondary)
    size, split, mask = (4, 640, 511) if "_frlg/" in primary else (2, 512, 255)

    def behavior(ident):
        bank = int(ident >= split)
        return unpack_from("<H", banks[bank], size * (ident - bank * split))[0] & mask

    return base, tuple(behavior(t & 1023) for t in base)


def compare(source, current, w):
    raw, old = source
    tiles, attrs = current
    first, last = profile(raw, old), profile(tiles, attrs)
    jumps = {i: k for i, k in enumerate(old) if k in DIR}
    assert jumps == {i: k for i, k in enumerate(attrs) if k in DIR}
    around = set()
    for i, k in jumps.items():
        dx, dy = DIR[k]
        for sign in (-1, 0, 1):
            x, y = i % w + sign * dx, i // w + sign * dy
            if 0 <= x < w and 0 <= y < len(old) // w:
                around.add(y * w + x)
    touched = [i for i in range(len(old)) if raw[i] != tiles[i] or old[i] != attrs[i]]
    return {
        "grade": sum(a != b for a, b in zip(raw, tiles, strict=True)),
        "comportamento": sum(a != b for a, b in zip(old, attrs, strict=True)),
        "salto_e_vizinhos": [
            [i % w, i // w, old[i], attrs[i]] for i in touched if i in around
        ],
        "perfil": [
            [i % w, i // w, first[i], last[i]] for i in touched if first[i] != last[i]
        ],
    }


def load_reference(roms, edition, expected):
    """Com --roms, conferir os bytes fornecidos sem aplicar ou desfazer etapas."""
    if roms is None:
        reader = run_path(str(ROOT / "tools/hoenn/gen1_4_downloads.py")).get("rom_at_layer")
        if reader is not None:
            data = reader(ROOT, edition, "gen1-4-foz")
        else:
            # No próprio #264 o leitor de etapas ainda não existia.
            data = (ROOT / "roms" / f"Pokemon-Journey-Gen1-4-{edition}.gba").read_bytes()
    else:
        data = (roms / f"Pokemon-Journey-Gen1-4-{edition}.gba").read_bytes()
    if sha256(data).hexdigest() != expected:
        raise ValueError(f"{edition} não corresponde à referência do #264")
    return data


def verify(roms, folder=None):
    record = json.loads((HERE / "base.json").read_bytes())
    with (HERE.parent / "mapas.tsv").open(encoding="utf-8") as f:
        targets = {r["mapa"]: r for r in DictReader(f, delimiter="\t")}
    assert len(targets) == 22 and targets.keys() == record["mapas"].keys()
    results = [
        "id\tmapa\tsaltos\tgrade_alterada\tcomportamento_alterado\tperfil_a_pe_alterado\tpares_iguais"
    ]
    same = {}
    for ed in ("Normal", "Hard"):
        data = load_reference(roms, ed, record["roms"][ed])
        ptr = {f"{g}.{n}": off for g, n, off in map_headers(data)}
        audit = json.loads((BASE / f"triagem/{ed}-depois.json").read_bytes())["triagem"]
        assert {k for k, r in audit.items() if r["sentido_unico"]} == targets.keys()
        examined = jumps = 0
        for mid, target in targets.items():
            row = record["mapas"][mid]
            w, h, tiles, attrs = field(data, ptr[mid])
            assert same.setdefault(mid, (w, h, tiles, attrs)) == (w, h, tiles, attrs)
            count = sum(k in DIR for k in attrs)
            assert count == int(target["saltos_na_grade"])
            delta = row["delta"]
            if folder:
                original = read_original(folder, record["sha256"], row, w, h)
                assert compare(original, (tiles, attrs), w) == delta, mid
            current = profile(tiles, attrs)
            old = list(current)
            changed = set()
            for x, y, before, now in delta["perfil"]:
                i = y * w + x
                assert 0 <= x < w and 0 <= y < h and i not in changed
                assert current[i] == now and now != before
                changed.add(i)
                old[i] = before
            if folder:
                assert tuple(old) == profile(*original)
            pairs = audit[mid]["sentido_unico"]
            assert len(pairs) == int(target["pares_locais"])
            for a, b in pairs:
                for start, end, allowed in [(a, b, True), (b, a, False)]:
                    first = reach(w, h, old, start)
                    last = reach(w, h, current, start)
                    assert first - changed == last - changed, (mid, start)
                    assert (end in first) == (end in last) == allowed, (mid, a, b)
            examined += len(pairs)
            jumps += count
            if ed == "Normal":
                results.append(
                    "\t".join(
                        map(
                            str,
                            [
                                mid,
                                row["nome"],
                                count,
                                delta["grade"],
                                delta["comportamento"],
                                len(changed),
                                len(pairs),
                            ],
                        )
                    )
                )
        assert (examined, jumps) == (42, 571)
    return "\n".join(results) + "\n"


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Use Python sem -O")
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--roms", type=Path, help="Pasta com o par exato do #264")
    p.add_argument(
        "--fonte", type=Path, help="Raiz da fonte original fixada em base.json"
    )
    args = p.parse_args()
    table = verify(args.roms, args.fonte)
    assert table == (HERE / "resultado.tsv").read_text(encoding="utf-8")
    print(
        "Normal e Hard · 22 mapas, 571 saltos e 42 pares locais com os dois sentidos conferidos"
    )
