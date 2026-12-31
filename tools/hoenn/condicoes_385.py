"""Condições de evolução da Gen 1–4. IDs nacionais e parâmetros da ROM."""
from typing import NamedTuple


class Case(NamedTuple):
    source: int
    target: int
    level: int = 10
    move: int = 0
    friendship: int | None = None
    hour: int = 0
    held: int = 0
    beauty: int | None = None
    gender: int | None = None
    stat: str = ""
    digit: int | None = None
    stone: int = 0


# Cada par usa a mesma espécie, o mesmo nível e o mesmo golpe de controle.
MOVES = {
    "lickitung": (108, 463, 205),
    "tangela": (114, 465, 246),
    "aipom": (190, 424, 458),
    "yanma": (193, 469, 246),
    "piloswine": (221, 473, 246),
    "bonsly": (438, 185, 102),
    "mime-jr": (439, 122, 102),
}
FRIENDS = {
    "golbat": (42, 169), "chansey": (113, 242), "pichu": (172, 25),
    "cleffa": (173, 35), "igglybuff": (174, 39), "togepi": (175, 176),
    "azurill": (298, 183), "buneary": (427, 428), "munchlax": (446, 143),
}
TIMED_FRIENDS = {"budew": (406, 315, 12), "riolu": (447, 448, 12), "chingling": (433, 358, 23)}
TIMED_ITEMS = {"happiny": (440, 113, 237, 12), "gligar": (207, 472, 493, 23), "sneasel": (215, 461, 492, 23)}
CASES = {}
for name, (source, target, move) in MOVES.items():
    CASES[name] = Case(source, target, move=move)
    CASES[name + "-sem-golpe"] = Case(source, source, move=33)

CASES.update({
    "pichu-159": Case(172, 172, friendship=155),
    "pichu-160": Case(172, 25, friendship=156),
    "feebas-169": Case(349, 349, beauty=169),
    "feebas-170": Case(349, 350, beauty=170),
    # Nesta ROM, o método 10 exige < 5 e o método 8 exige > 4.
    "wurmple-0": Case(265, 268, 6, digit=0),
    "wurmple-4": Case(265, 268, 6, digit=4),
    "wurmple-5": Case(265, 266, 6, digit=5),
    "wurmple-9": Case(265, 266, 6, digit=9),
    "tyrogue-ataque": Case(236, 106, 19, stat=">"),
    "tyrogue-defesa": Case(236, 107, 19, stat="<"),
    "tyrogue-igual": Case(236, 237, 19, stat="="),
    "burmy-macho": Case(412, 414, 19, gender=0),
    "burmy-femea": Case(412, 413, 19, gender=254),
    "combee-macho": Case(415, 415, 20, gender=0),
    "combee-femea": Case(415, 416, 20, gender=254),
})
for name, (source, target) in FRIENDS.items():
    CASES[name] = Case(source, target, friendship=160)
    CASES[name + "-baixa"] = Case(source, source, friendship=100)

for hour, period in [(12, "dia"), (23, "noite")]:
    CASES["eevee-" + period] = Case(133, 196 if hour == 12 else 197, friendship=160, hour=hour)
    CASES["eevee-baixa-" + period] = Case(133, 133, friendship=100, hour=hour)
    for name, (source, target, allowed) in TIMED_FRIENDS.items():
        CASES[name + "-" + period] = Case(source, target if hour == allowed else source, friendship=160, hour=hour)
        if hour == allowed:
            CASES[name + "-baixa"] = Case(source, source, friendship=100, hour=hour)
    for name, (source, target, held, allowed) in TIMED_ITEMS.items():
        CASES[name + "-" + period] = Case(source, target if hour == allowed else source, held=held, hour=hour)
        if hour == allowed:
            CASES[name + "-sem-item"] = Case(source, source, hour=hour)

for gender, label in [(0, "macho"), (254, "femea")]:
    CASES["kirlia-" + label] = Case(281, 475 if gender == 0 else 281, 20, gender=gender, stone=220)
    CASES["snorunt-" + label] = Case(361, 478 if gender == 254 else 361, 20, gender=gender, stone=220)
