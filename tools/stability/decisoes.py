"""Conferir as decisões vigentes diretamente no par Gen 1–4 entregue ao jogador."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
from struct import iter_unpack, unpack_from
import sys

ROOT = Path(__file__).resolve().parents[2]
REGISTRO = Path(__file__).with_name("decisoes.json")
sys.path.insert(0, str(ROOT / "tools/porymap"))
import atlas_journey
from campanha import Campaign


def exigir(ok, motivo):
    if not ok:
        raise ValueError(motivo)


def vigentes(registro, base):
    """Histórico imutável. Aplica só a última revisão explícita de cada assunto."""
    exigir(isinstance(registro, list) and registro, "registro vazio ou inválido")
    exigir(registro[: len(base)] == base, "histórico alterado ou apagado em relação à base")
    atuais = {}
    fontes = set()
    for item in registro:
        exigir(
            set(item) == {"assunto", "revisao", "pedido", "fonte", "teste"},
            "campos incorretos no registro",
        )
        chave, fonte = item["assunto"], item["fonte"]
        anterior = atuais.get(chave, {})
        exigir(re.fullmatch("[a-z0-9-]+", chave) and item["pedido"].strip(), "pedido incompleto")
        exigir(
            type(item["revisao"]) is int and item["revisao"] == anterior.get("revisao", 0) + 1,
            f"{chave} exige a próxima revisão consecutiva",
        )
        exigir(
            re.fullmatch(
                r"https://github\.com/brunotellesbt-sys/AiKalicaAiCrlBR/"
                r"(issues|pull)/[0-9]+#(issuecomment-|discussion_r)[0-9]+",
                fonte,
            )
            and (chave, fonte) not in fontes,
            f"{chave} exige uma fonte específica nova",
        )
        fontes.add((chave, fonte))
        atuais[chave] = item
    for chave, item in atuais.items():
        exigir(
            TESTES.get(item["teste"], (None,))[0] == chave,
            f"{chave} sem teste próprio para o pedido vigente",
        )
    return atuais


class Jogo:
    def __init__(self, rom):
        self.rom = rom
        self.game = Campaign(rom)
        self.chaves = {nome: k for k, nome in self.game.ids.items()}

    def grade(self, k):
        desc, raw, *_ = self.game.layout(self.game.lids[k])
        return list(iter_unpack(f"<{desc['width']}H", raw))

    def saidas(self, k):
        return [
            (c["direction"], c["offset"], self.chaves[c["map"]])
            for c in self.game.map(k)["connections"] or []
        ]

    def ligar(self, a, sentido, offset, b):
        volta = {"right": "left", "up": "down", "down": "up", "dive": "emerge"}[sentido]
        for de, d, deslocamento, para in [(a, sentido, offset, b), (b, volta, -offset, a)]:
            exigir(
                (d, deslocamento, para) in self.saidas(de),
                f"conexão ausente ou deslocada {de} {d} {para}",
            )

    def atlas(self, x, y, largura, altura, cor):
        for zoom in (1, 2):
            pixels = atlas_journey.read(self.rom, zoom)
            for linha in range(y * zoom, (y + altura) * zoom):
                p = (linha * 224 + x) * zoom
                exigir(
                    pixels[p : p + largura * zoom] == bytes([cor]) * largura * zoom,
                    f"Big Map {zoom}× incorreto em ({x},{linha // zoom}) largura {largura}",
                )


def sem_atalho_129(jogo):
    rota = (0, 44)
    exigir(
        not any(d in ("right", "down") for d, _, _ in jogo.saidas(rota)),
        "Rota 129 ainda tem saída a leste ou sul pelo atalho superior",
    )
    for k in [(94, 25), (94, 62)]:
        exigir(all(dest != rota for _, _, dest in jogo.saidas(k)), f"atalho de volta em {k}")
    grade = jogo.grade(rota)
    exigir(
        all(linha[79] == 0x15F9 for linha in grade) and grade[39][40:80] == (0x15F9,) * 40,
        "recife leste ou sul da 129 interrompido",
    )
    exigir(
        all(linha[0] == 0x15F9 for linha in jogo.grade((94, 25))[:16]),
        "abertura residual na junção a leste",
    )
    jogo.ligar(rota, "up", 0, (0, 43))
    jogo.ligar((0, 45), "right", 0, rota)
    jogo.ligar(rota, "dive", 0, (0, 54))
    jogo.atlas(119, 96, 9, 1, 1)
    exigir(
        unpack_from("<HHBB", jogo.rom, 0x4E24C8 + 12 * 44) == (44, 44, 128, 96),
        "cursor da 129 fora da ligação com a 128",
    )


def canal_inferior(jogo):
    jogo.ligar((0, 45), "down", 11, (94, 59))
    for a, deslocamento, b in [
        (59, -1, 49),
        (49, 0, 50),
        (50, 0, 51),
        (51, -10, 27),
        (27, 10, 52),
        (52, -15, 25),
    ]:
        jogo.ligar((94, a), "right", deslocamento, (94, b))
    jogo.ligar((94, 25), "down", 0, (94, 62))
    jogo.ligar((94, 62), "down", 0, (94, 74))
    for n, y, agua in [
        (49, 1, 0x112B),
        (50, 1, 0x112B),
        (51, 1, 0x112B),
        (27, 11, 0x1170),
        (52, 1, 0x1170),
    ]:
        grade = jogo.grade((94, n))
        exigir(
            all(set(grade[i]) == {agua} for i in range(y, y + 6)), f"canal interrompido em 94.{n}"
        )
    exigir(
        jogo.grade((0, 45))[39][27:33] == (0x1170,) * 6
        and all(linha[16:] == (0x1170,) * 16 for linha in jogo.grade((94, 59))[:6]),
        "entrada pela Rota 130 interrompida",
    )
    j = jogo.grade((94, 25))
    exigir(
        len(j) == 29
        and all(j[i][0] == 0x1170 for i in range(16, 22))
        and all(linha[1:7] == (0x1170,) * 6 for linha in j[16:])
        and jogo.grade((94, 62))[0][1:7] == (0x1170,) * 6,
        "curva inferior interrompida",
    )
    jogo.atlas(116, 98, 13, 1, 2)
    jogo.atlas(119, 99, 1, 6, 2)
    jogo.atlas(128, 96, 1, 5, 2)


def acessos_vermilion(jogo):
    cidade = (37, 5)
    jogo.ligar(cidade, "up", 12, (37, 24))
    jogo.ligar((96, 9), "right", 40, cidade)
    jogo.ligar(cidade, "right", 10, (37, 29))
    g = jogo.grade(cidade)
    exigir(
        g[0][12:21] == (0x112B,) * 8 + (0x112C,)
        and jogo.grade((37, 24))[39][:9] == (0x1D9,) * 7 + (0x1D2, 0x112C),
        "travessia da Rota 6 interrompida",
    )
    exigir(
        all(row[51] == 0x112B for row in jogo.grade((96, 9))[56:66])
        and [row[0] for row in jogo.grade((37, 29))[11:14]] == [0x1123, 0x112B, 0x110A],
        "canal de Celadon ou Rota 11 interrompido",
    )
    return g


def mar_vermilion(g, inicio):
    pilha, vistos = [inicio], set()
    while pilha:
        x, y = pilha.pop()
        if (x, y) in vistos or not (0 <= y < len(g) and 0 <= x < len(g[y])):
            continue
        if g[y][x] not in (0x112B, 0x112C, 0x1128, 0x1123, 0x1124, 0x110A):
            continue
        vistos.add((x, y))
        pilha.extend([(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)])
    return vistos


def ponte_vermilion(jogo):
    g = acessos_vermilion(jogo)
    exigir(
        g[33][:20] == (0x1643,) * 20 and g[33][27:] == (0x1643,) * 21,
        "limite de Surf fora da linha dos faróis",
    )
    exigir(
        all(r[:20] + r[27:] == (0x152B,) * 41 for r in g[34:40])
        and all(r[20] == r[26] == 0x152B for r in g[36:40]),
        "água livre ou pedrinhas abaixo dos faróis",
    )
    piso = (0x152C, 0x0702, 0x05C1, 0x0703, 0x152A)
    exigir(
        g[33][22:25] == (0x3308, 0x3309, 0x330A)
        and g[34][22:25] == (0x32EB, 0x32EC, 0x32ED)
        and g[35][22:25] == (0x06D4, 0x06D5, 0x06D6)
        and g[36][21:26] == (0x152C, 0x06DC, 0x06DD, 0x06DE, 0x152A)
        and g[37][21:26] == (0x152C, 0x0302, 0x05C1, 0x0303, 0x152A)
        and g[38][21:26] == g[39][21:26] == piso,
        "ponte de Vermilion incompleta",
    )
    for inicio, chegada in [((0, 21), (16, 32)), ((47, 22), (37, 32))]:
        mar = mar_vermilion(g, inicio)
        exigir(chegada in mar and all(y < 33 for x, y in mar),
               f"acesso lateral ou barreira incorreta em {inicio}")
    exigir(jogo.rom[0x51ED88:0x51ED8C] == bytes.fromhex("6288212a"),
           "Continue de Surf abaixo do cais sem recuperação")


def porto_vermilion(jogo):
    """Apenas para reproduzir a revisão 1 do #404."""
    g = acessos_vermilion(jogo)
    exigir(
        all(g[y][3:45] == (0x112B,) * 42 for y in (37, 38))
        and g[36][22:25] == (0x5C8, 0x5C9, 0x5CA),
        "passagem sob o cais interrompida",
    )
    vistos = mar_vermilion(g, (0, 21))
    exigir({(16, 38), (34, 38), (47, 22)} <= vistos, "sem caminho pelo porto até a Rota 11")


def marcador_114(jogo):
    jogo.ligar((95, 67), "right", 9, (96, 7))
    jogo.ligar((96, 7), "down", 16, (96, 8))
    jogo.atlas(13, 65, 11, 1, 2)
    jogo.atlas(13, 66, 1, 7, 2)
    # A imagem do #405 já tinha a curva correta. Conferir também a chamada
    # e a rotina de projeção, inclusive na validação do player sem emulador.
    exigir(jogo.rom[0x46E010:0x46E014] == bytes.fromhex("83 f0 d6 ff"),
           "Big Map sem projeção da 114 para a 36")
    exigir(
        sha256(jogo.rom[0x4F1FC0:0x4F1FF4]).hexdigest()
        == "74444a1e91c6008506ca77a2275376ae9a40e1973c6ac5fa183679b6e5750f82",
        "projeção da curva de Fallarbor alterada",
    )


def foz_norte(jogo):
    norte, oeste, foz = (92, 2), (95, 67), (96, 7)
    jogo.ligar(norte, "down", -31, foz)
    jogo.ligar(foz, "right", -8, (0, 29))
    jogo.ligar(foz, "down", 16, (96, 8))
    for origem, destino in ((oeste, foz), (foz, oeste)):
        exigir(all(k != destino for _, _, k in jogo.saidas(origem)), "abertura lateral na 36")
    exigir(all(row[7] == 0x15F9 for row in jogo.grade(oeste)[17:25]), "recife da 36 aberto")
    exigir(jogo.grade(norte)[7] == (0x1643,) * 20 + (0x112B,) * 5 + (0x1643,) * 7,
           "entrada fora da faixa indicada no Big Map")
    for row in jogo.grade(foz)[:8]:
        exigir(row[50:57] == (0x15F9,) + (0x1170,) * 5 + (0x15F9,), "canal norte interrompido")
    jogo.atlas(13, 65, 11, 1, 2)
    jogo.atlas(13, 66, 1, 7, 2)
    exigir(jogo.rom[0x46E010:0x46E014] == bytes.fromhex("83 f0 d6 ff")
           and sha256(jogo.rom[0x4F1FC0:0x4F1FF4]).hexdigest()
           == "1e9d3011b7fcfa29d55730ada642832dd41228925ed9ff66c84894c58537f3f6",
           "marcador da 36 fora da entrada norte")


def cais_cinnabar(jogo):
    cais = jogo.grade((37, 8))
    exigir(cais[15][5:12] == (0x32D3,) + (0x32D4,) * 5 + (0x32D5,),
           "passarela de Cinnabar voltou a permitir Surf sob a madeira")
    exigir(all(row[9:11] == (0x32D3, 0x32D5) for row in cais[16:18])
           and cais[18][10] >> 10 == 4, "embarque na ponta do cais indisponível")


def tapetes_blaine(jogo):
    sala, quarto = jogo.grade((96, 114)), jogo.grade((96, 115))
    exigir((sala[8][6], sala[8][8], quarto[6][10], quarto[6][14])
           == (0x3286, 0x3286, 0x3287, 0x3288), "piso de madeira no tapete sob uma planta")
    exigir(sha256(jogo.rom[0x1545D60:0x1545E14]).hexdigest()
           == "bf2ffc4f811c9440f15831cf87189f7bd86ac62a7bc7df33271f2654bca319fe",
           "fundo da cabeceira ou dos vasos divergente")


def fuchsia_seafoam(jogo):
    r19, r20 = (37, 37), (37, 38)
    for coast, sea, dx, x in ((r19, (91, 12), 8, 1), (r20, (91, 53), 41, 17)):
        jogo.ligar(coast, "down", dx, sea)
        for key, ys, first in ((coast, (-1, -2, -3), x + dx), (sea, (0, 1), x)):
            grade = jogo.grade(key)
            for y in ys:
                exigir(grade[y][first:first + 6] == (0x112B,) * 6,
                       f"passagem de Surf bloqueada em {key}, linha {y}")
    jogo.ligar(r19, "right", 39, (91, 41))
    jogo.ligar((91, 35), "right", -19, r19)
    jogo.ligar(r20, "right", -40, r19)
    jogo.ligar((37, 8), "right", 0, r20)
    for key, i, x, y, dest, j in (
        (r19, 0, 4, 15, (76, 46), 0),
        (r20, 0, 60, 8, (35, 83), 3),
        (r20, 1, 72, 14, (35, 83), 4),
    ):
        door = jogo.game.map(key)["warp_events"][i]
        back = jogo.game.map(dest)["warp_events"][j]
        exigir((door["x"], door["y"], jogo.chaves[door["dest_map"]], int(door["dest_warp_id"]))
               == (x, y, dest, j) and jogo.chaves[back["dest_map"]] == key
               and int(back["dest_warp_id"]) == i, f"porta sem retorno em {key}")
    jogo.atlas(68, 58, 1, 4, 2)
    jogo.atlas(69, 60, 26, 1, 2)
    jogo.atlas(52, 61, 16, 1, 2)
    # Em 2× a praia de Seafoam ocupa a metade superior da linha.
    for zoom in (1, 2):
        p = (62 * zoom - 1) * 224 * zoom + 50 * zoom
        exigir(atlas_journey.read(jogo.rom, zoom)[p:p + 2 * zoom] == bytes([2]) * (2 * zoom),
               "canal de Seafoam ausente na base da ilha")
    gps = unpack_from("<I", jogo.rom, 0x4EBD68)[0]
    if gps == 0x0926A2E5:  # A continuação da 85 devolve os demais mapas ao #408.
        gps = unpack_from("<I", jogo.rom, 0x126A304)[0]
    exigir(gps == 0x0926A0A9
           and sha256(jogo.rom[0x126A0A8:0x126A290]).hexdigest()
           == "93113aef237922de4a8939448dae9b6a5a9739bf06b9326bb228f1f8a8fc2817",
           "GPS de Fuchsia e Seafoam divergente")


def mar_85_94(jogo):
    norte, sul = (93, 71), (94, 4)
    jogo.ligar(norte, "down", 19, sul)
    jogo.ligar(sul, "right", 0, (94, 5))
    jogo.ligar(sul, "down", -1, (94, 12))
    jogo.ligar((0, 8), "right", 61, sul)
    a, b = jogo.grade(norte), jogo.grade(sul)
    exigir(len(a) == 56 and len(a[0]) == 28 and len(b) == 8, "trecho incompleto da 85")
    for y, row in enumerate(a[27:] + [b[0]], 27):
        left = max(10, min(19, y - 23)) if y < 56 else 0
        exigir(row[left:left + 8] == (0x15F9,) + (0x1170,) * 6 + (0x15F9,),
               f"canal de Surf ou margem interrompida na linha {y}")
    exigir(all(row == (0x1170,) * 8 for row in b[1:7]), "saída da costa bloqueada")
    exigir(jogo.game.banks[1490, 1] == jogo.game.banks[9, 1] == jogo.game.banks[1525, 1],
           "bancos das flores divergentes")
    def ptr(p):
        return unpack_from("<I", jogo.rom, p)[0] - 0x08000000
    # Uma ligação cadastrada sem a nova faixa física é barrada pelo motor.
    chunks, rows, ids = map(ptr, (0x150060, 0x150140, 0x150148))
    i, n, _ = unpack_from("<HHH", jogo.rom, rows + 16 * 8)
    faixa = unpack_from(f"<{n}H", jogo.rom, ids + i * 2)
    exigir(369 in faixa and unpack_from("<HhhBB", jogo.rom, chunks + 369 * 8)
           == (0x5D47, 1110, 696, 28, 56), "Atlas físico da 85 interrompido")
    for x, y, w, h in [(140, 87, 1, 3), (141, 89, 1, 6), (142, 94, 2, 1)]:
        jogo.atlas(x, y, w, h, 2)
    exigir(ptr(0x4EBD68) == 0x126A2E5 and jogo.rom[0x523484] == 94
           and ptr(0x4E530C + 8) == ptr(0x4E530C + 20), "GPS ou nome da 94 divergente")


def mata_fallarbor(jogo):
    cidade, leste, oeste = (0, 13), (0, 28), (0, 29)
    jogo.ligar(oeste, "right", 0, cidade)
    jogo.ligar(cidade, "right", 0, leste)
    vila, rota = jogo.grade(cidade), jogo.grade(leste)
    exigir(vila[26][:2] == (0x3279, 0x3279)
           and vila[27][:4] == (0x606, 0x607, 0x60E, 0x674),
           "Fallarbor com copa sobre o jogador ou árvore cortada no canto do museu")
    exigir([linha[2] for linha in rota[15:20]] == [0x60E, 0x3606, 0x60E, 0x3606, 0x673]
           and rota[19][:2] == (0x60E, 0x674),
           "árvores cortadas na 113 junto ao ginásio")
    from campanha import pointer

    def beiral(k):
        layout = jogo.game.layouts[jogo.game.lids[k]]
        banco = pointer(jogo.rom, layout + 20)
        p = pointer(jogo.rom, banco + 12) + 16 * (0x39C - 512)
        return jogo.rom[p:p+16]

    exigir(vila[18][12:16] == (0x339C,) * 4 and any(beiral(cidade))
           and beiral(cidade) == beiral(leste), "telhado de Fallarbor diferente na 113")

    # O fundo além das grades é desenhado pelo leitor de faixas da câmera.
    # Conferir a primeira faixa aplicável, inclusive na direção de retorno.
    def conferir(k, pontos):
        inicio = 0x46E960
        layout = 0x08000000 + jogo.game.layouts[jogo.game.lids[k]]
        for pos in range(inicio, inicio + 0x800, 8):
            p, off, tam = unpack_from("<IHH", jogo.rom, pos)
            if not p:
                break
            if p == layout:
                blocos = jogo.rom[inicio + off:inicio + off + tam]
                exigir(tam % 6 == 0 and len(blocos) == tam, "faixa de mata inválida")
                for (x, y), arvore in pontos.items():
                    ref = next((t for a, b, c, d, t in iter_unpack("<4BH", blocos)
                                if a <= x + 7 <= b and c <= y + 7 <= d), None)
                    if ref is not None and ref < 0x8000:
                        idx = (x+7)%2 + 2*((y+7)%2)
                        ref = 0x8000 | unpack_from("<H", jogo.rom, inicio + ref + 2*idx)[0]
                    exigir(ref == (0x8000 | arvore), f"fundo de Fallarbor cortado em {k} ({x},{y})")
                return
        raise ValueError(f"fundo de Fallarbor ausente em {k}")

    curva = {
        (x, y): t for y, linha in enumerate([
            (0x20E, 0x20F, 0x206), (0x279, 0x279, 0x20E), (0x221, 0x222, 0x206),
            (0x23D, 0x22A, 0x20E), (0x245, 0x22A, 0x206), (0x245, 0x22A, 0x20E)
        ], 28) for x, t in enumerate(linha)
    }
    mata = {(20, y): 0x20E if y % 2 else 0x206 for y in range(20, 27)}
    conferir(cidade, curva | mata)
    conferir(oeste, {(x + 40, y): t for (x, y), t in curva.items()})
    solo = {(x, y): (0x273 if y % 2 else 0x26B) + x % 2
            for y in range(20, 27) for x in range(1, 8)}
    conferir(leste, solo | {(0, y): t for (_, y), t in mata.items()})


TESTES = {
    "mata_fallarbor": ("mata-fallarbor", mata_fallarbor),
    "mar_85_94": ("mar-85-94", mar_85_94),
    "fuchsia_seafoam": ("fuchsia-seafoam", fuchsia_seafoam),
    "foz_norte": ("big-map-114", foz_norte),
    "cais_cinnabar": ("cais-cinnabar", cais_cinnabar),
    "tapetes_blaine": ("tapetes-blaine", tapetes_blaine),
    "marcador_114": ("big-map-114", marcador_114),
    "sem_atalho_129": ("atalho-129", sem_atalho_129),
    "canal_inferior": ("canal-90-91", canal_inferior),
    "ponte_vermilion": ("vermilion", ponte_vermilion),
    "porto_vermilion": ("vermilion", porto_vermilion),
}


def validar(pasta, atuais):
    erros = []
    hashes = set()
    somas = (ROOT / "roms/SHA256SUMS").read_text().splitlines()
    for ed in ("Normal", "Hard"):
        nome = f"Pokemon-Journey-Gen1-4-{ed}.gba"
        rom = (pasta / nome).read_bytes()
        digest = sha256(rom).hexdigest()
        print(ed, digest)
        if digest in hashes:
            erros.append("Normal e Hard têm conteúdo idêntico")
        hashes.add(digest)
        if [l for l in somas if l.endswith(nome)] != [f"{digest}  {nome}"]:
            erros.append(f"{ed} diverge de SHA256SUMS")
        jogo = Jogo(rom)
        for chave, item in atuais.items():
            try:
                TESTES[item["teste"]][1](jogo)
                print(f"  OK {chave} r{item['revisao']}")
            except ValueError as e:
                erros.append(f"{ed} · {chave} · {e} · {item['fonte']}")
    if erros:
        raise ValueError("\n".join(erros))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", type=Path, help="registro da base do PR")
    parser.add_argument("--roms", type=Path, default=ROOT / "roms")
    args = parser.parse_args()
    try:
        base = json.loads(args.base.read_text()) if args.base else []
        validar(args.roms, vigentes(json.loads(REGISTRO.read_text()), base))
    except ValueError as e:
        sys.exit(str(e))
