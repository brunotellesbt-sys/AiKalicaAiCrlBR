"""Nivelar os patamares da Gen 1–4 depois da remoção das bases."""

from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from struct import pack_into, unpack_from
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASE = HERE.parent / "gen1-4-sem-bases"
transform = run_path(str(BASE / "montar.py"))["transform"]


def install(data, edition):
    return transform(data, edition, False, HERE)


def parent(data, edition):
    return transform(data, edition, True, HERE)


def hill(buf):
    # A Trainer Hill monta o centro de 16 x 16 depois de carregar a grade.
    # Quatro modos de quatro andares, 952 bytes por andar. As últimas
    # quatro posições de cada registro pertencem aos treinadores.
    totals = {}
    for mode in range(4):
        base = unpack_from("<I", buf, 0x121EEA0 + mode * 4)[0] - 0x08000000
        if base != 0x1221E24 - mode * 0xEE8:
            raise ValueError("Tabela da Trainer Hill divergente")
        for floor in range(4):
            tiles = base + 952 * (floor + 1) - 292
            for i in range(256):
                tile = buf[tiles + i]
                if not 56 <= buf[0x110CE1C + 2 * tile] <= 63:
                    continue
                key = mode, floor
                totals[key] = totals.get(key, 0) + 1
                buf[tiles + i] = {(0, 0): 0x3B, (1, 2): 0xBB}[key]
                row, x = divmod(i, 16)
                at = tiles + 256 + 2 * row
                collision = unpack_from("<H", buf, at)[0]
                pack_into("<H", buf, at, collision & ~(1 << (15 - x)))
        if any(m == mode for m, _ in totals):
            # Soma do desafio local. Os quatro registros precedem o cabeçalho no ELF.
            pack_into("<I", buf, base + 0xEE4, sum(buf[base : base + 0xEE0]))
    if totals != {(0, 0): 38, (1, 2): 91}:
        raise ValueError(totals)


def attributes(buf, layouts):
    from bancos import indexes, symbols
    from mapa import pointer

    pairs, counts = indexes(buf, layouts)
    cleared = set()
    for fr, primary, secondary in set(pairs.values()):
        size = 4 if fr else 2
        for bank in (primary, secondary):
            addr = pointer(buf, bank + 16)
            name, length = symbols().get(addr, ("", 0))
            count = counts[bank]
            if name.startswith("gMetatileAttributes_"):
                count = max(count, length // size)
            for i in range(addr, addr + count * size, size):
                if 56 <= buf[i] <= 63:  # MB_JUMP_EAST até MB_JUMP_SOUTHWEST
                    buf[i] = 0
                    cleared.add(i)
    print(f"{len(cleared)} comportamentos de salto retirados")


def scenes(buf):
    text = run_path(str(BASE / "conteudo.py"))
    # Dois passos normais percorrem a mesma distância. Reutilizar o espaço
    # da pausa que seguia o salto. Não trocar saltos em outras animações.
    for addr in (0x2A3B73, 0x2A3B82, 0x2AC977):
        if buf[addr : addr + 2] != b"\x0c\x14":
            raise ValueError(hex(addr))
        buf[addr : addr + 2] = b"\x08\x08"
    for site in (0x2A3B00, 0x2A3B24, 0x2A3B41, 0x2AC8F6):
        if buf[site : site + 3] != b"\x2f\x0a\x00":
            raise ValueError(hex(site))
        buf[site : site + 3] = bytes(3)  # nop em lugar de playse SE_LEDGE
    # Viridian. O movimento antigo só tinha dois bytes. Usar o fim da
    # sequência de dois passos com step_end que já existe na Rota 103.
    if (
        buf[0x33DDBE:0x33DDC2] != text["ref"](0x33DDC7)
        or buf[0x2A3B77:0x2A3B7A] != b"\x08\x08\xfe"
    ):
        raise ValueError("Movimento de Viridian divergente")
    buf[0x33DDBE:0x33DDC2] = text["ref"](0x2A3B77)
    buf[0x33DDC7] = 8
    for addr, line in {
        0x345CCE: "The road goes both ways./You can walk back to PALLET TOWN!",
        0x2AA2FC: "MAUVILLE is south of here./The return trip is easy too!",
        0x2EB24A: "I like riding my ACRO BIKE/on this trail!",
    }.items():
        text["replace"](buf, addr, text["encode"](line))


def build(base, output, edited=None):
    sys.path.insert(0, str(ROOT / "tools/porymap"))
    import migrar
    from campanha import Campaign
    from aplicar_edicoes import patch

    office = run_path(str(HERE / "oficina.py"))
    source = migrar.pair(base)
    metadata = json.loads((BASE / "manifest.json").read_bytes())
    plan = office["plan"]()
    for ed, rom in source.items():
        if sha256(rom).hexdigest() != metadata[ed]["rom_sha256"]:
            raise ValueError("Usar o par de gen1-4-sem-bases")
    with TemporaryDirectory() as tmp:
        original, rebuilt = (Path(tmp) / p for p in ("origem", "final"))
        migrar.export(original, source)
        before = {
            k: sha256(f.read_bytes()).digest()
            for k, f in migrar.files(original).items()
        }
        if edited is None:
            edited = original
            office["apply"](edited, Campaign(source["Normal"]))
        grids = {f"data/layouts/J{lid}/map.bin" for lid in plan}
        final = {}
        for ed, data in source.items():
            game = Campaign(data)
            buf = bytearray(patch(data, edited, grids))
            from mapa import pointer

            for lid, rows in plan.items():
                layout = game.layouts[lid]
                width = unpack_from("<I", data, layout)[0]
                start = pointer(data, layout + 12)
                for x, y, a, z in rows:
                    at = start + 2 * (x + y * width)
                    if [unpack_from("<H", v, at)[0] for v in (data, buf)] != [a, z]:
                        raise ValueError((ed, lid, x, y))
            hill(buf)
            attributes(buf, game.layouts)
            scenes(buf)
            final[ed] = bytes(buf)
        migrar.export(rebuilt, final)
        for path in grids:
            if (edited / path).read_bytes() != (rebuilt / path).read_bytes():
                raise ValueError(path)
        after = migrar.files(rebuilt)
        changes = before.keys() ^ after.keys() | {
            k
            for k, f in after.items()
            if sha256(f.read_bytes()).digest() != before.get(k)
        }
        migrar.save_pair(output, source, final, changes, rebuilt)


if __name__ == "__main__":
    build(*map(Path, sys.argv[1:]))
