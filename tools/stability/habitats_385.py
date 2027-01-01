"""Cruzar AREA com os dados das duas ROMs e escolher trajetos reproduzíveis no mGBA."""
from collections import Counter, defaultdict
from functools import lru_cache
import json
from pathlib import Path
from runpy import run_path
from struct import Struct
import sys

ROOT = Path(__file__).resolve().parents[2]
HERE = ROOT / "Aqui/estabilidade-b/fechamento-385"
sys.path[:0] = [str(ROOT / path) for path in (
    "tools/porymap", "tools/hoenn", "Aqui/ia5-camaras-e-treino/habitats-234")]
from aquatic_species import aquatic_ids
from campanha import Campaign
from habitats import cells, markers, numbers

NATIVE = run_path(str(ROOT / "mods/hoenn/gen1-4-encontros/montar.py"))
HEADER = Struct("<BBxx20I")  # gWildMonHeaders, quatro horários com cinco métodos
BANDS = ("0-5", "6-11", "12-16")
ROOM = 0x181C
# ID, tipo (0 terra, 1 Surf, -1 controle sem encontros), X, Y, direção de ida.
# Preservar os pontos do #234 onde possível e atravessar o canal vertical de Pallet.
ALERTS = (
    (13, -1, 9, 13, "L"), (19, 0, 2, 7, "L"), (19, 1, 14, 15, "L"),
    (29, 0, 18, 42, "L"), (29, 1, 1, 16, "L"), (30, 0, 4, 6, "L"),
    (30, 1, 7, 40, "L"), (0x2500, 1, 10, 23, "S"), (0x2505, 1, 26, 32, "L"),
    (0x2508, 1, 4, 16, "L"), (0x250D, 1, 12, 11, "L"), (0x251E, 0, 8, 114, "L"),
    (0x251E, 1, 20, 57, "L"), (0x252E, 0, 18, 33, "L"), (0x252E, 1, 30, 6, "L"),
    (0x4C11, 1, 20, 42, "L"), (0x5703, -1, 27, 32, "L"),
)
CAVE = (ROOM, 0, 6, 18, "N")
# Linhas fora da visão de treinadores, da faixa de maré e da borda de Slateport.
EXTRA = ((38, 0, 67, 2, "L"), (9508, 0, 42, 13, "L"),
         (1, 1, 37, 3, "L"), (6190, 0, 5, 3, "L"))
DELTA = {"L": (1, 0), "S": (0, 1), "N": (0, -1), "O": (-1, 0)}


def path(lane):
    mid, _, x, y, key = lane
    dx, dy = DELTA[key]
    start = [*divmod(mid, 256), x, y]
    return [start, [*start[:2], x + dx, y + dy], start]


def headers(raw):
    # Primeiro cabeçalho por ID, como no censo de ecologia. Excluir tabelas sem taxa.
    result = {}
    for group, num, *info in HEADER.iter_unpack(raw[0x1281100:0x1281100 + 55020]):
        if group == 255:
            return result
        active = set()
        for method, ptr in enumerate(info[:5]):
            if ptr:
                if not 0x08000000 <= ptr < 0x08000000 + len(raw):
                    raise ValueError("Ponteiro de encontros inválido")
                if raw[ptr - 0x08000000] or method == 3:
                    active.add(method)
        result.setdefault(256 * group + num, active)
    raise ValueError("Sentinela de gWildMonHeaders ausente")


def survey(raw, *, live=False):
    # Os arquivos históricos mediram (4,5)→(4,6). No emulador o treinador
    # da Lost Cave pode andar até (4,5) e ver o jogador a um passo.
    # A linha 7 tem os mesmos encontros e fica fora do alcance em toda a ronda.
    controls = (*ALERTS, *EXTRA, CAVE)
    if live:
        controls += ((0x240D, 0, 4, 7, "L"),)
    campaign = Campaign(raw)
    catalog = json.loads((ROOT / "tools/hoenn/catalog_metadata.json").read_bytes())["species"]
    aquatic = aquatic_ids(catalog)
    dex = {int(i): row["national_dex"] for i, row in catalog.items()}
    native = headers(raw)
    pools = {(mid, a): set(ids[:n]) for mid, a, n, *ids in
             NATIVE["rows"](raw, NATIVE["POOLS"], NATIVE["POOL"]) if n}
    def owner(mid):
        return NATIVE["owner"](raw, mid)

    @lru_cache(None)
    def phases(mid, method):
        source = owner(mid)
        if method not in native.get(source, ()):
            return {}
        eligible = defaultdict(set)
        for root in pools.get((source, method), ()):
            levels = NATIVE["stages"](raw, root)
            # Mesmo recuo de estágio de validate_atlas_surf_ecology_source.members.
            for phase, stages in enumerate(((0,), (0, 1), (1, 2))):
                for stage in stages:
                    for j in range(stage, -1, -1):
                        ids = levels[j] if method == 0 else levels[j] & aquatic
                        if ids:
                            for sid in ids:
                                eligible[dex[sid]].add(phase)
                            break
        return dict(eligible)

    @lru_cache(None)
    def terrain(mid):
        key = divmod(mid, 256)
        tiles, _ = cells(raw, mid)
        objects = {(e["x"], e["y"]) for e in campaign.map(key)["object_events"]
                   if e["type"] == "object"}
        return {pt: v for pt, v in tiles.items() if not v[0] & 0xC00 and pt not in objects}

    @lru_cache(None)
    def choose(mid, method):
        tiles = terrain(mid)
        trigger = {-1: 0, 0: 1, 1: 3}[method]
        points = {pt for pt, tile in tiles.items() if tile[2] == trigger}
        for lane in controls:
            if lane[:2] == (mid, method):
                if not all(tuple(p[2:]) in points for p in path(lane)):
                    raise ValueError(f"Trajeto alterado {lane}")
                return lane
        if not points:
            return None
        # Evitar bordas, desníveis, quedas e correntes na prova por controle.
        w, h = max(x for x, y in tiles), max(y for x, y in tiles)
        points = {(x, y) for x, y in points if 0 < x < w and 0 < y < h
                  and (method == 0 or tiles[x, y][1] in (16, 21))}
        def score(p):
            x, y = p
            return (sum((x+dx, y+dy) in points for dx, dy in DELTA.values()),
                    tiles[p][0] >> 12 == (1 if method == 1 else 3),
                    -abs(2*x-w)-abs(2*y-h))
        pairs = [(score((x, y)), (mid, method, x, y, k))
                 for x, y in points for k in ("L", "S")
                 if (x+DELTA[k][0], y+DELTA[k][1]) in points]
        return max(pairs)[1] if pairs else None

    fixed, candidates, review = {}, defaultdict(set), []
    records = markers(raw)
    for species, mid, x, y, event in records:
        if event:
            fixed[species] = mid
            continue
        matched = False
        reasons = set()
        # A indicação da entrada da Seafloor Cavern cobre a primeira sala pela porta norte.
        actual = ROOM if mid == ROOM - 1 and species in (152, 153, 154) else mid
        for method in (0, 1, 3):
            bands = phases(actual, method).get(species)
            if not bands:
                continue
            lane = choose(actual, min(method, 1))
            if lane is None:
                tiles = terrain(actual)
                trigger = 1 if method == 0 else 3
                kind = ("terra", "Surf", "", "pesca")[method]
                why = "sem par interior padrão" if any(t[2] == trigger for t in tiles.values()) else "sem gatilho padrão"
                reasons.add(f"{kind} {why}")
                continue
            matched = True
            if method != 3:
                candidates[lane].update((species, b) for b in bands)
        if not matched:
            reason = ", ".join(sorted(reasons)) or "sem combinação comum de cabeçalho e família"
            review.append((species, numbers(mid), campaign.names[divmod(mid, 256)], reason))
    wild = {s for s, _, _, _, f in records if not f}
    needed = set().union(*candidates.values())
    if (len(fixed) != 54 or len(wild) != 438 or wild & fixed.keys()
            or wild | fixed.keys() != set(range(1, 494)) - {489}
            or {s for s, b in needed} != wild):
        raise ValueError(f"Cobertura incompleta {sorted(wild - {s for s, b in needed})}")
    # Um percurso pode comprovar vários registros. Começar pelos doze alertas.
    lanes = list(ALERTS) + [CAVE]
    for lane in lanes:
        mid, method = lane[:2]
        choose(mid, method)
        if method == -1:
            if native.get(owner(mid)) or any(t[2] for t in terrain(mid).values()):
                raise ValueError(f"Controle com encontros {mid}")
        elif not phases(mid, method):
            raise ValueError(f"Trecho sem encontros {mid}")
        needed -= candidates[lane]
    while needed:
        lane = min(candidates, key=lambda k: (-len(candidates[k] & needed), k))
        lanes.append(lane)
        needed -= candidates[lane]

    return dict(lanes=lanes, targets={k: candidates[k] for k in lanes}, fixed=fixed,
                phases=phases, dex=dex, review=sorted(review), owner=owner,
                names=campaign.names, catalog=catalog, markers=records)


def tables(plan, report):
    """Uma prova observada por espécie e fase, sempre ligada ao próprio marcador."""
    proof = {}
    lanes = {lane[:2]: lane for lane in plan["lanes"]}
    for mid, method, phase, freq in report["draws"]:
        lane = lanes[mid, method]
        for sid, count in freq.items():
            n = plan["dex"][int(sid)]
            if phase not in plan["phases"](mid, method).get(n, ()) or count <= 0:
                raise ValueError(("Sorteio incompatível", mid, method, phase, sid))
            if (n, phase) in plan["targets"][lane]:
                proof.setdefault((n, phase), lane)
    required = set().union(*plan["targets"].values())
    if proof.keys() != required:
        raise ValueError(f"Faltam sorteios de espécie e fase {sorted(required - proof.keys())[:10]}")

    def name(n):
        return plan["catalog"][str(n)]["name"].removeprefix("SPECIES_")

    def location(mid):
        return f"{numbers(mid)} {plan['names'][divmod(mid, 256)]}"

    def reference(lane):
        if not lane:
            return "-"
        mid, method, x, y, key = lane
        terrain = ("terra", "Surf")[method]
        return f"{location(mid)} ({x},{y}) {key} {terrain}"

    entries = [("dex", "espécie", "AREA", *BANDS)]
    for n in range(1, 494):
        if n == 489:
            kind = "ovo de Manaphy e Ditto"
        elif n in plan["fixed"]:
            kind = "especial " + location(plan["fixed"][n])
        elif n in (152, 153, 154):
            kind = "24.27 para 24.28 pela porta norte"
        else:
            kind = "encontro comum"
        entries.append((n, name(n), kind, *(reference(proof.get((n, b))) for b in range(3))))
    pending = [("dex", "espécie", "ID", "mapa", "motivo")]
    pending.extend((n, name(n), mid, label, why) for n, mid, label, why in plan["review"])
    return {file: "".join("\t".join(map(str, row)) + "\n" for row in rows)
            for file, rows in (("especies.tsv", entries), ("revisao.tsv", pending))}


def prepare(s, start, surf):
    # Same scripted warp as FireRun, with time for the FRLG cave transition.
    import struct
    ctx = 0x030017D0
    assert s.g.unlocked()
    s.action = "setup"
    group, num, x, y = start
    payload = bytes([0x39, group, num, 255]) + struct.pack("<HH", x, y) + bytes([0x27, 2])
    s.write32(ctx, 0x100)
    for i, value in enumerate(payload):
        s.write8(ctx + 16 + i, value)
    s.write32(ctx + 8, ctx + 16)
    s.write8(ctx - 4, 1)
    s.write8(ctx - 3, 0)
    s.frames(310, 0)
    if not s.g.unlocked():
        s.frames(180, 0)
    if start[:2] == [0, 1]:  # Scott liga ao entrar em Slateport.
        for _ in range(24):
            if s.g.unlocked():
                break
            s.g.press(2, 5, 48)
    s.write16(s.read32(0x030052CC) + 0x2198 + 2 * 0x21, 500)
    return s.verify(start, surf=surf)


def travel(s, lane):
    mid, method, _, _, key = lane
    pos, away, _ = path(lane)
    wet = method == 1
    if mid == ROOM:
        rows = [prepare(s, [24, 27, 10, 2], False)]
        s.move("N")
        s.frames(120, 0)
        rows.append(s.verify([24, 28, 5, 18], surf=False))
        s.move("L")
        rows.append(s.verify(pos, surf=False))
    else:
        rows = [prepare(s, pos, wet)]
    s.move(key)
    rows.append(s.verify(away, surf=wet))
    s.move({"N": "S", "L": "O", "S": "N"}[key])
    rows.append(s.verify(pos, surf=wet))
    if mid == ROOM:
        s.move("O")
        rows.append(s.verify([24, 28, 5, 18], surf=False))
        s.move("S")
        s.frames(120, 0)
        rows.append(s.verify([24, 27, 10, 2], surf=False))
    return rows


def set_phase(s, phase):
    block = s.read32(0x030052CC)
    for bank in (0xB5D, 0x1AB0):
        for i in range(8):
            flag = bank + i
            addr = block + 0x1E30 + flag // 8
            bit = 1 << (flag % 8)
            s.write8(addr, (s.read8(addr) & ~bit) | (bit if i < phase * 3 else 0))


def draws(s, plan):
    """Separar a coleta por chamada nativa da prova de movimento por botões."""
    sys.path.insert(0, str(ROOT / "mods/hoenn/gen1-4-dewford-ivs"))
    from test_services import Services
    native = Services(s.g).native
    block = s.read32(0x030052CC)
    counts = [native(0x0817A0F8, n) for n in range(1, 494)]
    totals = Counter(r[0] for r in plan["markers"])
    if counts != [totals[i] for i in range(1, 494)]:
        raise ValueError(("AREA", sum(counts), sum(totals.values()),
                          [i for i, n in enumerate(counts, 1) if n != totals[i]][:10]))
    s.seed_rng()
    tested = set()
    results = []
    for phase in range(3):
        set_phase(s, phase)
        assert native(0x081799CC) == phase
        for lane in plan["lanes"]:
            mid, method = lane[:2]
            if method < 0:
                continue
            required = {n for n, b in plan["targets"][lane] if b == phase} - tested
            expected = plan["phases"](mid, method)
            group, num = divmod(mid, 256)
            s.write8(block + 4, group)
            s.write8(block + 5, num)
            assert native(0x08171074, mid) == plan["owner"](mid)
            assert native(0x08179D3C, method), (mid, method)
            freq = defaultdict(int)
            # Bond Bridge tem apenas uma posição de Eevee em vinte, com sete evoluções.
            for _ in range(4096):
                sid = native(0x08179A78, 1, method)
                n = plan["dex"][sid]
                if phase not in expected.get(n, ()):
                    raise ValueError((numbers(mid), method, phase, sid, n))
                if not freq[sid]:
                    assert native(0x081755C4, group, num, sid), (mid, sid)
                    if method:
                        assert native(0x081799F4, sid)
                freq[sid] += 1
                if (n, phase) in plan["targets"][lane]:
                    tested.add(n)
                required.discard(n)
                if not required:
                    break
            if required:
                raise ValueError((mid, method, phase, required))
            results.append([mid, method, phase, dict(freq)])
        print("Fase", BANDS[phase], len(tested), "espécies sorteadas", flush=True)
        tested.clear()
    return results, counts


def wild(s, phase):
    """Entrar da 24.27 a pé, sem Repel, até iniciar uma batalha selvagem na 24.28."""
    s.seed_rng()
    set_phase(s, phase)
    start = prepare(s, [24, 27, 10, 2], False)
    s.write16(s.read32(0x030052CC) + 0x2198 + 2 * 0x21, 0)
    s.move("N")
    s.frames(120, 0)
    room = s.verify([24, 28, 5, 18], surf=False)
    route = []
    for _ in range(300):
        if s.read32(0x030067D8) == 0x080853FD:
            break
        if not s.g.unlocked():
            s.frames(60, 0)
            continue
        x, y = s.g.position()
        assert (x, y) in ((5, 18), (6, 18), (6, 17))
        s.move("L" if x == 5 else "N" if y == 18 else "S")
        # A transição para a batalha pode consumir a última tecla sem dar outro passo.
        if s.position() != [24, 28, x, y]:
            route.append(s.position())
        elif s.g.unlocked():
            raise ValueError(("Passo bloqueado", x, y))
    else:
        raise ValueError(("Sem encontro na primeira sala", phase, s.position()))
    s.frames(460, 0)
    species = s.read16(0x020003D4 + 140)  # gBattleMons[1]
    flags = s.read32(0x020000C8)
    if flags & 8 or species not in ((152,), (152, 153), (153, 154))[phase]:
        raise ValueError((phase, species, flags))
    return dict(start=start, room=room, steps=route, species=species, battle_flags=flags)


def run(lib, ed, dest):
    from run import Session
    from tempfile import TemporaryDirectory
    from hashlib import sha256
    rom = ROOT / f"roms/Pokemon-Journey-Gen1-4-{ed}.gba"
    seed = ROOT / f"Aqui/provas-ia2-gen1-4/24-insignias/{ed.lower()}-24-insignias.sav"
    raw = rom.read_bytes()
    plan = survey(raw, live=True)
    out = dest / ed
    report = dict(rom=sha256(raw).hexdigest(), routes=[])
    with TemporaryDirectory() as tmp:
        for mode in ("draws", "travel"):
            s = Session(lib, rom, seed, Path(tmp), out)
            try:
                if mode == "draws":
                    report["draws"], report["area_counts"] = draws(s, plan)
                else:
                    # Mesma partida reproduzível de draws e wild. O treinador da Lost Cave se desloca.
                    s.seed_rng()
                    for lane in plan["lanes"]:
                        report["routes"].append([lane, travel(s, lane)])
            except Exception as exc:
                s.close(mode, repr(exc))
                raise
            report[mode + "_memory"] = s.close(mode)
        report["wild"] = []
        for phase in range(3):
            s = Session(lib, rom, seed, Path(tmp), out)
            try:
                report["wild"].append(wild(s, phase))
            finally:
                s.close(f"cave-{phase}")
        print(ed, len(report["routes"]), "trajetos. Encontros na caverna",
              [r["species"] for r in report["wild"]])
        for file, text in tables(plan, report).items():
            (out / file).write_text(text)
        (out / "habitats.json").write_text(json.dumps(report, separators=(",", ":")) + "\n")


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 4 or sys.argv[2] not in ("Normal", "Hard"):
        raise SystemExit("python3 tools/stability/habitats_385.py mgba.so Normal|Hard pasta")
    run(Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3]))
