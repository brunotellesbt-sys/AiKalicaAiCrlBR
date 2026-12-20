"""Acrescentar o Poké Mart de Pallet à campanha do #314."""

from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from shutil import copytree
from struct import pack, pack_into, unpack_from
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
common = run_path(str(HERE.parent / "gen1-4-sem-bases/montar.py"))
PALLET, SHOP, PEWTER = (37, 0), (96, 13), (40, 3)
ROM = 0x08000000
# Após os nomes das rotas de Surf. Sem mover a tabela ou os mapas anteriores.
HEADER = 0x524300
SLOT = 0x51E080 + SHOP[1] * 4
# Fachada de Kanto, duas flores e calçada. A faixa x=6 continua aberta até o sul.
FACADE = (
    (0x3028, 0x3029, 0x302A, 0x302B),
    (0x0430, 0x0431, 0x0432, 0x0433),
    (0x0438, 0x0439, 0x043A, 0x043B),
    (0x0440, 0x0441, 0x0462, 0x0463),
    (0x3009, 0x3001, 0x32A6, 0x328E, 0x328F),
    (0x3004, 0x3004, 0x32B6, 0x329E, 0x329F),
)


def install(data, edition):
    return common["transform"](data, edition, False, HERE)


def parent(data, edition):
    return common["transform"](data, edition, True, HERE)


def cells(game):
    _, grid, *_ = game.layout(game.lids[PALLET])
    return [
        (x, y, unpack_from("<H", grid, 2 * (x + 26 * y))[0], block)
        for y, row in enumerate(FACADE, 18)
        for x, block in enumerate(row, 2)
    ]


def add_shop(game):
    from mapa import pointer

    buf = bytearray(game.data)
    if (
        pointer(buf, 0x1516C90 + 4 * SHOP[0]) != SLOT - 52
        or any(buf[SLOT : SLOT + 4])
        or any(buf[HEADER : HEADER + 0x100])
    ):
        raise ValueError("Reserva do Mart ocupada")
    # Reutiliza o piso e os scripts normais do Mart de Pewter, sem a encomenda de Viridian.
    shop = game.headers[PEWTER]
    town = game.headers[PALLET]
    interior = pointer(buf, shop + 4)
    outside = pointer(buf, town + 4)
    if (
        game.lids[PEWTER] != 450
        or buf[interior : interior + 4] != bytes([3, 3, 0, 0])
        or buf[outside + 1] != 4
    ):
        raise ValueError("Eventos da base divergentes")
    door = HEADER + 28
    warps = door + 20
    events = warps + 40
    returns = events + 20
    objects = returns + 8
    # Conservar todos os índices de Pallet, inclusive o do porto (3).
    buf[door : door + 20] = buf[outside : outside + 20]
    old = pointer(buf, outside + 8)
    buf[warps : warps + 32] = buf[old : old + 32]
    pack_into("<hhBBBB", buf, warps + 32, 4, 21, 0, 0, SHOP[1], SHOP[0])
    buf[door + 1] = 5
    pack_into("<I", buf, door + 8, ROM + warps)
    pack_into("<I", buf, town + 4, ROM + door)
    # Cabeçalho próprio. Só o tapete vermelho em (4, 7) é uma saída.
    buf[HEADER : HEADER + 28] = buf[shop : shop + 28]
    buf[HEADER + 20] = buf[town + 20]
    pack_into("<I", buf, HEADER + 4, ROM + events)
    pack_into("<I", buf, SLOT, ROM + HEADER)
    pack_into("<4B4I", buf, events, 2, 1, 0, 0, ROM + objects, ROM + returns, 0, 0)
    pack_into("<hhBBBB", buf, returns, 4, 7, 3, 4, PALLET[1], PALLET[0])
    # Atendente e cliente com a dica sobre criar Pokémon. Nada bloqueia o balcão.
    src = pointer(buf, interior + 4)
    for i, index in enumerate((2, 1)):
        dest = objects + 24 * i
        buf[dest : dest + 24] = buf[src + 24 * index : src + 24 * (index + 1)]
        buf[dest] = i + 1
    pack_into("<hh", buf, objects + 24 + 4, 8, 2)
    return bytes(buf)


def build(base, out):
    sys.path[:0] = [str(ROOT / "tools" / k) for k in ("porymap", "hoenn")]
    import migrar
    from aplicar_edicoes import patch
    from campanha import Campaign

    refresh = run_path(str(HERE.parent / "gen1-4-saidas-surf/montar.py"))[
        "refresh_view"
    ]
    manifest = json.loads(
        (HERE.parent / "gen1-4-trava-celadon/manifest.json").read_bytes()
    )
    raw = migrar.pair(base)
    if any(
        sha256(data).hexdigest() != manifest[ed]["rom_sha256"]
        for ed, data in raw.items()
    ):
        raise ValueError("Use as ROMs do #314")
    with TemporaryDirectory() as tmp:
        before, ref, folder, after = [
            Path(tmp) / name for name in ("antes", "eventos", "editor", "depois")
        ]
        migrar.export(before, raw)
        migrar.check_archive(before, base / migrar.ARCHIVE.name)
        game, hard = migrar.common(raw)
        rows = cells(game)
        if rows != cells(hard):
            raise ValueError("Pallet divergente entre edições")
        prepared = {ed: add_shop(Campaign(data)) for ed, data in raw.items()}
        migrar.export(ref, prepared)
        copytree(ref, folder)
        common["edit"](folder, game.lids[PALLET], game.names[PALLET], rows)
        changes = migrar.differences(ref, folder)
        if changes != {"data/layouts/J481/map.bin"}:
            raise ValueError(changes)
        final = {}
        for ed, data in prepared.items():
            buf = bytearray(patch(data, folder, changes))
            refresh(buf, {PALLET: rows}, game, source=0x520000)
            final[ed] = bytes(buf)
        migrar.export(after, final)
        if diff := migrar.differences(after, folder):
            raise ValueError(diff)
        old, new = migrar.files(before), migrar.files(after)
        extra = {
            f"data/maps/PalletTown_Mart_Frlg/{f}" for f in ("map.json", "scripts.inc")
        }
        if new.keys() - old.keys() != extra or old.keys() - new.keys():
            raise ValueError("Só o interior de Pallet deve ser acrescentado")
        paths = extra | {
            name
            for name, path in old.items()
            if path.read_bytes() != new[name].read_bytes()
        }
        migrar.save_pair(out, raw, final, paths, after)


if __name__ == "__main__":
    build(*map(Path, sys.argv[1:]))
