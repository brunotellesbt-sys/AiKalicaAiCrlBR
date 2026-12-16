"""Validar a evidência em arquivo, sem emulador e sem usar estados instantâneos."""

import json
import struct
import sys
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

import granito
import meteoro
import subsolo
from PIL import Image
from travessia import IDA, VOLTA
from triagem import OUT, ROMS, export, rows, scan
from voltas import MOVES, SEED, Cart

sys.path.insert(0, str(Path("tools/hoenn").resolve()))
from test_lavender_save_migration import latest_save_block


def verify(archive, ed, source):
    data = (ROMS / f"Pokemon-Journey-Gen1-4-{ed}.gba").read_bytes()
    sha = sha256(data).hexdigest()
    cart = Cart(data)
    seed = sha256((SEED / f"{ed.lower()}-24-insignias.sav").read_bytes()).hexdigest()

    def read(path):
        return archive.read(ed + "/" + path)

    def report(path):
        log = json.loads(read(path))
        assert (log["rom"], log["semente"]) == (sha, seed)
        return log

    def picture(path, size=(240, 160)):
        with Image.open(BytesIO(read(path + ".png"))) as im:
            assert im.size == size and im.format == "PNG", path
            im.verify()

    def battery(path, digest, pos):
        b = read(path + ".sav")
        assert len(b) == 131072 and sha256(b).hexdigest() == digest
        x, y, g, n = struct.unpack_from("<hhBB", latest_save_block(b))
        assert [g, n, x, y] == pos, path

    for r in source[0]:
        g, n = int(r["grupo"]), int(r["numero"])
        if (r["id_ia4"] and r["saltos"] != "0") or (g, n) in (
            (24, 2),
            (24, 8),
            (98, 11),
            (98, 14),
        ):
            picture(f"mapas/{g}-{n}", (16 * int(r["largura"]), 16 * int(r["altura"])))
    sample = report("amostra.json")
    assert sample["controle"]["observado"][-2:] == [[25, 9, 4], [25, 9, 4]]
    assert sample["apos_escada"] == [98, 14, 7, 4]
    picture("ponte-bloqueada")
    tested = set()
    local = set()
    bridges = set()
    for row in source[1]:
        if not row["id_ia4"] or row["retorno_estatico"] == "-2":
            continue
        g, n, x, y = [int(row[k]) for k in ("grupo", "numero", "x", "y")]
        tag = f"{g}-{n}_{x}-{y}"
        dx, dy, _ = MOVES[row["sentido"][0].upper()]
        start, end = [x - dx, y - dy], [x + dx, y + dy]
        assert sample["saltos"][tag] == start + end
        tested.add(tag)
        if not row["caminho"]:
            continue
        rec = report(tag + ".json")
        assert rec["ponto"] == tag and rec["edicao"] == ed
        assert rec["origem"][:2] == start and rec["pouso"][:2] == end
        assert rec["inverso_bloqueado"] and rec["volta"] == row["caminho"]
        battery(tag, rec["bateria"], [g, n, *end])
        for label in ("origem", "pouso", "continue", "volta"):
            picture(tag + "-" + label)
        w, h, grid, _ = cart.room((g, n))
        previous = rec["pouso"]
        for letter, obs in zip(row["caminho"], rec["observado"], strict=True):
            dx, dy, _ = MOVES[letter]
            a, b, z, mode = obs
            assert (a, b) == (previous[0] + dx, previous[1] + dy)
            assert 0 <= a < w and 0 <= b < h
            tile = struct.unpack_from("<H", data, grid + 2 * (b * w + a))[0]
            assert not tile & 0xC00
            level = tile >> 12
            assert z == (previous[2] if level == 15 else level)
            assert mode == (8 if level == 1 else 1)
            if level == 15:
                bridges.add(z)
                picture(f"{tag}-ponte-{z}")
            if mode == 8:
                picture(tag + "-surf")
            previous = obs
        assert previous == rec["origem"]
        local.add(tag)
    assert len(tested) == 166 and set(sample["saltos"]) == tested
    assert len(local) == 33 and bridges == {3, 4}

    trip = report("travessia/percurso.json")
    assert trip["inicio"] == trip["continue"] == [0, 8, 18, 42, 5, 1]
    battery("travessia/sul", trip["bateria"], trip["inicio"][:4])
    previous = trip["inicio"]
    for label, script in [("ida", IDA), ("volta", VOLTA)]:
        for j, (segment, plan) in enumerate(zip(trip[label], script, strict=True)):
            action, keys, n, x, y = plan
            assert segment["botoes"] == keys
            picture(f"travessia/{label}-{j:02}-{action}")
            for index, (k, obs) in enumerate(
                zip(keys, segment["observado"], strict=True)
            ):
                if action not in ("porta", "subir", "descer"):
                    dx, dy, _ = MOVES[k]
                    assert obs[:4] == previous[:2] + [
                        previous[2] + dx,
                        previous[3] + dy,
                    ]
                water = action in ("surf", "nadar", "subir", "descer") or (
                    action == "sair" and index == 0
                )
                assert obs[-1] == (8 if water else 1)
                if action == "sair":
                    assert obs[-2:] == ([1, 8] if index == 0 else [3, 1])
                previous = obs
            assert previous[:4] == [0 if n == 8 else 24, n, x, y]
    assert previous == trip["inicio"]

    series = set()
    for name, base, target, count in [
        ("meteoro", meteoro.NORTE, meteoro.SUL, 9),
        ("subsolo", subsolo.START, subsolo.LOWER, 11),
    ]:
        log = report(name + "/percurso.json")
        for stage in ("partida", "retorno"):
            battery(name + "/" + stage, log[stage], base)
            picture(name + "/" + stage)
        if name == "meteoro":
            assert [s[:4] for s in log["escada"]] == [[98, 14, 7, 4], [24, 0, 3, 38]]
            picture("meteoro/entrada-98-14")
            picture("meteoro/volta-98-14")
        assert len(log["circuitos"]) == count
        previous = base
        for i, circuit in enumerate(log["circuitos"]):
            keys = (
                meteoro.circuit(i)
                if name == "meteoro"
                else (subsolo.arrows(i), subsolo.BACK)
            )
            assert list(keys) == circuit["botoes"]
            for label, dest, buttons in (
                ("ida", target, keys[0]),
                ("volta", base, keys[1]),
            ):
                for k, obs in zip(buttons, circuit[label], strict=True):
                    assert obs[-1] == 1
                    if previous[:2] != obs[:2]:
                        assert k in "ns" if name == "meteoro" else obs[:4] == dest
                    else:
                        dx, dy, _ = MOVES["S" if k == "p" else k]
                        if k == "p":
                            x, y = previous[2], previous[3] + 1
                            series.add(f"24-{previous[1]}_{x}-{y}")
                            picture(f"{name}/pouso-{x}-{y}")
                            dy = 2
                        assert obs[2:4] == [previous[2] + dx, previous[3] + dy]
                    previous = obs
                assert previous[:4] == dest
    assert series == {r for r in tested - local if r.startswith(("24-0_", "24-1_"))}
    assert len(series) == 78
    granite = report("granito/percurso.json")["voltas"]
    assert set(granite) == {r for r in tested if r.startswith(("24-7_", "24-9_"))}
    assert len(granite) == 9
    for tag, rec in granite.items():
        g, n = map(int, tag.split("_")[0].split("-"))
        base = "granito/" + tag
        assert rec["origem"][:4] + rec["pouso"][2:4] == [g, n, *sample["saltos"][tag]]
        battery(base, rec["bateria"], rec["pouso"][:4])
        for label in ("origem", "pouso", "continue", "volta"):
            picture(base + "-" + label)
        before = rec["origem"]
        changes = []
        bike = []
        for k, *after in rec["passos"]:
            if before[:2] != after[:2]:
                changes.append(after[:4])
            else:
                dx, dy, _ = MOVES[k]
                dist = (
                    2
                    if n == 7
                    and k == "L"
                    and before[1] == 7
                    and before[2] in (12, 14)
                    and before[3] in (10, 11, 12)
                    else 1
                )
                if before == rec["origem"]:
                    dist = 2
                assert after[2:4] == [before[2] + dx * dist, before[3] + dy * dist]
            if after[-1] == 2 and after[1] == 8:
                bike.append(k)
            before = after
        assert rec["passos"][0][1:] == rec["pouso"] and before == rec["origem"]
        if n == 9:
            assert "".join(bike) == granito.BIKE and changes == [
                [24, 8, 8, 5],
                [24, 9, 12, 3],
            ]
            picture(base + "-piso")
        else:
            assert changes == [dest for keys, dest in granito.LONG] and not bike
    assert len(tested - local - series - set(granite)) == 46
    print(
        ed,
        sha,
        "166 saltos, 33 voltas locais, 78 em circuitos, 9 em Granite Cave, 46 pendentes, 47 saves",
    )

    result = []
    for row in source[1]:
        if not row["id_ia4"]:
            continue
        tag = f"{row['grupo']}-{row['numero']}_{row['x']}-{row['y']}"
        if tag in local:
            status, evidence = "volta no andar", tag + ".json"
        elif tag in series:
            status = "circuito entre entradas"
            evidence = (
                "meteoro" if row["numero"] == "0" else "subsolo"
            ) + "/percurso.json"
        elif tag in granite:
            status, evidence = "volta por outros andares", "granito/percurso.json"
        elif tag in tested:
            status, evidence = "salto confirmado, volta pendente", "amostra.json"
        else:
            assert row["retorno_estatico"] == "-2"
            status, evidence = (
                "lado obstruído ou fora da grade, sem ensaio",
                "saltos.tsv",
            )
        result.append(
            {
                "mapa": row["mapa"],
                "ponto": tag,
                "sentido": row["sentido"],
                "situacao": status,
                "registro": evidence,
            }
        )
    assert len(result) == 264
    return result


def main(folder=None):
    current = rows(OUT / "mapas.tsv"), rows(OUT / "saltos.tsv")
    for ed in ("Normal", "Hard"):
        for src, dst in zip(scan(ed), current, strict=True):
            assert [{k: str(v) for k, v in r.items()} for r in src] == dst
    path = OUT / "provas.zip"
    if folder:
        root = Path(folder)
        path = root / "provas.zip"
        with ZipFile(path, "w", ZIP_DEFLATED, compresslevel=9) as z:
            for ed in ("Normal", "Hard"):
                for f in sorted((root / ed).rglob("*")):
                    if f.is_file():
                        assert (
                            f.suffix in (".sav", ".png", ".json")
                            and "erro" not in f.name
                        ), f
                        z.write(f, f.relative_to(root))
    with ZipFile(path) as archive:
        assert not archive.testzip() and len(archive.namelist()) == len(
            set(archive.namelist())
        )
        result = verify(archive, "Normal", current)
        assert result == verify(archive, "Hard", current)
        if folder:
            export("resultados", result)
        assert rows(OUT / "resultados.tsv") == result
    if folder:
        (OUT / "provas.zip").write_bytes(path.read_bytes())
    print(sha256(path.read_bytes()).hexdigest(), path.name)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Use sem -O")
    main(*sys.argv[1:])
