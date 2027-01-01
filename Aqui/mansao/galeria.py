"""Pares #319 nas mesmas coordenadas e percurso com as telas do mGBA."""
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
dest = ROOT/"docs/design/mansao"
dest.mkdir(parents=True, exist_ok=True)
for ed in ("Normal", "Hard"):
    with TemporaryDirectory() as temp, ZipFile(HERE/(ed+".zip")) as z:
        folder = Path(temp)
        def path(name):
            return Path(z.extract(name+".png", folder))
        args = [sys.executable, ROOT/"tools/antes_depois.py", dest/(ed+".png")]
        for label in ("ginasio", "entrada", "porto", "familia"):
            args.extend(["--par", path("antes-"+label), path("depois-"+label)])
        subprocess.run(args, check=True)
        subprocess.run([
            sys.executable, ROOT/"tools/antes_depois.py", dest/(ed+"-mart.png"),
            "--par", HERE/(ed+"-7cb5c6d6.png"), path("loja"),
            "--recorte", "72", "43", "152", "84",
        ], check=True)
        for file, names in [
            ("andares", ["hall", "biblioteca", "jantar", "residencia"]),
            ("uso", ["antes-vitoria", "revanche", "loja", "compras", "atras", "embarque"]),
        ]:
            gallery = Image.new("RGB", (965, 325*(len(names)//2)-5), "#16223B")
            for i, tag in enumerate(names):
                with Image.open(path(tag)) as im:
                    assert im.size == (240,160)
                    gallery.paste(im.resize((480,320), Image.Resampling.NEAREST),
                                  (485*(i%2),325*(i//2)))
            gallery.save(dest/(ed+"-"+file+".png"))
