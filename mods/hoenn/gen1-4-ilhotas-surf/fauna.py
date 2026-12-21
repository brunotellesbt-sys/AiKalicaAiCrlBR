"""Aplicar os critérios de famílias do #291 aos habitats das ilhotas."""
from collections import Counter
from pathlib import Path
from runpy import run_path
from struct import pack_into, unpack_from
from mapa import pointer

rules = run_path(str(Path(__file__).resolve().parent.parent / "gen1-4-encontros/montar.py"))
POOL, HAB = rules["POOL"], rules["HAB"]
POOLS, HABITATS = rules["POOLS"], rules["HABITATS"]


def families(raw, mid, existing, templates):
    # Tabelas com muita fauna aquática têm só sete vagas no habitat.
    # As combinações menores também usam raízes das ilhas do #291.
    options = templates + [
        [276, 191, 234, 357], [415, 427, 241, 128], [263, 309, 235, 234],
        [191, 415, 357, 235], [177, 276, 234, 128], [427, 161, 241, 357],
        [263, 191, 276, 357], [415, 309, 161, 234], [177, 427, 276, 235],
    ]
    valid = []
    for roots in options:
        members = existing.union(*(set.union(*rules["stages"](raw, r)) for r in roots))
        if len(members) <= 22:
            weights = (7, 5, 4, 3, 1) if len(roots) == 5 else (8, 6, 4, 2)
            valid.append(([r for r, n in zip(roots, weights, strict=True) for _ in range(n)], members))
    return valid[(mid + mid // 256) % len(valid)]


def fill(raw, out, keys):
    rows = rules["rows"]
    pools = {(mid, a): (i, ids[:n]) for i, (mid, a, n, *ids)
             in enumerate(rows(raw, POOLS, POOL))}
    # A busca é linear e tanto linha vazia como ausente retornam falso.
    # Não deslocar nem sobrescrever nenhuma tabela ativa.
    empty = iter(i for (_, a), (i, ids) in pools.items() if a == 4 and not ids)
    habitats = {mid: (i, set(ids[:n])) for i, (mid, n, *ids)
                in enumerate(rows(raw, HABITATS, HAB))}
    headers = {}
    for off in range(0x1281100, 0x1281100 + 655 * 84, 84):
        group, number = raw[off:off + 2]
        if group == 255:
            break
        headers[group * 256 + number] = off + 4
    sea = 76 * 256
    templates = [list(dict.fromkeys(pools[i, 0][1])) for i in range(sea, sea + 10)]
    for n, origin in [(9, 3), (12, 4)]:
        if rules["owner"](raw, 96 * 256 + n) != 93:
            raise ValueError("Origem do canal divergente")
        pack_into("<H", out, pointer(raw, 0x89F628 + 96 * 8) + n * 2, sea + origin + 1)

    owners = {k: rules["owner"](out, k[0] * 256 + k[1]) for k in keys}
    added, methods = {}, {}
    for mid in sorted(set(owners.values())):
        pos = headers[mid]
        if not unpack_from("<I", raw, pos)[0]:
            # Frequência e níveis de referência das ilhotas já habitadas.
            out[pos:pos + 4] = raw[headers[sea]:headers[sea] + 4]
        i, pool = pools.get((mid, 0), (None, []))
        if not pool:
            h, existing = habitats[mid]
            pool, members = families(raw, mid, existing, templates)
            if i is None:
                i = next(empty)
            POOL.pack_into(out, POOLS[0] + i * POOL.size, mid, 0, len(pool), *pool, 0, 0, 0, 0)
            HAB.pack_into(out, HABITATS[0] + h * HAB.size, mid, len(members),
                          *sorted(members), *([0] * (22 - len(members))))
            added[mid] = members
        if len(pool) != 20 or not 4 <= len(set(pool)) <= 6:
            raise ValueError((mid, pool))
        methods[mid] = {r: 5 * n for r, n in Counter(pool).items()}
    rules["update_area"](raw, out, added)
    return {k: (divmod(mid, 256), methods[mid]) for k, mid in owners.items()}
