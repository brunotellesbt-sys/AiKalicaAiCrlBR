"""Cruza os pares do #257 com as coordenadas observadas pela IA 4 no #258."""

import csv
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
import sys
from collections import Counter, defaultdict

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SOURCE = HERE.parent / "recuo"
IA4 = ROOT / "Aqui/provas-gen1-4/ia4/desniveis/resultados.tsv"
sys.path.insert(0, str(SOURCE))
from ledges import graph

rom_at_layer = run_path(str(ROOT / "tools/hoenn/gen1_4_downloads.py"))["rom_at_layer"]
M = run_path(str(ROOT / "mods/hoenn/gen1-4-recuo/montar.py"))


def compare():
    assert (
        sha256(IA4.read_bytes()).hexdigest()
        == "e8d33725ab24e5068532b9702b01116c0ec5a2bc13f37f793aa6cefea198e63e"
    )
    sources = defaultdict(dict)
    with IA4.open(encoding="utf-8") as tab:
        for r in csv.DictReader(tab, delimiter="\t"):
            m, xy = r["ponto"].split("_")
            key = m.replace("-", ".")
            pos = tuple(map(int, xy.split("-")))
            assert pos not in sources[key]
            sources[key][pos] = r

    reports = []
    for ed in ("Normal", "Hard"):
        data = rom_at_layer(ROOT, ed, "gen1-4-recuo")
        base = M["parent"](data, ed)
        report = json.loads((SOURCE / f"triagem/{ed}-depois.json").read_text())
        assert json.loads(json.dumps(graph(data))) == report
        before = json.loads((SOURCE / f"triagem/{ed}-antes.json").read_text())
        assert sha256(base).hexdigest() == before["sha256"]
        signals = {k: v for k, v in report["triagem"].items() if v["sentido_unico"]}
        assert len(signals) == 22
        for name, v in signals.items():
            assert v == before["triagem"][name]
            assert name in report["triagem"]
            if name in sources:
                g, n = map(int, name.split("."))

                def blocks(rom):
                    w, h, where = M["terrain"](rom, g, n)
                    return rom[where : where + 2 * w * h]

                assert blocks(base) == blocks(data)
        reports.append(signals)
    assert reports[0] == reports[1]
    out = [
        "mapa\tidentificação_IA4\tpares_locais\tsaltos_na_grade\tmesmo_andar\tcircuito\toutros_andares\tsem_volta_comprovada\tsem_ensaio_IA4"
    ]
    seen = Counter()
    for name, v in reports[0].items():
        rows = sources.get(name, {})
        count = Counter(r["situacao"] for r in rows.values())
        seen.update(count)
        cells = {(x, y) for _, _, group in v["saltos"] for x, y, _ in group}
        if rows:
            assert cells == {
                xy for xy, r in rows.items() if not r["situacao"].endswith("sem ensaio")
            }
        fields = [
            name,
            next((r["mapa"] for r in rows.values()), "—"),
            len(v["sentido_unico"]),
            sum(v["direcoes"].values()),
        ]
        fields.extend(
            count[k]
            for k in (
                "volta no andar",
                "circuito entre entradas",
                "volta por outros andares",
                "salto confirmado, volta pendente",
            )
        )
        fields.append(fields[3] - sum(fields[4:]))
        out.append("\t".join(map(str, fields)))
    assert sum(len(r["sentido_unico"]) for r in reports[0].values()) == 42
    assert len(set(sources) & set(reports[0])) == 8
    assert list(sorted(seen.values())) == [2, 9, 10, 31, 44]
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Executar sem -O")
    report = compare()
    if sys.argv[1:] == ["--gerar"]:
        (HERE / "mapas.tsv").write_text(report)
    else:
        assert report == (HERE / "mapas.tsv").read_text()
    print("Normal e Hard · 22 mapas, 42 pares, 8 mapas em comum com a IA 4")
