"""Nadadores adicionais com eventos, times e flags próprios."""
from collections import Counter, defaultdict
from pathlib import Path
from struct import pack, pack_into, unpack_from, iter_unpack
from subprocess import run
from tempfile import TemporaryDirectory
from campanha import EVENTS
from mapa import pointer
from terreno import grid, scenes, pieces, CHANNEL
from fauna import rules

# Blocos do grupo 25 liberados pela remoção das bases secretas.
ROM = 0x08000000
START, BANK, TABLE, END = 0x11D8400, 0x122A394, 0x11DC000, 0x11DE000
FIRST = 1903
DIRECTIONS = [(0, 1), (0, -1), (-1, 0), (1, 0)]
# Procurar nas duas margens e nas aproximações das ilhas.
TARGETS = {
    (96, 9): [(18, 20), (26, 33), (23, 46), (22, 60)],
    (96, 12): [(64, 8), (54, 20), (43, 30), (44, 43), (32, 51), (25, 63)],
}
NAMES = """Rio Lia Milo Vera Theo Nia Nico Iris Finn Liz Kai Mara Otto Rosa
Luca Eva Jack Tess Davi Ana Hugo Ruby Max Maya Noah Luna Erik Ivy Luis June
Omar Sara Evan Nell Juan Rina Teo Kate Ezra Bia Noel Faye Ian Jade Yuri Mila
Rui Lily Eli Nora Lex Rose Seth Mina Leon Zoe Tom Lucy Gus Elle Ivan Alia Art Cora""".split()


def sites(game):
    # sAtlasBackground contém inclusive mar aberto que só serve de cenário.
    count, _, addr = unpack_from("<III", game.data, 0x1A47D8)
    background = defaultdict(set)
    for mid, y, left, right in iter_unpack("<HBBB", game.data[addr-ROM:addr-ROM+5*count]):
        background[divmod(mid, 256)].update((x, y) for x in range(left, right))
    pool, chosen = [], []
    for k in sorted(scenes(game), key=lambda k: (k not in CHANNEL, k)):
        m = game.map(k)
        events = {(e["x"], e["y"]) for typ in EVENTS for e in m[typ]}
        trainers = sum(e.get("trainer_type") == "TRAINER_TYPE_1" for e in m["object_events"])
        if k not in CHANNEL and (trainers > 1 or not game.names[k].startswith("JourneyAtlas")):
            continue
        cells = grid(game, k)
        water = {p for p, v in cells.items() if v in (0x112B, 0x1170)}
        reach = max(pieces(water - background[k] - events), key=len, default=set())
        if len(reach) < 150:
            continue
        middle = (sum(x for x, y in reach) // len(reach), sum(y for x, y in reach) // len(reach))
        candidates = []
        for x, y in sorted(reach):
            if x < 2 or y < 2 or (x + 2, y + 2) not in cells:
                continue
            for i, (dx, dy) in enumerate(DIRECTIONS):
                if all((x + dx*j - dy*s, y + dy*j + dx*s) in reach
                       for j in range(-1, 5) for s in (-1, 0, 1)):
                    candidates.append((x, y, i))
        for a, b in TARGETS.get(k, [middle]):
            def score(c):
                x, y, i = c
                dx, dy = DIRECTIONS[i]
                return ((x + 2*dx - a)**2 + (y + 2*dy - b)**2, (i + sum(k) + a) % 4)

            valid = [c for c in candidates
                     if all(abs(c[0]-x) + abs(c[1]-y) >= 10 for x, y in events)]
            if not valid:
                continue
            x, y, i = min(valid, key=score)
            if k in CHANNEL:
                chosen.append((k, x, y, i))
                events.add((x, y))
            else:
                owner = rules["owner"](game.data, k[0] * 256 + k[1])
                pool.append((trainers, -len(reach), owner, (k, x, y, i)))
    if len(chosen) != 10:
        raise ValueError(chosen)
    counts = Counter()
    while len(chosen) < len(NAMES):
        # Dar preferência aos trechos vazios e distribuir entre origens.
        row = min(pool, key=lambda r: (r[0], counts[r[2]], r[1], r[3]))
        counts[row[2]] += 1
        pool.remove(row)
        chosen.append(row[3])
    return chosen


def assemble():
    with TemporaryDirectory() as folder:
        run(["arm-none-eabi-as", Path(__file__).with_name("rotinas.s"), "-o", "hook.o"],
            cwd=folder, check=True)
        run(["arm-none-eabi-objcopy", "-O", "binary", "-j", ".text", "hook.o", "hook.bin"],
            cwd=folder, check=True)
        return (Path(folder) / "hook.bin").read_bytes()


def encode(text):
    alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"
    extra = {"é": 0x1B, " ": 0, "!": 0xAB, "?": 0xAC, ".": 0xAD, ",": 0xB8, "\n": 0xFE}
    return bytes(extra[ch] if ch in extra else 0xBB + alphabet.index(ch) for ch in text) + b"\xff"


LINES = [
    ("The current is strong!\nCan you keep up?", "You made it look easy!", "Swim along the reefs\nto find a way through."),
    ("First to the island wins!\nReady?", "You beat me to it!", "Look for wild POKéMON\nin the island grass."),
    ("A battle before high tide?", "That was a tidal wave!", "The tide is turning.\nTime to head back!"),
    ("Race you to that reef!", "You are fast!", "I can see the shore\nfrom here."),
    ("No boats out here.\nJust us and the waves!", "What a splash!", "A good swim clears\nmy head."),
    ("I trained in rough seas.\nWant to see?", "You read every move!", "The calmer the water,\nthe farther I can swim."),
]


def movement(facing):
    # A ordem da busca é S,N,O,L. Os IDs nativos do campo seguem N,S,O,L.
    return (8, 7, 9, 10)[facing]


def install(game, raw, out, chosen, table, *, historical=False):
    if (len(chosen) != 64 or any(raw[START:END]) or len(table) > END-TABLE
            or unpack_from("<I", raw, 0x11214C)[0] != 0x0851926D
            or unpack_from("<I", raw, 0x51EE28)[0] != 0x0954BC01):
        raise ValueError("Banco ou retomada divergente")
    code = assemble()
    out[START:START+len(code)] = code
    out[TABLE:TABLE+len(table)] = table
    pack_into("<I", out, 0x51EE28, ROM + START + 0x61)
    # As duas tabelas de slides sem conteúdo podem compartilhar o mesmo
    # trecho zerado, com espaço para todos os 1967 índices de 144 bytes.
    # Assim o novo banco não invade times, scripts ou dados de dificuldade.
    slides = 0x122B200
    if (BANK != 0x4DBC78 + 141 * FIRST * 52 or any(raw[0x1224794:0x1273810])
            or BANK + len(chosen)*52 > slides or slides + (FIRST + len(chosen))*144 > 0x1273810):
        raise ValueError("Reserva de slides")
    for site, old in [(0x233A2C, 0x1224794), (0x233DAC, 0x1224794),
                      (0x233A38, 0x1230C74), (0x233DC8, 0x1230C74)]:
        if unpack_from("<I", raw, site)[0] != ROM + old:
            raise ValueError(hex(site))
        pack_into("<I", out, site, ROM + slides)
    pack_into("<I", out, 0x11214C, ROM + START + 1)
    # Estas leituras de gTrainers incluem a checagem do ID em linha.
    # O passo entre dificuldades permanece idêntico.
    for site in (0x7D0C, 0x13FB0, 0x17ACC, 0x57DCC, 0x58540, 0x8614C, 0x8708C,
                 0x879C4, 0x87D9C, 0x8CB98, 0xA42C8, 0xB7190, 0xB7C44, 0xBFE88,
                 0x108F40, 0x15AE54, 0x171200, 0x171C64, 0x1732AC, 0x179398,
                 0x179450, 0x19126C, 0x1C9CF8, 0x1CA464, 0x1CB818, 0x1F0448,
                 0x1F0520, 0x1F1E64, 0x20B368):
        if unpack_from("<I", raw, site)[0] != FIRST - 1:
            raise ValueError(hex(site))
        pack_into("<I", out, site, FIRST + len(chosen) - 1)
    # JourneyBeachTrainerFlag foi incorporada em cada um destes pontos.
    # Estender a faixa 1060..10bf até 10ff sem renumerar vitórias.
    for addr in (0xB60A4, 0xB6152, 0xB61A6, 0xB62A4, 0xB7692, 0xB776A, 0xB77EE,
                 0xB785E, 0xB78CE, 0xB7FA6, 0xB8050, 0xB8546, 0xB8624, 0xB877E, 0xB87C4):
        if raw[addr] != 95 or raw[addr+1] not in range(0x28, 0x30):
            raise ValueError(hex(addr))
        out[addr] += len(chosen)
    cursor = START + 0x100

    def append(block):
        nonlocal cursor
        here = cursor
        cursor += (len(block) + 3) & ~3
        if cursor > TABLE:
            raise ValueError("Objetos excederam a reserva")
        out[here:here+len(block)] = block
        return ROM + here

    texts = [[append(encode(s)) for s in triplet] for triplet in LINES]
    groups = defaultdict(list)
    for i, (key, x, y, facing) in enumerate(chosen):
        # Alternar os times dos nadadores do Atlas. Mesmo escalonamento.
        template = 0x4DBC78 + 52 * (FIRST + 1807 + i)
        record = bytearray(raw[template:template+52])
        record[34:46] = encode(NAMES[i]).ljust(12, b"\0")
        out[BANK + 52*i:BANK + 52*(i+1)] = record
        script = bytearray(raw[0x3F50F3:0x3F50F3+50])
        if script[:5] != bytes.fromhex("5c04000f07") or script[42] != 0:
            raise ValueError("Script de nadador divergente")
        pack_into("<H", script, 3, FIRST+i)
        for at, address in zip((5, 9, 43), texts[i % len(texts)]):
            pack_into("<I", script, at, address)
        groups[key].append((270+i%2, x, y, 7 + facing if historical else movement(facing), append(script)))

    for key, rows in groups.items():
        slot = game.headers[key] + 4
        header = bytearray(20)
        if unpack_from("<I", raw, slot)[0]:
            h = pointer(raw, slot)
            header[:] = raw[h:h+20]
        objects = bytearray()
        if header[0]:
            obj = pointer(raw, h + 4)
            objects.extend(raw[obj:obj+24*header[0]])
        used = {e["journey_local_id"] for e in game.map(key)["object_events"]}
        for gfx, x, y, move, script in rows:
            local = min(set(range(1, 255)) - used)
            used.add(local)
            objects.extend(pack("<BHBhhBBBxHHIHxx", local, gfx, 0, x, y, 1, move, 0, 1, 3, script, 0))
        header[0] += len(rows)
        pack_into("<I", header, 4, append(objects))
        pack_into("<I", out, slot, append(header))
