"""Ilhotas com encontros e nadadores, a partir da curva de Cinnabar."""
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
import shutil
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(HERE), str(ROOT / "tools/porymap"), str(ROOT / "tools/hoenn")]
common = run_path(str(HERE.parent / "gen1-4-sem-bases/montar.py"))


def install(data, edition):
    return common["transform"](data, edition, False, HERE)


def parent(data, edition):
    return common["transform"](data, edition, True, HERE)


def edit(base, work):
    import migrar
    from terreno import plan
    raw = migrar.pair(base)
    ref = json.loads((HERE.parent / "gen1-4-curva-cinnabar/manifest.json").read_bytes())
    if any(sha256(b).hexdigest() != ref[ed]["rom_sha256"] for ed, b in raw.items()):
        raise ValueError("Usar o par do #335")
    game, _ = migrar.common(raw)
    entries, _ = plan(game)
    before, editor = work / "antes", work / "editor"
    migrar.export(before, raw)
    migrar.check_archive(before, base / migrar.ARCHIVE.name)
    shutil.copytree(before, editor)
    for k, rows in entries.items():
        common["edit"](editor, game.lids[k], game.names[k], rows)
    changes = migrar.differences(before, editor)
    if changes != {f"data/layouts/J{game.lids[k]}/map.bin" for k in entries}:
        raise ValueError(changes)


def build(base, out):
    with TemporaryDirectory() as tmp:
        edit(base, Path(tmp))
        finish(base, Path(tmp), out)


def finish(base, work, out):
    import migrar
    from aplicar_edicoes import patch
    import fauna
    import nadadores
    from terreno import plan

    raw = migrar.pair(base)
    before, editor, after = (work / x for x in ("antes", "editor", "final"))
    game, _ = migrar.common(raw)
    entries, islands = plan(game)
    files = migrar.differences(before, editor)
    chosen = nadadores.sites(game)
    table = run_path(str(HERE.parent / "gen1-4-mar-aberto/montar.py"))["tables"](entries, game)
    final = {}
    for ed, rom in raw.items():
        data = bytearray(patch(rom, editor, files))
        habitats = fauna.fill(rom, data, entries)
        # Recriar a camada publicada byte a byte. A etapa visao-surf corrige os eventos.
        nadadores.install(game, rom, data, chosen, table, historical=True)
        final[ed] = bytes(data)
    migrar.export(after, final)
    delta = migrar.differences(before, after)
    if not files <= delta or any((editor / name).read_bytes() != (after / name).read_bytes()
                                  for name in files):
        raise ValueError("A grade do Porymap diverge das ROMs")
    migrar.save_pair(out, raw, final, delta, after)

    def tag(k):
        return "%d.%d" % k

    sheet = ["mapa\tnome\textremo_oeste\tinterior\tgrama\torigem\tfamilia:porcentagem\tcoordenadas"]
    for k, start, size, points in islands:
        owner, weights = habitats[k]
        sheet.append("\t".join([tag(k), game.names[k], "%d,%d" % start, str(size),
                               str(len(points)), tag(owner),
                               " ".join(f"{r}:{n}" for r, n in weights.items()),
                               " ".join("%d,%d" % p for p in points)]))
    dest = out / "montagem"
    (dest / "ilhas.tsv").write_text("\n".join(sheet) + "\n")
    sheet = ["mapa\tnome\tx\ty\tdirecao\tid\tnadador\tflag\tanteriores"]
    for i, (k, x, y, facing) in enumerate(chosen):
        n = sum(e.get("trainer_type") == "TRAINER_TYPE_1" for e in game.map(k)["object_events"])
        sheet.append("\t".join(map(str, (tag(k), game.names[k], x, y, "SNOL"[facing],
                                       1903+i, nadadores.NAMES[i], hex(0x10C0+i), n))))
    (dest / "nadadores.tsv").write_text("\n".join(sheet) + "\n")


if __name__ == "__main__":
    build(*map(Path, sys.argv[1:]))
