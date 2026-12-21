"""Camada B2 sobre o par Gen 1–4 integrado do #348."""
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from struct import pack, unpack_from
from subprocess import run, check_output
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT / "tools" / d) for d in ("porymap", "hoenn")]
from aplicar_edicoes import patch_events
from campanha import Campaign, pointer
from build_gen1_4_good_rod import EventScripts, RESULT, address, half
from build_gen1_4_third_rival import SITES, GCC_FLAGS
from build_gen1_4_third_rival_gates import GYMS, thumb_bl

common = run_path(str(HERE.parent / "gen1-4-sem-bases/montar.py"))
encode = run_path(str(HERE.parent / "gen1-4-dialogos-ingles/montar.py"))["encode"]
BASE = HERE.parent / "gen1-4-circuit-acabamento/manifest.json"
CODE, SCRIPTS, TABLES, LIMIT = 0x10A4380, 0x10A5000, 0x10A6800, 0x10A8000
STOPS = ((0x252C, 53, 5), (0x000D, 12, 8), (0x2512, 13, 12), (0x2504, 16, 7))
GUIDE = 0x3E178D
CITIES = sorted({gym[3] for gym in GYMS} | {m for m, _, _ in STOPS})
HINTS = {
    25: "EREN wants a battle!|Head to ROUTE 4 in KANTO.",
    26: "EREN is training near|MT. CHIMNEY.¶Meet him on ROUTE 112|in HOENN for a battle.",
    27: "EREN is on CYCLING ROAD!|Battle him on ROUTE 17¶in KANTO.",
    28: "EREN wants one last duel.|Try the west side of¶ROUTE 123 in HOENN.",
    29: "LUFFY wants a battle!|Head to ROUTE 106¶by DEWFORD TOWN.",
    30: "LUFFY is back in KANTO.|Battle him on ROUTE 13.",
    31: "LUFFY is waiting on deck.|Sail to the ABANDONED SHIP¶on ROUTE 108 in HOENN.",
    32: "LUFFY wants one last duel.|Try WATER PATH on¶RUNE ISLE.",
    33: "Your rival wants a battle!|Go to CIRCUIT TOWN,¶just east of BILL's house.",
    34: "Battle your rival in|FALLARBOR TOWN, between¶the BATTLE TENT and the|POKEMON CENTER.",
    35: "Your rival is training on|RUNE ISLE. Battle them¶east of the POKEMON CENTER.",
    36: "Your rival wants a rematch|in LAVENDER TOWN.¶Look just west of the|POKEMON TOWER.",
    37: "MAUVILLE's BIKE SHOP is|holding a challenge.¶Beat six cyclists and|then the shopkeeper!",
    38: "CERULEAN's BIKE SHOP is|holding a challenge.¶Beat six cyclists and|then the shopkeeper!",
    39: "EREN needs your help!|In HOENN, take the side¶passage on VICTORY ROAD|1F to WISHSTAR CHAMBER.",
    40: "Help EREN in TITAN CAVE|off the coast of KIN ISLE.¶Find REGIROCK in the|northwest chamber.",
    41: "The next seal is in the|east of TITAN CAVE.¶Find REGICE off the coast|of KIN ISLE.",
    42: "REGISTEEL guards the seal|in the northeast of¶TITAN CAVE off KIN ISLE.",
    43: "The seals are weakening!|Find REGIGIGAS in¶TITAN CAVE off KIN ISLE.",
    44: "Help EREN track the voices|in the south of TITAN CAVE¶off KIN ISLE.",
    45: "The giant is stirring!|Look for REGIGIGAS in¶TITAN CAVE off KIN ISLE.",
    46: "Stop the tremors! Find|GROUDON near REGIGIGAS¶in TITAN CAVE off KIN ISLE.",
    47: "The BADGE QUALIFIER is on!|Win it at the BATTLE¶FRONTIER, west of the|reception desk.",
    48: "A rival wants a rematch.|Go to PALLET TOWN,¶on the shore just east of|the terminal.",
    49: "A rival is training on|ROUTE 107. Battle them¶by the DEWFORD landing.",
    50: "A rival wants a final duel.|Go to ROUTE 19, near the¶FUCHSIA landing.",
    51: "TEAM GALACTIC took over|the ship on ROUTE 108!¶DIVE to ROOM 6. Clear the|guards and find CYRUS.",
    52: "LUFFY needs your help.|Join him in the hall on¶the ship on ROUTE 108.",
    53: "Stop CYRUS in the hall of|the ship on ROUTE 108!",
    54: "GIRATINA broke loose!|Return to the hall on¶the ship on ROUTE 108.",
    55: "Make room in your BAG.|Meet EREN in the hall on¶the ship on ROUTE 108.",
    56: "Make room in your BAG.|Meet LUFFY in the hall on¶the ship on ROUTE 108.",
    57: "Make room in your BAG.|See CYRUS aboard the ship¶on ROUTE 108.",
    58: "A patient in SOOTOPOLIS|needs help. Visit the¶POKEMON CENTER and check|the right end of the desk.",
    59: "PORYGON needs you. Go to|the south hall inside¶CREATION CAVE.",
    60: "Help PORYGON in the south|hall of CREATION CAVE.",
    61: "Look for ARCEUS in the|south of CREATION CAVE.¶PORYGON is waiting.",
    62: "Stay with PORYGON in the|south of CREATION CAVE.",
    63: "Help PORYGON restart the|SOOTOPOLIS POKEMON CENTER.¶Use the middle console.",
    64: "PORYGON needs the left|console at the SOOTOPOLIS¶POKEMON CENTER.",
    65: "Use the right console at|the SOOTOPOLIS POKEMON¶CENTER to help PORYGON.",
    66: "TEAM GALACTIC is scouting|DIGLETT's CAVE in KANTO!¶Enter from ROUTE 11 and|beat both scouts.",
}


def install(data, edition):
    return common["transform"](data, edition, False, HERE)


def parent(data, edition):
    return common["transform"](data, edition, True, HERE)


def compile_code():
    with TemporaryDirectory() as tmp:
        elf, binary = Path(tmp)/"eventos.elf", Path(tmp)/"eventos.bin"
        (Path(tmp)/"maps.inc").write_text(",".join(map(str, CITIES)))
        run(["arm-none-eabi-gcc", *GCC_FLAGS, "-Os", "-I", tmp, "-Wl,--build-id=none",
             "-Wl,-e,pending", f"-Wl,-Ttext={0x08000000 + CODE:#x}",
             HERE/"eventos.c", "-o", elf], check=True)
        run(["arm-none-eabi-objcopy", "-O", "binary", "-j", ".text", "-j", ".rodata",
             elf, binary], check=True)
        symbols = {}
        for line in check_output(["arm-none-eabi-nm", elf], text=True).splitlines():
            value, kind, name = line.split()
            if kind == "T":
                symbols[name] = int(value, 16) - 0x08000000
        return binary.read_bytes(), symbols


def scripts(symbols, locals_):
    s = EventScripts(SCRIPTS)
    s.label("guide")
    s.raw("6a 5a")
    s.jump("23", symbols["explain"] | 1)
    for n in HINTS:
        s.eq(RESULT, n, f"hint{n}")
    s.jump("05", GUIDE + 5)  # Retomar a tabela regional de 1 a 24.
    for n, text in HINTS.items():
        s.label(f"hint{n}")
        s.message(f"text{n}")
        s.raw("6c 02")
        s.label(f"text{n}")
        s.raw(encode(text) + b"\xff")
    for i, local in enumerate(locals_):
        s.label(f"meet{i}")
        s.raw("6a 5a")
        s.jump("23", 0x4eb6e9)  # Aqui e agora?
        s.eq(RESULT, 0, "end")
        s.jump("23", 0x4e813d)  # Nome e equipe do rival que sobrou.
        s.eq(RESULT, 5, "end")
        s.eq(RESULT, 4, "end")
        s.message("challenge")
        s.jump("23", 0x4e828d)
        s.eq(RESULT, 0, "lost")
        s.raw("27")
        s.eq(RESULT, 5, "lost")
        s.message("won")
        s.raw(b"\x53" + half(local))
        s.jump("23", symbols["afterWin"] | 1)
        s.jump("05", "end")
    s.label("lost")
    s.message("retry")
    s.label("end")
    s.raw("11 ff a8 b4 03 02 6c 02")
    s.label("challenge")
    s.raw("fd 02 fe")
    s.raw(encode("Time for our battle!") + b"\xff")
    s.text("won", "You got me this time!\nSee you on the road!")
    s.text("retry", "Get your team ready.\nI will wait right here.")
    s.label("redraw")
    s.jump("23", symbols["redraw"] | 1)
    s.raw("02")
    s.resolve()
    return s


def edit_objects(data, buf):
    game = Campaign(data)
    key = lambda m: divmod(m, 256)

    def events(m):
        return pointer(data, game.headers[key(m)] + 4)

    def records(m):
        e = events(m)
        p = pointer(data, e+4)
        return [bytearray(data[j:j+24]) for j in range(p, p+24*data[e], 24)]

    old = [site[1] for site in SITES]
    tables = {m: records(m) for m in sorted(set(CITIES) | set(old))}
    model, = (obj for obj in tables[GYMS[0][3]] if obj[16:20] == address(GUIDE))
    actors = []
    for m in old:
        actor = tables[m].pop()
        if actor[1:3] != half(0x3efd):
            raise ValueError(f"Rival ausente em {m:#x}")
        actors.append(actor)
    positions = {}

    def add(m, obj, x, y):
        a = obj.copy()
        a[0] = len(tables[m]) + 1
        if a[0] > 64 or any(b[0] == a[0] for b in tables[m]):
            raise ValueError(f"ID de objeto indisponível em {m:#x}")
        a[4:9] = bytes(5)
        positions[m, len(tables[m])] = (x, y)
        tables[m].append(a)
        return a[0]

    for _, _, inside, m, _, _, xy in GYMS:
        dest = game.map(key(inside))["id"]
        if not any((w["x"], w["y"]) == xy and w["dest_map"] == dest
                   for w in game.map(key(m))["warp_events"]):
            raise ValueError(f"Conferir porta de {m:#x}")
        if not any(obj[16:20] == address(GUIDE) for obj in tables[m]):
            add(m, model, *xy)
    locals_ = [add(m, a, x, y) for (m, x, y), a in zip(STOPS, actors, strict=True)]
    # Porymap importa coordenadas. Redimensionar primeiro as tabelas que cresceram.
    cursor = TABLES
    for m, objects in tables.items():
        if records(m) == objects:
            continue
        e = events(m)
        p = pointer(data, e+4)
        if len(objects) > data[e]:
            p = cursor
            cursor += len(objects)*24
            if cursor > LIMIT:
                raise ValueError("Limite da reserva para NPCs")
            buf[e+4:e+8] = address(p)
        else:
            buf[p:p+24*data[e]] = bytes(24*data[e])
        buf[e] = len(objects)
        buf[p:p+24*len(objects)] = b"".join(objects)
    project = Campaign(bytes(buf))
    for m in sorted({m for m, _ in positions}):
        saved = project.map(key(m))
        for i, obj in enumerate(saved["object_events"]):
            if (m, i) in positions:
                obj["x"], obj["y"] = positions[m, i]
        patch_events(buf, project, key(m), saved)
    return locals_, [unpack_from("<I", obj, 16)[0] - 0x08000000 for obj in actors]


def prepare(data, ed, compiled):
    if sha256(data).hexdigest() != json.loads(BASE.read_bytes())[ed]["rom_sha256"]:
        raise ValueError(f"Conferir base {ed}")
    if any(data[CODE:LIMIT]):
        raise ValueError("Reserva tileset_anims_space_10 ocupada")
    buf = bytearray(data)

    def write(p, before, after):
        if len(before) != len(after) or buf[p:p+len(before)] != before:
            raise ValueError(f"Conferir {p:#x}, encontrado {buf[p:p+len(before)].hex()}")
        buf[p:p+len(after)] = after

    code, symbols = compiled
    locals_, entries = edit_objects(data, buf)
    s = scripts(symbols, locals_)
    game = Campaign(data)
    for m in CITIES:
        h = game.headers[divmod(m, 256)]
        p = end = pointer(data, h+8)
        while data[end]:
            end += 5
        if 7 in data[p:end:5]:
            if m != 0x250a or pointer(data, end-4) != 0x4ef59e:
                raise ValueError("Conferir o script de retorno")
            continue  # Saffron já recria os objetos na camada da Silph.
        write(h+8, address(p), address(SCRIPTS + len(s.data)))
        s.raw(data[p:end] + b"\x07" + address(s.labels["redraw"]) + b"\0")
    if CODE+len(code) > SCRIPTS or SCRIPTS+len(s.data) > TABLES:
        raise ValueError("Limite das rotinas de evento")
    write(CODE, bytes(len(code)), code)
    write(SCRIPTS, bytes(len(s.data)), s.data)
    write(GUIDE, bytes.fromhex("6a5a257202"), b"\x05"+address(SCRIPTS))
    write(0x4eb02c, address(0x4eb710), address(SCRIPTS))
    write(0x4eb034, address(0x4eb661), address(symbols["pending"] | 1))
    for site, name in ((0x4eb660, "storyCount"), (0x4eb668, "resume"), (0x4eb6b4, "hidden")):
        write(site, data[site:site+8], bytes.fromhex("004b1847")+address(symbols[name] | 1))
    for site in (0x1728b0, 0x172b18, 0x172b54, 0x172c80, 0x172cdc):
        write(site, thumb_bl(site, 0x175460), thumb_bl(site, 0x4eb660))
    # Incluir quem já tinha as oito de Hoenn quando o resgate foi criado.
    write(0x172a2a, bytes.fromhex("00d0"), bytes.fromhex("00d2"))
    write(0x47ac08, thumb_bl(0x47ac08, 0x47ac70), thumb_bl(0x47ac08, 0x4eb668))
    write(0x4eb146, bytes.fromhex("10d9"), bytes.fromhex("c046"))
    # Uma bateria antiga com a Galactic encerrada ainda pode recuperar visitas.
    write(0x174096, bytes.fromhex("edd8"), bytes.fromhex("c046"))
    # Reabrir só as etapas faltantes em saves anteriores ao capítulo Titan.
    # As próprias transições continuam testando resgate e progresso do capítulo.
    for site in (0x3f1545, 0x3f15aa):
        write(site, bytes.fromhex("21fe4007000604"), b"\x05"+address(site+11)+bytes(2))
    # Atualizar o seletor de presença, o resultado, o nome e o início do duelo.
    old = [site[1] for site in SITES]
    new = [m for m, _, _ in STOPS]
    write(0x4eb708, half(*old), half(*new))
    for site in (0x4e8028, 0x4e8150, 0x4e82a0):
        write(site, bytes([old[1], 0x2b]), bytes([new[1], 0x2b]))
    for site, sign in ((0x4e80f8, -1), (0x4e8220, 1), (0x4e83d0, 1)):
        def options(maps):
            return pack("<IIi", maps[0], maps[2], sign*maps[3])
        write(site, options(old), options(new))
    for i, entry in enumerate(entries):
        write(entry, b"\x05"+data[entry+1:entry+5], b"\x05"+address(s.labels[f"meet{i}"]))
    # Nos reencontros, manter a fala e saltar a pergunta de adiamento.
    for entry in (0x4edd94, 0x4ede5e, 0x4edf20):
        site = data.index(bytes.fromhex("0f00eedf4e08090568"), entry, entry+54)
        if data[site+20:site+25] != bytes.fromhex("235dd24e08"):
            raise ValueError("Início do reencontro divergente")
        write(site, data[site:site+5], b"\x05"+address(site+20))
    return bytes(buf)


def build(source, output):
    import migrar
    originals = migrar.pair(source)
    compiled = compile_code()
    final = {ed: prepare(data, ed, compiled) for ed, data in originals.items()}
    with TemporaryDirectory() as tmp:
        old, new = Path(tmp) / "base", Path(tmp) / "projeto"
        migrar.export(old, originals)
        migrar.export(new, final)
        changes = migrar.differences(old, new)
        game = Campaign(originals["Normal"])
        touched = set(CITIES) | {site[1] for site in SITES}
        allowed = {f"data/maps/{game.names[divmod(mid, 256)]}/{filename}"
                   for mid in touched for filename in ("map.json", "scripts.inc")}
        if changes - allowed - {"journey/origem.json"}:
            raise ValueError(sorted(changes))
        migrar.save_pair(output, originals, final, changes, new)


if __name__ == "__main__":
    build(*map(Path, sys.argv[1:]))
