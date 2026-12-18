"""Montagem Gen 1–4 a partir da margem de Pallet (#289)."""

from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from struct import pack_into, unpack_from
import re
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASE = HERE.parent / "gen1-4-pallet-lago"
CODE = 0x4E6F50
call = run_path(str(HERE.parent / "gen1-4-foz/hooks.py"))["call"]


def transform(source, edition, inverse, folder=HERE):
    info = json.loads((folder / "manifest.json").read_bytes())[edition]
    name = edition + ("-volta" if inverse else "")
    patch = (folder / (name + ".bps")).read_bytes()
    src, dst = ("rom", "parent") if inverse else ("parent", "rom")
    for data, key in [(source, src), (patch, name)]:
        if sha256(data).hexdigest() != info[key + "_sha256"]:
            raise ValueError(f"Origem divergente em {edition}, {key}")
    out = run_path(str(ROOT / "tools/unova/bps.py"))["apply"](patch, source)
    if sha256(out).hexdigest() != info[dst + "_sha256"]:
        raise ValueError(f"Resultado divergente em {edition}")
    return out


def install(data, edition):
    return transform(data, edition, False)


def parent(data, edition):
    return transform(data, edition, True)


def assemble():
    with TemporaryDirectory() as tmp:
        obj = Path(tmp) / "atlas.o"
        out = obj.with_suffix(".bin")
        subprocess.run(["arm-none-eabi-as", HERE / "atlas.s", "-o", obj], check=True)
        subprocess.run(
            ["arm-none-eabi-objcopy", "-O", "binary", "-j", ".text", obj, out],
            check=True,
        )
        return out.read_bytes()


def edit(project, lid, name, rows):
    from testar import execute

    script = run_path(str(HERE.parent / "gen1-4-margens/oficina.py"))["SCRIPT"]
    cfg = project / "porymap.user.cfg"
    original = cfg.read_bytes()
    js = project / "rocha.js"
    try:
        cfg.write_text(
            f"recent_map_or_layout={name}\nuse_encounter_json=1\ncustom_scripts=rocha.js:1\n"
        )
        js.write_text(script % (json.dumps(name), json.dumps(rows)))
        with TemporaryDirectory() as folder:
            execute("porymap", Path(folder), project, "EDICAO_OK")
            log = (Path(folder) / "log").read_text()
    finally:
        cfg.write_bytes(original)
        js.unlink(missing_ok=True)
    result = [tuple(map(int, q)) for q in re.findall(r"CELULA (\d+) (\d+) (\d+)", log)]
    if result != [(x, y, b) for x, y, a, b in rows]:
        raise ValueError(f"Leitura divergente no Porymap em {name}")
    grid = project / f"data/layouts/J{lid}/map.bin"
    data = bytearray(grid.read_bytes())
    width = next(
        row["width"]
        for row in json.loads((project / "data/layouts/layouts.json").read_bytes())[
            "layouts"
        ]
        if row["id"] == f"LAYOUT_J{lid}"
    )
    for x, y, value in result:
        pack_into("<H", data, 2 * (x + y * width), value)
    grid.write_bytes(data)
    print(name, result, flush=True)


def atlas(data, code):
    if len(code) > 176 or any(data[CODE : CODE + len(code)]):
        raise ValueError("Reserva do atlas ocupada")
    if [unpack_from("<I", data, i)[0] for i in (0x17B200, 0x17AE34)] != [2072, 12576]:
        raise ValueError("Tamanho do atlas mudou")
    data[CODE : CODE + len(code)] = code
    for site, target, delta in [
        (0x17B1C8, 0x18F790, 0),
        (0x17AD4C, 0x18F790, 4),
        (0x1A7FE2, 0x1A40E0, 20),
        (0x17ACE2, 0x18F7D8, None),
        (0x17ACEC, 0x18F7D8, None),
    ]:
        if data[site : site + 4] != (
            call(target, site) if target > site else bytes.fromhex("fcf77df8")
        ):
            raise ValueError(f"Chamada divergente {site:x}")
        data[site : site + 4] = (
            call(CODE + delta, site) if delta is not None else bytes.fromhex("c046c046")
        )


def outdoor(data, game):
    seen = set()
    for key, h in game.headers.items():
        p = unpack_from("<I", data, h + 4)[0] - 0x8000000
        count = data[p + 3]
        if not count:
            continue
        addr = unpack_from("<I", data, p + 16)[0] - 0x8000000
        keep = bytearray()
        for i in range(addr, addr + count * 12, 12):
            if data[i + 5] == 8:
                x, y = unpack_from("<HH", data, i)
                seen.add((key, x, y))
            else:
                keep.extend(data[i : i + 12])
        if len(keep) != count * 12:
            data[p + 3] = len(keep) // 12
            data[addr : addr + count * 12] = keep.ljust(count * 12, b"\0")
            if not keep:
                pack_into("<I", data, p + 16, 0)
    if len(seen) != 75 or len({k for k, x, y in seen}) != 13:
        raise ValueError("Entradas divergentes")
    # Atributos de Emerald são de dois bytes. Espelhar também as versões
    # abertas para que o cache de uma partida antiga exiba terreno contínuo.
    for bank, slots in [
        (
            0x10B9050,
            [
                (0x26, 0x36, 0x26),
                (0x27, 0x37, 0x27),
                (0x1A0, 0x1A1, 0x79),
                (0x1A8, 0x1A9, 0x79),
                (0x1B0, 0x1B1, 0x79),
            ],
        ),
        (0x10B8FA8, [(8, 16, 0x49)]),
        (0x10B8F90, [(0x71, 0x78, 0x71)]),
    ]:
        blocks, attrs = (v - 0x8000000 for v in unpack_from("<II", data, bank + 12))
        for closed, opened, wall in slots:
            base = blocks + 16 * wall
            for t in (closed, opened):
                data[blocks + 16 * t : blocks + 16 * t + 16] = data[base : base + 16]
                pack_into(
                    "<H",
                    data,
                    attrs + 2 * t,
                    unpack_from("<H", data, attrs + 2 * wall)[0] & 0xFF00,
                )
    return seen


def rooms(data, game):
    from mapa import pointer

    table = pointer(data, 0x1516C90 + 25 * 4)
    layouts = pointer(data, 0x9B5EC)
    safe = game.headers[0, 0]
    for n in range(24):
        k = 25, n
        head = game.headers[k]
        lid = game.lids[k]
        if (
            lid != 197 + n
            or list(game.lids.values()).count(lid) != 1
            or data[head + 23] != 9
        ):
            raise ValueError(k)
        # Ponteiros legados têm destino válido e nenhum conteúdo próprio.
        pack_into("<I", data, table + 4 * n, 0x8000000 + safe)
        pack_into("<I", data, layouts + 4 * (lid - 1), 0x8000000 + game.layouts[1])
        data[head : head + 28] = bytes(28)
    # Grades, bordas e cabeçalhos dos interiores. Somente endereços exclusivos.
    data[0x1331130:0x1332D24] = bytes(0x1332D24 - 0x1331130)


def office(project, source):
    import migrar
    from campanha import Campaign

    game = Campaign(source)
    tasks = {}
    for line in (HERE / "grade.tsv").read_text().splitlines()[1:]:
        k, x, y, a, z = line.split()
        key = tuple(map(int, k.split(".")))
        tasks.setdefault(key, []).append((int(x), int(y), int(a, 16), int(z, 16)))
    grids = set()
    for key, rows in tasks.items():
        lid = game.lids[key]
        edit(project, lid, game.names[key], rows)
        grids.add(f"data/layouts/J{lid}/map.bin")
    return grids


def build(base, output):
    sys.path.insert(0, str(ROOT / "tools/porymap"))
    import migrar
    from campanha import Campaign
    from aplicar_edicoes import patch
    from conteudo import remove

    source = migrar.pair(base)
    code = assemble()
    final = {}
    with TemporaryDirectory() as tmp:
        project, rebuilt = (Path(tmp) / p for p in ("oficina", "final"))
        migrar.export(project, source)
        grids = office(project, source["Normal"])
        for ed, data in source.items():
            if (
                sha256(data).hexdigest()
                != json.loads((BASE / "manifest.json").read_bytes())[ed]["rom_sha256"]
            ):
                raise ValueError("Usar o par do #289")
            game = Campaign(data)
            buf = bytearray(patch(data, project, grids))
            atlas(buf, code)
            outdoor(buf, game)
            rooms(buf, game)
            remove(buf)
            final[ed] = bytes(buf)
        migrar.export(rebuilt, final)
        for path in grids:
            if (project / path).read_bytes() != (rebuilt / path).read_bytes():
                raise ValueError(path)
        a, z = migrar.files(project), migrar.files(rebuilt)
        changes = (
            grids
            | (a.keys() ^ z.keys())
            | {k for k in a.keys() & z.keys() if a[k].read_bytes() != z[k].read_bytes()}
        )
        migrar.save_pair(output, source, final, changes, rebuilt)


if __name__ == "__main__":
    build(*map(Path, sys.argv[1:]))
