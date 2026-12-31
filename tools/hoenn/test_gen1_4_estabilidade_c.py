"""Audita as provas de campo da IA C sem depender do emulador."""
from hashlib import sha256
import json
from pathlib import Path
from struct import iter_unpack, unpack_from
from unittest import TestCase, main
from zipfile import ZipFile

from gen1_4_downloads import rom_at_layer
from recover_ia6_avatar_saves import PAYLOAD, checksum, sections

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "Aqui/provas-ia2-gen1-4/crise-sootopolis"
PROOF = ROOT / "Aqui/estabilidade-c"
POCKETS = ((0x560, 620), (0x1090, 32), (0x1110, 110), (0x12C8, 80), (0xF10, 96))
CYCLES = (
    ("centro", 0, [3, 1], [7, 5]),
    ("dez", 10, [83, 21], [15, 34]),
    ("pausa", 17, [24, 66], [36, 3]),
    ("dezoito", 18, [83, 21], [15, 34]),
    ("premios", 18, [83, 21], [15, 11]),
)
ORBS = [1, 1, 1, 0, 0, 0]
LEGACY = [0, 0, 0, 1, 1, 1]


def check(ok, message):
    if not ok:
        raise AssertionError(message)


def slots(raw):
    check(len(raw) == 131072, "tamanho da Flash")
    result = []
    for index in range(2):
        offsets = sections(raw, index)
        for sector, addr in offsets.items():
            check(checksum(raw, addr) == unpack_from("<H", raw, addr + 4086)[0],
                  f"checksum do slot {index}, setor {sector}")
        counter = unpack_from("<I", raw, offsets[0] + 4092)[0]
        result.append((counter, b"".join(raw[addr:addr + PAYLOAD] for _, addr in sorted(offsets.items()))))
    backup, active = sorted(result)
    check(active[0] == backup[0] + 1, "sequência da Flash")
    return backup, active


def verify_state(slot, state, n, prizes, *, old=False, phase=0):
    data = slot[1]
    block = data[PAYLOAD:]

    def flag(num):
        return bool(block[0x1E30 + num // 8] & (1 << (num % 8)))

    def var(num):
        return unpack_from("<H", block, 0x2198 + 2 * (num - 0x4000))[0]

    check(list(unpack_from("<hhBB", block)) == state["xy"] + state["mapa"], "posição")
    check(data[30] & 7 == state["texto"] == 2, "texto rápido")
    check(state["portos"] == unpack_from("<H", data, 0x9A)[0], "portos")
    for i, base in enumerate((0xB5D, 0x1AB0, 0x1040)):
        check(state["insignias"][i] == 255 and all(flag(base + j) for j in range(8)), "insígnias")
    check(state["guarda"] and flag(0x500 + 1588) and state["seletiva"] and flag(0x1050), "pré-requisitos")
    wins = [i for i in range(1570, 1588) if flag(0x500 + i)]
    check(wins == state["recrutas"] == list(range(1570, 1570 + n)), "recrutas")
    for key, num in (("protagonista", 0x405F), ("reencontros", 0x407F), ("porygon", 0x4083),
                     ("titas", 0x409B), ("resgate", 0x40E5), ("galactic", 0x40FE), ("viajantes", 0x40FF)):
        check(var(num) == state[key], key)
    # O primeiro Continue migra o layout v11. Os saves seguintes já têm o layout da ROM.
    check(var(0x40DC) == (11 if old else state["geometria"]), "versão do mapa")
    check(state["galactic"] == (7 if any(prizes) else phase), "fase da missão")
    check(block[564] == len(state["equipe"]) == 6, "tamanho da equipe")
    party = block[568:1168]
    check(sha256(party).hexdigest() == state["equipe_sha256"], "dados da equipe")
    for i, mon in enumerate(state["equipe"]):
        check([*unpack_from("<II", party, 100 * i), party[100 * i + 84]] == mon, "membro da equipe")
    key = unpack_from("<H", data, 0xB4)[0]
    pockets = [[[item, qty ^ key] for item, qty in iter_unpack("<HH", block[pos:pos + 4 * size]) if item]
               for pos, size in POCKETS]
    check(pockets == state["bolsos"], "inventário")
    totals = [sum(q for pocket in pockets for item, q in pocket if item == num)
              for num in (401, 402, 403, 792, 794, 793)]
    check(totals == state["premios"] == prizes, "recompensas")


def verify(read, edition, rom_hash):
    def start(source, name, n, prizes):
        with ZipFile(SOURCE / source / f"{edition}.zip") as z:
            raw = z.read(f"A/{name}.sav")
        log = json.loads(read(f"{name}/resultado.json"))
        check(log["edicao"] == edition and log["rom"] == rom_hash, "edição ou ROM incorreta")
        check(log["origem"] == sha256(raw).hexdigest(), "origem do Continue")
        active = slots(raw)[1]
        verify_state(active, log["inicio"], n, prizes, old=True)
        for step in log["etapas"]:
            if "tela" in step:
                picture = read(name + "/" + step["tela"]["arquivo"])
                check(picture.startswith(b"\x89PNG\r\n\x1a\n") and unpack_from(">II", picture, 16) == (240, 160),
                      step["tela"]["arquivo"])
        return log, active

    legacy, _ = start("galactic", "galactic", 18, LEGACY)
    check(legacy["fim"] == legacy["inicio"] and legacy["fim"]["xy"] == [15, 11], "itens antigos após revisita")
    log, prev = start("seletiva", "prisao", 0, [0] * 6)
    fights = [e for e in log["etapas"] if "duelo" in e]
    saves = [e for e in log["etapas"] if "save" in e]
    check([e["treinador"] for e in fights] == [1570, *range(1570, 1588), 1563], "ordem dos duelos")
    check([e["resultado"] for e in fights] == [2] + [1] * 19, "derrota, revanche e vitórias")
    check(len(saves) == len(CYCLES), "cinco reinícios")
    previous_input = 0
    team = [mon[:2] for mon in log["inicio"]["equipe"]]
    for fight in fights:
        i = fight["controle"]["entrada"]
        check(previous_input < i <= len(log["controles"]) and
              log["controles"][i - 2:i] == [[8, 2, 90], [2, 2, 90]], "START e B no campo")
        previous_input = i
        check(fight["ataques"] and fight["adversarios"], fight["duelo"])
        check([mon[:2] for mon in fight["estado_final"]["equipe"]] == team, "troca indevida da equipe")
    last = fights[-1]
    rounds = last["rodadas"]
    check(last["etapas"] == list(range(8)), "ordem das etapas")
    check([r["treinador"] for r in rounds] == [1563, 1565, 1567, None] and
          [r["etapa"] for r in rounds] == list(range(4)) and all(r["resultado"] == 1 for r in rounds),
          "duplas, Cyrus e Giratina")
    check([(r["segundo"], r["parceiro"]) for r in rounds[:2]] == [(1566, 1625), (1564, 1626)] and
          [m["especie"] for m in rounds[-1]["adversarios"]] == [487], "oponentes do desfecho")
    for event, (name, n, loc, xy), total in zip(saves, CYCLES, (1, 11, 18, 19, 20), strict=True):
        check(sum(e["controle"]["entrada"] < event["entrada"] for e in fights) == total,
              f"{name} · duelos entre reinícios")
        raw = read(f"prisao/{name}.sav")
        check(sha256(raw).hexdigest() == event["save"]["save_sha256"], name)
        backup, active = slots(raw)
        check(backup == prev, f"{name} · perda do slot anterior")
        prev = active
        state = event["depois"]
        check(state == event["antes"] and state["mapa"] == loc and state["xy"] == xy, name)
        verify_state(active, state, n, ORBS if name == "premios" else [0] * 6)
        for key in ("protagonista", "portos", "viajantes", "reencontros", "porygon", "titas", "resgate"):
            check(state[key] == log["inicio"][key], f"{name} · {key}")
        items, *others = log["inicio"]["bolsos"]
        new_items = [[401, 1], [402, 1], [403, 1]] if name == "premios" else []
        check(state["bolsos"] == [items + new_items, *others], f"{name} · perda ou troca de itens")
    check(saves[-1]["depois"] == log["fim"], "revisita alterou o progresso")
    screens = {e["tela"]["arquivo"]: e for e in log["etapas"] if "tela" in e}
    for screen in ("faltam-18-fala.png", "falta-1-fala.png", "liberado-fala.png"):
        check(screens[screen]["atores"]["1"] == [15, 10], screen)
    check(screens["retomada.png"]["tela"]["xy"] == [15, 34], "retomada")
    check(set(screens["revisita.png"]["atores"]) == {"255"}, "evento reapareceu")


class StabilityC(TestCase):
    def test_galactic(self):
        for edition in ("Normal", "Hard"):
            with self.subTest(edition=edition), ZipFile(PROOF / f"{edition}.zip") as z:
                data = rom_at_layer(ROOT, edition, "gen1-4-passagem-segura")
                verify(z.read, edition, sha256(data).hexdigest())

    def test_reject_corrupt_save(self):
        with ZipFile(PROOF / "Normal.zip") as z:
            raw = bytearray(z.read("prisao/pausa.sav"))
        for slot in (0, 1):
            with self.subTest(slot=slot):
                damaged = raw.copy()
                damaged[sections(raw, slot)[1] + 568] ^= 1
                with self.assertRaisesRegex(AssertionError, "checksum"):
                    slots(damaged)

    def test_reject_incomplete_run(self):
        with ZipFile(PROOF / "Hard.zip") as z:
            log = json.loads(z.read("prisao/resultado.json"))
            log["etapas"] = [e for e in log["etapas"] if e.get("duelo") != "recruta-1579"]

            def read(path):
                return json.dumps(log) if path == "prisao/resultado.json" else z.read(path)

            with self.assertRaisesRegex(AssertionError, "ordem dos duelos"):
                verify(read, "Hard", log["rom"])


if __name__ == "__main__":
    main()
