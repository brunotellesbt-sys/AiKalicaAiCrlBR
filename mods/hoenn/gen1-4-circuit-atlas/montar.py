"""Circuit Town em 37.44, 62.0 e 76.48. Camada B2 da dupla Gen 1–4."""

from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from struct import pack, unpack_from
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT / "tools" / d) for d in ("porymap", "hoenn")]
import atlas_journey as atlas

common = run_path(str(HERE.parent / "gen1-4-sem-bases/montar.py"))
encode = run_path(str(HERE.parent / "gen1-4-dialogos-ingles/montar.py"))["encode"]
BASE = HERE.parent / "gen1-4-circuit-town/manifest.json"
CODE, NAME, POINTS = 0x4EC280, 0x451CEF, 0x4E24C8


def install(data, edition):
    return common["transform"](data, edition, False, HERE)


def parent(data, edition):
    return common["transform"](data, edition, True, HERE)


def assemble():
    with TemporaryDirectory() as tmp:
        obj = Path(tmp) / "circuit.o"
        out = obj.with_suffix(".bin")
        subprocess.run(["arm-none-eabi-as", HERE / "circuit.s", "-o", obj], check=True)
        subprocess.run(["arm-none-eabi-objcopy", "-O", "binary", "-j", ".text", obj, out], check=True)
        symbols = subprocess.check_output(["arm-none-eabi-nm", "-g", obj], text=True)
        return out.read_bytes(), {k: CODE + int(pos, 16) for pos, _, k in
                                  (line.split() for line in symbols.splitlines())}


def mark_town(buf, scale):
    pixels = atlas.read(buf, scale)
    # Símbolo azul das vilas. A moldura branca do porto começa em x=86.
    for y in range(4 * scale, 9 * scale):
        for x in range(81 * scale, 86 * scale):
            i = y * 224 * scale + x
            if pixels[i] not in (3, 10):
                raise ValueError("Rever o fim da Rota 25 no Atlas")
            pixels[i] = 9 if 82 <= x // scale <= 84 and 5 <= y // scale <= 7 else 15
    atlas.encode(buf, pixels, scale)


def prepare(data, edition, assembled):
    if sha256(data).hexdigest() != json.loads(BASE.read_bytes())[edition]["rom_sha256"]:
        raise ValueError(f"Base divergente em {edition}")
    buf = bytearray(data)

    def write(offset, expected, replacement):
        end = offset + len(expected)
        if buf[offset:end] != expected or len(expected) != len(replacement):
            raise ValueError(f"Base ou tamanho inesperado em {offset:#x}")
        buf[offset:end] = replacement

    code, symbols = assembled
    if CODE + len(code) > 0x4EC488:
        raise ValueError("A rotina ultrapassa a folga verificada")
    # Verificar também ponteiros desalinhados de scripts no par de entrada.
    index = data.find(b"\x4e\x08", 2)
    while index != -1:
        target = unpack_from("<I", data, index - 2)[0] - 0x08000000
        if CODE <= target < CODE + len(code) or 0x4E5E28 <= target < 0x4E5E34:
            raise ValueError(f"Endereço {target:#x} referenciado por {index-2:#x}")
        index = data.find(b"\x4e\x08", index + 2)
    write(CODE, bytes(len(code)), code)
    call = common["call"]
    # Mesmos destinos e índices das 27 referências nos menus de viagem.
    if data.count(pack("<I", 0x08000000 + NAME)) != 27:
        raise ValueError("Rever os menus da balsa")
    write(NAME, encode("CERULEAN PORT") + b"\xff", encode("CIRCUIT TOWN") + b"\xff\xff")
    write(POINTS + 107 * 12, pack("<HHBBxxI", 0x252C, 125, 83, 6, 0x0841320F),
          pack("<HHBBxxI", 0x252C, 125, 79, 6, 0x0841320F))
    write(POINTS + 1224 * 12, bytes(12), pack("<HHBBxxI", 0x3E00, 125, 83, 6, 0x08000000 + NAME))
    for addr in (0x17AA24, 0x17AEEC, 0x17AF60):
        write(addr, pack("<I", 1224), pack("<I", 1225))
    for site, old in ((0x17AE96, "d35610561b021843"), (0x17AF06, "d35651561b021943")):
        write(site, bytes.fromhex(old), call(symbols["local"], site) + b"\xc0\x46" * 2)
    for site, target, label in ((0x17AF96, 0x51EB80, "gps"), (0x1370EE, 0x149C10, "passo")):
        write(site, call(target, site), call(symbols[label], site))
    write(0x19554E, call(0x1FE074, 0x19554E), call(symbols["salvar"], 0x19554E))
    for scale in (1, 2):
        mark_town(buf, scale)
    return bytes(buf)


def build(source, output):
    import migrar

    originals = migrar.pair(source)
    assembled = assemble()
    final = {ed: prepare(data, ed, assembled) for ed, data in originals.items()}
    with TemporaryDirectory() as tmp:
        old, new = Path(tmp) / "base", Path(tmp) / "projeto"
        migrar.export(old, originals)
        migrar.export(new, final)
        changes = migrar.differences(old, new)
        if changes != {"graphics/journey/atlas1.png"} | atlas.atlas_files(2):
            raise ValueError(f"Conferir diferenças do projeto: {sorted(changes)}")
        migrar.save_pair(output, originals, final, changes, new)
        preview = atlas.chart(final["Normal"])
        (output / "atlas.png").write_bytes(preview)
        manifest = output / "montagem/manifest.json"
        report = json.loads(manifest.read_bytes())
        report["atlas_sha256"] = sha256(preview).hexdigest()
        report["codigo_bytes"] = len(assembled[0])
        manifest.write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    build(*map(Path, sys.argv[1:]))
