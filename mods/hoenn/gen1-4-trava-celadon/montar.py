"""Travessia de Celadon e continuidade visual do cais de Vermilion."""

from hashlib import sha256
from pathlib import Path
from runpy import run_path
from struct import pack, pack_into, unpack_from
from tempfile import TemporaryDirectory
import json, shutil, sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "tools/porymap"))
common = run_path(str(HERE.parent / "gen1-4-sem-bases/montar.py"))
ROM = 0x08000000
SITE, PREVIOUS, CODE = 0x1A6F50, 0x51AA6C, 0x51AAA0
VIEW, END = 0x520000, 0x522000
PORT = (37, 5)
# Mesmo desenho da linha 37. A faixa fora do acesso continua bloqueada.
PIER = (0x152C, 0x0702, 0x05C1, 0x0703, 0x152A)
ROWS = [(x, y, 0x152B, block) for y in (38, 39) for x, block in enumerate(PIER, 21)]


def install(data, edition):
    return common["transform"](data, edition, False, HERE)


def parent(data, edition):
    return common["transform"](data, edition, True, HERE)


def celadon(buf, game):
    from mapa import pointer

    canal, city = [game.layouts[game.lids[k]] for k in [(96, 9), (37, 6)]]
    a, b = [pointer(buf, layout + 16) for layout in (canal, city)]
    if (a, b) != (0x10B81E0, 0x10B8960) or buf[a : a + 12] != buf[b : b + 12]:
        raise ValueError("Os gráficos primários ou as paletas da divisa mudaram")
    call = common["call"]
    if buf[SITE : SITE + 4] != call(PREVIOUS, SITE):
        raise ValueError("A cadeia de carregamento mudou")
    # Mesma rotina Thumb de Water Path. Comparar o destino e o banco
    # de origem nos dois sentidos. Os outros pares seguem pelo #312.
    routine = buf[0x516158:0x516178]
    if routine != buf[PREVIOUS : PREVIOUS + 32]:
        raise ValueError("Rotina de gráficos divergente")
    code = routine + pack("<5I", *(ROM + n for n in (canal, b, city, a, PREVIOUS + 1)))
    if any(buf[CODE : CODE + len(code)]):
        raise ValueError("Reserva ocupada")
    buf[CODE : CODE + len(code)] = code
    buf[SITE : SITE + 4] = call(CODE, SITE)


def camera(buf):
    # O #308 convertia a água e as antigas pedras em 0x152B.
    # Acrescentar as dez trocas depois dessas, inclusive para o save do #313.
    if unpack_from("<I", buf, 0x51EE24)[0] != ROM + VIEW:
        raise ValueError("Tabela de câmera diferente")
    n = unpack_from("<H", buf, VIEW)[0]
    cursor = VIEW + 2 + 4 * n
    pairs = [unpack_from("<HH", buf, VIEW + 2 + 4 * i) for i in range(n)]
    records = bytearray()
    found = False
    while cursor < END:
        key, size = unpack_from("<HH", buf, cursor)
        if key == 0xFFFF:
            break
        cursor += 4
        cells = buf[cursor : cursor + size * 3]
        cursor += size * 3 + size % 2
        if key == 0x0525:
            found = True
            for x, y, old, new in ROWS:
                if (old, new) not in pairs:
                    pairs.append((old, new))
                cells += pack("<BBB", x + 7, y + 7, pairs.index((old, new)))
        records += pack("<HH", key, len(cells) // 3) + cells + bytes(len(cells) % 2)
    out = (
        pack("<H", len(pairs))
        + b"".join(pack("<HH", *p) for p in pairs)
        + records
        + b"\xff\xff"
    )
    if not found or VIEW + len(out) > END or any(buf[cursor + 2 : VIEW + len(out)]):
        raise ValueError("Não há espaço para atualizar a câmera de Vermilion")
    buf[VIEW : VIEW + len(out)] = out


def build(base, out):
    import migrar
    from campanha import Campaign
    from aplicar_edicoes import patch

    source = migrar.pair(base)
    ref = json.loads((HERE.parent / "gen1-4-ilha1/manifest.json").read_bytes())
    if any(sha256(r).hexdigest() != ref[ed]["rom_sha256"] for ed, r in source.items()):
        raise ValueError("Use as duas ROMs do #313")
    game = Campaign(source["Normal"])
    with TemporaryDirectory() as tmp:
        before, editor, after = [Path(tmp) / n for n in ("antes", "editor", "depois")]
        migrar.export(before, source)
        shutil.copytree(before, editor)
        common["edit"](editor, game.lids[PORT], game.names[PORT], ROWS)
        changes = migrar.differences(before, editor)
        if changes != {"data/layouts/J486/map.bin"}:
            raise ValueError(changes)
        final = {}
        for ed, raw in source.items():
            buf = bytearray(patch(raw, editor, changes))
            celadon(buf, Campaign(raw))
            camera(buf)
            final[ed] = bytes(buf)
        migrar.export(after, final)
        if diff := migrar.differences(after, editor):
            raise ValueError(diff)
        migrar.save_pair(out, source, final, changes, after)


if __name__ == "__main__":
    build(*map(Path, sys.argv[1:]))
