"""Unificar o porto da Ilha 5 e a passagem de Surf em Five Isle Meadow."""

from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from struct import pack, pack_into, unpack_from
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT / "tools" / name) for name in ("porymap", "hoenn")]
island = run_path(str(HERE.parent / "gen1-4-ilha5/montar.py"))
common = island["common"]
PORT, MEADOW = (37, 16), (37, 52)
WATER, WALL = 0x112B, 0x112C


def install(data, edition):
    return common["transform"](data, edition, False, HERE)


def parent(data, edition):
    return common["transform"](data, edition, True, HERE)


def cells():
    # A última linha do porto é navegável. O recife fica um bloco abaixo.
    return {
        PORT: [(x, 19, 0x1643, WATER) for x in (21, 22)],
        MEADOW: [
            (1, 14, 0x513, WALL),
            (1, 15, 0x51B, WALL),
            (0, 21, 0x612, WATER),
            (0, 22, 0x61A, WATER),
            (1, 21, 0x513, WALL),
            (1, 22, 0x51B, WALL),
            (0, 24, 0x1E2, WATER),
            (1, 25, 0x510, WATER),
            (1, 26, 0x518, WATER),
            (2, 25, 0x513, WALL),
            (2, 26, 0x51B, WALL),
            (0, 27, 0x510, WATER),
            (1, 27, 0x511, WATER),
            (0, 28, 0x518, WATER),
            (1, 28, 0x519, WATER),
        ],
    }


def prepare(raw):
    from campanha import Campaign, pointer

    game = Campaign(raw)
    buf = bytearray(raw)
    # O banco do porto inclui as peças de Meadow e as do prédio e do deque.
    # O banco antigo só vai até 0x317. Manter os demais mapas como estão.
    src, dst = (game.layouts[game.lids[k]] + 20 for k in (PORT, MEADOW))
    if (pointer(raw, src), pointer(raw, dst)) != (0x10B8210, 0x10B81B0):
        raise ValueError("Banco inesperado na costa da Ilha 5")
    buf[dst : dst + 4] = raw[src : src + 4]

    # Só desenhar no limite virtual. A conexão em x=0 continua livre.
    table = island["coast"]["TABLE"]
    count = unpack_from("<I", raw, table)[0]
    if count != 441:
        raise ValueError("Tabela de divisas inesperada")
    values = set(unpack_from(f"<{count}I", raw, table + 4))
    for key, dx in ((PORT, 24), (MEADOW, 0)):
        for x, y in [(x, 20) for x in range(-7, 0)] + [(-1, y) for y in range(21, 40)]:
            if key == PORT and y > 26:
                continue
            values.add((key[0] << 24) | (key[1] << 16) | ((x + dx + 7) << 8) | (y + 7))
    end = table + 4 * (1 + len(values))
    if end > 0x47A400 or any(raw[table + 4 * (1 + count) : end]):
        raise ValueError("Sem espaço para a quina do porto")
    pack_into(f"<{1+len(values)}I", buf, table, len(values), *sorted(values))

    hook = run_path(str(HERE.parent / "gen1-4-praias/hooks.py"))["compile_hook"]
    start, site = 0x47B900, 0x46E036
    code = hook(0, island["CONTINUE"], HERE / "continuar.c")
    call = common["call"]
    if (
        len(code) > 0x100
        or any(raw[start : start + len(code)])
        or raw[site : site + 4] != call(island["CONTINUE"], site)
    ):
        raise ValueError("Continue da Ilha 5 divergente")
    buf[start : start + len(code)] = code
    buf[site : site + 4] = call(start, site)
    return bytes(buf)


def build(base, out):
    import migrar
    from campanha import Campaign
    from aplicar_edicoes import patch

    source = migrar.pair(base)
    ref = json.loads((HERE.parent / "gen1-4-ilha5/manifest.json").read_bytes())
    if any(
        sha256(data).hexdigest() != ref[ed]["rom_sha256"] for ed, data in source.items()
    ):
        raise ValueError("Usar o par do PR #320")
    prepared = {ed: prepare(raw) for ed, raw in source.items()}
    game = Campaign(prepared["Normal"])
    with TemporaryDirectory() as temp:
        before, editor, after = [Path(temp) / k for k in ("antes", "editor", "depois")]
        migrar.export(before, source)
        migrar.export(editor, prepared)
        paths = set()
        for key, rows in cells().items():
            lid = game.lids[key]
            common["edit"](editor, lid, game.names[key], rows)
            paths.add(f"data/layouts/J{lid}/map.bin")
        final = {ed: patch(raw, editor, paths) for ed, raw in prepared.items()}
        migrar.export(after, final)
        if diff := migrar.differences(after, editor):
            raise ValueError(diff)
        migrar.save_pair(out, source, final, migrar.differences(before, after), after)


if __name__ == "__main__":
    build(*map(Path, sys.argv[1:]))
