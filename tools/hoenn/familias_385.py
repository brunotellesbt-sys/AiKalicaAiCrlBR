"""Cenários do jogador na Gen 1–4. Cada caso usa uma cópia independente do save."""
from condicoes_385 import Case

STONES = {
    "flareon": (211, 136), "vaporeon": (212, 134), "jolteon": (213, 135),
    "leafeon": (214, 470), "glaceon": (215, 471), "sylveon": (218, 700),
    "umbreon": (219, 197), "espeon": (220, 196),
}
CASES = {
    "sirfetchd": Case(979, 865, 27),
    "sylveon": Case(133, 700, stone=218, friendship=0),
    "espeon": Case(133, 196, stone=220, friendship=0, hour=23),
    "umbreon": Case(133, 197, stone=219, friendship=0, hour=12),
    "wyrdeer": Case(234, 899, 20, move=33),
    "annihilape": Case(57, 1370, 34, move=33),
    "ursaluna": Case(217, 901, 39, hour=12),
    "farigiraf": Case(203, 1372, 31, move=33),
    "dudunsparce": Case(206, 1373, 31, move=33),
    "overqwil": Case(998, 904, 27, move=33),
    "sneasler": Case(999, 903, 28, held=492, hour=12),
    "obstagoon": Case(988, 862, 34, hour=23),
    "cursola": Case(986, 864, 37),
    "perrserker": Case(974, 863, 27),
    "mr-rime": Case(981, 866, 41),
    "clodsire": Case(1405, 1371, 19),
    "kleavor": Case(123, 900, stone=795),
    "farfetchd-comum": Case(83, 83, 27),
    "eevee-dia": Case(133, 133, friendship=200, hour=12),
    "eevee-noite": Case(133, 133, friendship=200, hour=23),
    "eevee-charm": Case(133, 133, friendship=200, hour=12, move=204),
    "sneasel-noite": Case(999, 999, 28, held=492, hour=23),
    "linoone-dia": Case(988, 988, 34, hour=12),
    "ursaring-peat": Case(217, 217, 39, stone=797, hour=23),
    "milotic": Case(349, 350, 29, held=234),
    "weavile": Case(215, 461, 28, held=492, hour=23),
    "scizor": Case(123, 212, 29, held=441),
}
for name, (stone, target) in STONES.items():
    if name not in CASES:
        CASES[name] = Case(133, target, stone=stone, friendship=200)
for name in ("sirfetchd", "wyrdeer", "annihilape", "ursaluna", "cursola", "perrserker", "mr-rime", "clodsire"):
    case = CASES[name]
    CASES[name + "-abaixo"] = case._replace(level=case.level-1, target=case.source)

# Com a lista natural de quatro golpes, é preciso escolher o que esquecer pelo menu.
LEARNED = {"wyrdeer": 756, "annihilape": 815, "farigiraf": 814, "overqwil": 767,
           "dudunsparce": 813, "tres-segmentos": 813}
FULL = {name: CASES[name]._replace(move=0) for name in LEARNED if name != "tres-segmentos"}
FULL["tres-segmentos"] = FULL["dudunsparce"]._replace(target=1374)

BASE = {name: CASES[name]._replace(target=CASES[name].source) for name in (
    "sirfetchd", "sylveon", "espeon", "umbreon", "wyrdeer", "annihilape",
    "ursaluna", "dudunsparce", "cursola", "clodsire",
)}
