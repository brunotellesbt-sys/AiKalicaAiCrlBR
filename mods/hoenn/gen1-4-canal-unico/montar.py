"""Recompor a 129 do #402 sobre o #401, preservando Fallarbor e Vermilion."""

from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from struct import pack_into
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
SURF = run_path(str(HERE.parent / "gen1-4-surf-403/montar.py"))
FALLARBOR = run_path(str(HERE.parent / "gen1-4-passagem-fallarbor/montar.py"))
COMMON = SURF["common"]
Campaign = SURF["Campaign"]


def install(data, edition):
    return COMMON["transform"](data, edition, False, HERE)


def parent(data, edition):
    return COMMON["transform"](data, edition, True, HERE)


def assemble(folder):
    obj, code = folder / "retomar.o", folder / "retomar.bin"
    subprocess.run(["arm-none-eabi-as", HERE / "retomar.s", "-o", obj], check=True)
    subprocess.run(["arm-none-eabi-objcopy", "-O", "binary", "-j", ".text", obj, code], check=True)
    return code.read_bytes()


def prepare(src, edition, code):
    # O BPS inverso autentica a edição e recupera os índices espaciais, GPS,
    # recifes dinâmicos, Atlas, conexões e dimensões exatas de J1548/J1583.
    surf = FALLARBOR["parent"](src, edition)
    old = SURF["parent"](surf, edition)
    # Reverter apenas os bytes do #404. Inicializar a partir do #402
    # apagaria toda a camada de Fallarbor e a câmera da balsa.
    buf = bytearray(src)
    for start in range(0, len(src), 4096):
        end = start + 4096
        if old[start:end] == surf[start:end]:
            continue
        for i in range(start, end):
            if old[i] != surf[i]:
                if src[i] != surf[i]:
                    raise ValueError(f"Sobreposição de Surf e Fallarbor em {i:#x}")
                buf[i] = old[i]
    game = Campaign(src)
    for key in (SURF["CITY"], SURF["R129"], SURF["JUNCTION"]):
        lid = game.lids[key]
        offset = SURF["pointer"](src, game.layouts[lid] + 12)
        raw = game.layout(lid)[1]
        assert SURF["pointer"](old, game.layouts[lid] + 12) == offset
        buf[offset : offset + len(raw)] = raw
    # Conservar o terminal, a câmera e a correção na Rota 6, inclusive pier.
    start, pier = SURF["CODE"], 0x4EFF6C
    for lo, hi in [
        (0x4E6D54, 0x4E6D56),
        (0x4E6D60, 0x4E6D62),
        (0x51ED88, 0x51ED8C),
        (pier, 0x4EFF9C),
    ]:
        buf[lo:hi] = src[lo:hi]
    assert start + len(code) <= pier and not any(buf[start:pier])
    buf[start : start + len(code)] = code
    pack_into("<I", buf, 0x4EBF6C, 0x08000001 + start)
    return bytes(buf), Campaign(old)


def build(base, out):
    import migrar
    from aplicar_edicoes import patch

    src = migrar.pair(base)
    with TemporaryDirectory() as tmp:
        folder = Path(tmp)
        before, editor, after = (folder / tag for tag in ("before", "editor", "after"))
        code = assemble(folder)
        migrar.export(before, src)
        migrar.check_archive(before, base / migrar.ARCHIVE.name)
        prepared, original = {}, {}
        for ed in src:
            prepared[ed], original[ed] = prepare(src[ed], ed, code)
        migrar.export(editor, prepared)
        names = set()
        report = ["mapa\tx\ty\tantes\tdepois\n"]
        for k in (SURF["R129"], SURF["JUNCTION"]):
            game = original["Normal"]
            lid = game.lids[k]
            plan = SURF["plan"](game, k)
            assert plan == SURF["plan"](original["Hard"], k)
            rows = [(x, y, new, old) for x, y, old, new in plan]
            COMMON["edit"](editor, lid, game.names[k], rows)
            names.add(f"data/layouts/J{lid}/map.bin")
            report.extend(f"{k[0]}.{k[1]}\t{x}\t{y}\t{v:04X}\t{z:04X}\n" for x, y, v, z in rows)
        final = {ed: patch(data, editor, names) for ed, data in prepared.items()}
        for ed, data in final.items():
            game = Campaign(data)
            for k in (SURF["R129"], SURF["JUNCTION"], SURF["SCENE"], SURF["ELBOW"], SURF["SOUTH"]):
                assert game.map(k) == original[ed].map(k)
                assert game.layout(game.lids[k]) == original[ed].layout(original[ed].lids[k])
            city = game.lids[SURF["CITY"]]
            assert game.layout(city) == Campaign(src[ed]).layout(city)
        migrar.export(after, final)
        if diff := migrar.differences(after, editor):
            raise ValueError(diff)
        migrar.save_pair(out, src, final, migrar.differences(before, after), after)
    (out / "grade.tsv").write_text("".join(report))
    atlas = SURF["atlas"].chart(final["Normal"])
    (out / "atlas.png").write_bytes(atlas)
    manifest = out / "montagem/manifest.json"
    meta = json.loads(manifest.read_bytes())
    meta["atlas_sha256"] = sha256(atlas).hexdigest()
    manifest.write_text(json.dumps(meta, indent=2) + "\n")


if __name__ == "__main__":
    build(*map(Path, sys.argv[1:]))
