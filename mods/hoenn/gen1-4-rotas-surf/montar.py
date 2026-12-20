"""Numerar as linhas de Surf sobre a Gen 1–4 do #304."""

from collections import Counter
import csv
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from struct import pack, pack_into, unpack_from
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
common = run_path(str(HERE.parent / "gen1-4-sem-bases/montar.py"))
CODE = 0x523200
INDEX = CODE + 128
TEXT = INDEX + 7 * 128
LIMIT = 0x524400
POINTS = 0x4E24C8
COUNT = 1223
BASE = 0x8000000
ALPHABET = {
    " ": 0,
    ".": 0xAD,
    "-": 0xAE,
    "!": 0xAB,
    "?": 0xAC,
    ",": 0xB8,
    "|": 0xFE,
    "¶": 0xFB,
    "↵": 0xFA,
    ":": 0xF0,
    "'": 0xB4,
}
for start, chars in (
    (0xA1, "0123456789"),
    (0xBB, "ABCDEFGHIJKLMNOPQRSTUVWXYZ"),
    (0xD5, "abcdefghijklmnopqrstuvwxyz"),
):
    ALPHABET.update({c: start + i for i, c in enumerate(chars)})


def install(data, edition):
    return common["transform"](data, edition, False, HERE)


def parent(data, edition):
    return common["transform"](data, edition, True, HERE)


def encoded(text):
    return bytes(ALPHABET[c] for c in text) + b"\xff"


def routes():
    result = {}
    with (HERE / "rotas.tsv").open(encoding="utf-8") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            for pair in row["mapas"].split():
                key = tuple(map(int, pair.split(".")))
                if (
                    key in result
                    or len(key) != 2
                    or not (90 <= key[0] <= 96 and 0 <= key[1] < 100)
                ):
                    raise ValueError(pair)
                result[key] = int(row["rota"])
    if set(result.values()) != set(range(26, 97)) or len(result) != 499:
        raise ValueError("Cadastro incompleto")
    return result


def assemble():
    with TemporaryDirectory() as tmp:
        obj = Path(tmp) / "entrada.o"
        out = obj.with_suffix(".bin")
        subprocess.run(
            [
                "arm-none-eabi-as",
                "--defsym",
                f"INDICE={BASE + INDEX}",
                HERE / "entrada.s",
                "-o",
                obj,
            ],
            check=True,
        )
        subprocess.run(
            ["arm-none-eabi-objcopy", "-O", "binary", "-j", ".text", obj, out],
            check=True,
        )
        return out.read_bytes()


def points(data):
    # Os dois níveis de zoom, o cursor, o GPS e a janela de entrada
    # consultam a tabela realocada ao criar a praia de Lavender.
    for site in (0x17AA0C, 0x17ADFC, 0x17AEE8, 0x17AF5C):
        if unpack_from("<I", data, site)[0] != BASE + POINTS:
            raise ValueError(hex(site))
    table = {}
    for addr in range(POINTS, POINTS + 12 * COUNT, 12):
        mid, _, x, y = unpack_from("<HHBB", data, addr)
        table[divmod(mid, 256)] = (addr, x, y)
    if len(table) != COUNT:
        raise ValueError("Pontos repetidos")
    return table


def atlas(data, numbers, game):
    table = points(data)
    selected = numbers.copy()
    # O cursor também considera pontos das antigas rotas retiradas de circulação.
    # Vincular esses pontos à superfície atual mais próxima sem recriar saídas.
    surface = [k for k in numbers if "Dive" not in game.names[k]]
    for key, (_, x, y) in table.items():
        group, num = key
        if not (
            group in (75, 77, 78, 88, 89)
            or group == 76
            and num != 17
            or group == 85
            and game.names[key].endswith("Approach")
        ):
            continue
        if game.map(key)["connections"] or key in ((78, 4), (78, 5)):
            continue
        closest = min(
            surface,
            key=lambda k: (
                (table[k][1] - x) ** 2 + (table[k][2] - y) ** 2,
                table[k][0],
            ),
        )
        selected[key] = numbers[closest]
    return selected


def patch(data, game, code):
    numbers = routes()
    rom = bytearray(data)
    if (
        len(code) > INDEX - CODE
        or any(rom[CODE:LIMIT])
        or data[0x1A6FAE:0x1A6FB2] != bytes.fromhex("e8f769fd")
    ):
        raise ValueError("Reserva ou chamada do aviso divergente")
    rom[CODE : CODE + len(code)] = code
    rom[0x1A6FAE:0x1A6FB2] = common["call"](CODE, 0x1A6FAE)
    for (g, n), number in numbers.items():
        rom[INDEX + (g - 90) * 128 + n] = number

    at = TEXT
    texts = {}

    def write(text):
        nonlocal at
        if text not in texts:
            new = encoded(text)
            if at + len(new) > LIMIT:
                raise ValueError("Sem espaço para as falas")
            texts[text] = at + BASE
            rom[at : at + len(new)] = new
            at += len(new)
        return texts[text]

    table = points(data)
    selected = atlas(data, numbers, game)
    for key, number in sorted(selected.items()):
        pack_into("<I", rom, table[key][0] + 8, write(f"ROUTE {number}"))

    def replace(pos, old, new):
        orig, changed = encoded(old), encoded(new)
        if data[pos : pos + len(orig)] != orig or len(changed) > len(orig):
            raise ValueError((hex(pos), old, len(orig), len(changed)))
        rom[pos : pos + len(orig)] = changed.ljust(len(orig), b"\xff")

    # Textos individuais têm espaço para a indicação no próprio registro.
    replace(
        0x4E67A8,
        "PORTO DE CELADON|Sul e leste para VERMILION.",
        "PORTO DE CELADON|ROTA 26 para VERMILION.",
    )
    replace(
        0x4E65E8,
        "Depois das ilhas siga|para leste.",
        "ROTA 26. Vire a leste|nas ilhas.",
    )
    replace(0x4E66E0, "VERMILION fica a leste.", "ROTA 26 a VERMILION.")
    replace(
        0x4E674C,
        "Siga ao norte para|chegar a CELADON.",
        "A ROTA 26 leva ao|porto de CELADON.",
    )
    replace(
        0x3EC0F8,
        "We repair ships at this yard.|The open sea leads to the islands|and the HOENN coast!",
        "We repair ships here.|Take ROUTE 28 to ONE ISLAND¶or ROUTE 29 south from here.",
    )
    replace(
        0x3E1DD3,
        "The GYM LEADER is busy|helping fight TEAM AQUA!¶Surf south from CINNABAR.|Clear the western river and¶RUSTBORO-DEWFORD sea route!",
        "The GYM LEADER is busy|helping fight TEAM AQUA!¶Surf south from CINNABAR.|Clear ROUTES 36, 37 and 38¶on the way to DEWFORD!",
    )
    replace(
        0x3F1BF6,
        "EREN: Three seals, then the|giant holding them together.¶Meet me inside TITAN CAVE.|Its entrance is off the coast↵of THREE ISLAND.",
        "EREN: Three seals, then the|giant holding them together.¶Meet me inside TITAN CAVE.|Take ROUTE 56 south of↵THREE ISLAND.",
    )
    # O barco leva ao porto 76.49. A Rota 38 fica no mar, fora do terminal.
    replace(0x451DCD, "PETALBURG COAST", "PETALBURG PORT")

    # O mesmo texto era compartilhado por nadadores em várias rotas.
    # Usar o registro de cada treinador sem alterar o script de batalha.
    totals = Counter()
    for key, number in sorted(numbers.items()):
        for obj in game.map(key)["object_events"]:
            if obj.get("trainer_type") != "TRAINER_TYPE_1":
                continue
            start = int(obj["script"].split("_")[-1], 16) - BASE
            if data[start : start + 3] != b"\x5c\x04\x00":
                continue
            for off, old, updated in [
                (
                    43,
                    "Follow the open channels|between the reefs.",
                    f"On ROUTE {number}, swim|between the reefs.",
                ),
                (
                    43,
                    "The open sea connects our regions.",
                    f"ROUTE {number} links our shores.",
                ),
                (
                    5,
                    "These waters belong to AQUA!|Our reach extends to KANTO!",
                    f"ROUTE {number} belongs to AQUA!|Our reach extends to KANTO!",
                ),
            ]:
                ptr = unpack_from("<I", data, start + off)[0] - BASE
                if data.startswith(encoded(old), ptr):
                    pack_into("<I", rom, start + off, write(updated))
                    totals[old] += 1
    if sorted(totals.values()) != [5, 9, 96]:
        raise ValueError(totals)
    return bytes(rom)


def enable_names(folder, game):
    """Gravar nos mapas da tabela a opção de exibição lida do Porymap."""
    from testar import execute

    cfg = folder / "porymap.user.cfg"
    original = cfg.read_bytes()
    js = folder / "aviso.js"
    try:
        js.write_bytes((HERE / "aviso.js").read_bytes())
        cfg.write_text(
            "recent_map_or_layout=JourneyCeladonChannel\nuse_encounter_json=1\ncustom_scripts=aviso.js:1\n"
        )
        with TemporaryDirectory() as tmp:
            execute("porymap", Path(tmp), folder, "AVISO_OK true")
            shown = "AVISO_OK true" in (Path(tmp) / "log").read_text()
    finally:
        js.unlink(missing_ok=True)
        cfg.write_bytes(original)
    changes = set()
    for key in routes():
        path = f"data/maps/{game.names[key]}/map.json"
        entry = json.loads((folder / path).read_bytes())
        if entry["show_map_name"]:
            raise ValueError(key)
        entry["show_map_name"] = shown
        (folder / path).write_text(json.dumps(entry, indent=2) + "\n")
        changes.add(path)
    return changes


def build(base, out):
    sys.path[:0] = [str(ROOT / "tools/porymap"), str(ROOT / "tools/hoenn")]
    import migrar
    from aplicar_edicoes import patch as apply_maps
    from campanha import Campaign

    source = migrar.pair(base)
    ref = json.loads((HERE.parent / "gen1-4-encosta/manifest.json").read_bytes())
    for ed, raw in source.items():
        if sha256(raw).hexdigest() != ref[ed]["rom_sha256"]:
            raise ValueError("Usar a Gen 1–4 do PR #304")
    code = assemble()
    with TemporaryDirectory() as tmp:
        editor, final = Path(tmp) / "editor", Path(tmp) / "final"
        migrar.export(editor, source)
        changes = enable_names(editor, Campaign(source["Normal"]))
        result = {}
        for ed, raw in source.items():
            checked = apply_maps(raw, editor, changes)
            result[ed] = patch(checked, Campaign(checked), code)
        migrar.export(final, result)
        if migrar.differences(final, editor):
            raise ValueError("O projeto não coincide com as edições")
        migrar.save_pair(out, source, result, changes, final)


if __name__ == "__main__":
    build(*map(Path, sys.argv[1:]))
