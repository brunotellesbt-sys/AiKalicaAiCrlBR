"""Gerar o guia com as chances lidas da especificação e os nomes da ROM."""

import csv
import re
from collections import Counter, defaultdict
from itertools import groupby
from montar import HERE, ROOT, LIMITS, parse, locations, owner


def display(name):
    label = (
        name.removesuffix("_Frlg")
        .replace("Route", "Rota ")
        .replace("_North", " norte")
        .replace("_South", " sul")
    )
    return re.sub(r"(?<=[a-z])(?=[A-Z])", " ", label.replace("_", " · "))


def species(data, n):
    if n in (83, 439):
        return {83: "Farfetch’d", 439: "Mime Jr."}[n]
    a = 0xAAF110 + 260 * n + 44
    raw = data[a : a + 13].split(b"\xff")[0]
    if not raw or not all(187 <= b <= 238 for b in raw):
        raise ValueError((n, raw))
    return "".join(chr(b - 187 + 65) if b <= 212 else chr(b - 213 + 97) for b in raw)


def ranges(keys):
    parts = []
    for _, group in groupby(sorted(keys), lambda x: x // 256):
        for _, run in groupby(enumerate(group), lambda v: v[1] - v[0]):
            values = [x for _, x in run]
            labels = [f"{x//256}.{x%256}" for x in values]
            parts.append(labels[0] + "–" + labels[-1] if len(labels) > 2 else ", ".join(labels))
    return ", ".join(parts) or "—"


def guide(data):
    plan = parse()
    with (HERE / "rotas.tsv").open() as src:
        metadata = {
            int(g) * 256 + int(n): row
            for row in csv.DictReader(src, delimiter="\t")
            for g, n in [row["mapa"].split(".")]
        }
    aliases = defaultdict(list)
    for key in locations():
        target = owner(data, key)
        if key != target and target in plan:
            aliases[target].append(key)
    sections = ["Kanto", "Hoenn", "Sevii", "Portos e costas", "Mar e ilhotas"]
    tables = [defaultdict(list) for _ in sections]
    for mid, row in metadata.items():
        g, n = divmod(mid, 256)
        idx = (
            4
            if g >= 76
            else (
                0
                if g == 37 and 19 <= n <= 44
                else 1 if g == 0 and 16 <= n <= 49 else 2 if g == 37 and 45 <= n <= 61 else 3
            )
        )

        def chances(area):
            return (
                "<br>".join(
                    f"{species(data,root)} {count*5}%"
                    for root, count in Counter(plan[mid].get(area, ())).items()
                )
                or "—"
            )

        label = "**" + display(row["nome"]) + "**<br>" if idx != 4 else ""
        table = (label + row["ambiente"], *(chances(area) for area in LIMITS))
        tables[idx][table].append(mid)
    lines = []
    for i, section in enumerate(sections):
        lines.extend([f"## {section}", ""])
        if i == 4:
            lines.extend(
                [
                    "Os trechos com as mesmas famílias e chances aparecem juntos. A primeira coluna lista os mapas físicos do Atlas que usam essas tabelas. A última identifica as tabelas de origem, inclusive as sem ligação direta com o Atlas.",
                    "",
                ]
            )
        first = "Ambiente e mapas do Atlas" if i == 4 else "Rota ou local"
        lines.extend([f"| {first} | Grama | Surf | Pesca | ID da tabela |", "|---|---|---|---|---|"])
        for (label, *cells), mids in tables[i].items():
            linked = ranges(m for k in mids for m in aliases[k])
            if linked != "—":
                label += "<br>Atlas " + linked
            lines.append("| " + " | ".join([label, *cells, ranges(mids)]) + " |")
        lines.append("")
    return "\n".join(lines)


if __name__ == "__main__":
    path = HERE / "README.md"
    intro = path.read_text().split("## Kanto\n")[0]
    path.write_text(
        intro.rstrip() + "\n\n" + guide((ROOT / "roms/Pokemon-Journey-Gen1-4-Normal.gba").read_bytes())
    )
