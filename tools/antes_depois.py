"""Monta os pares de capturas do aviso #319 no formato do PR #317."""
from argparse import ArgumentParser
from pathlib import Path

from PIL import Image


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("saida", type=Path, help="PNG da comparação")
    parser.add_argument("--par", nargs=2, type=Path, metavar=("ANTES", "DEPOIS"),
                        action="append", required=True, help="Repita para acrescentar linhas")
    parser.add_argument("--recorte", nargs=4, type=int, metavar=("X0", "Y0", "X1", "Y1"),
                        help="Cantos em pixels, com limite final exclusivo")
    args = parser.parse_args()
    scale = 6 if args.recorte else 2
    gap = 5
    sheet = None
    for row, pair in enumerate(args.par):
        for col, path in enumerate(pair):
            if path.resolve() == args.saida.resolve():
                parser.error("Escolha uma saída diferente das capturas originais.")
            with Image.open(path) as src:
                if args.recorte:
                    x0, y0, x1, y1 = args.recorte
                    if not (0 <= x0 < x1 <= src.width and 0 <= y0 < y1 <= src.height):
                        parser.error(f"Recorte inválido para {path}.")
                part = src.crop(args.recorte).convert("RGB")
            if sheet is None:
                size = part.size
                w, h = (n * scale for n in size)
                sheet = Image.new("RGB", (w * 2 + gap, (h + gap) * len(args.par) - gap), "#16223B")
            if part.size != size:
                parser.error(f"{path} tem dimensões diferentes. Confira o enquadramento.")
            sheet.paste(part.resize((w, h), Image.Resampling.NEAREST), (col * (w + gap), row * (h + gap)))
    args.saida.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(args.saida, format="PNG")


if __name__ == "__main__":
    main()
