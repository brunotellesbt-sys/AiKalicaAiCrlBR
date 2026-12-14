"""Controle do #236 no #240. Na raiz do repo, Python sem -O."""

import argparse
import ctypes
import json
import struct
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

sys.path.insert(0, "Aqui/alerta-visual-234")
from capturar import BASE, FIELD, HERE, Regional, digest

# Criar cópias distintas. A última usa a conclusão de campanha do próprio save.
FIM = "apos-vitoria"
FASES = [
    ("zero", 0, 0, False, False),
    ("seis-mistas", 7, 7, True, True),
    ("cinco-kanto", 0x8F, 0, True, True),
    ("seis-sem-celadon", 0x9F, 0, False, True),
    ("seis-sem-missao", 0x9F, 0, True, False),
    ("seis-sem-fuji", 0x9F, 0, True, True),
    ("seis", 0x9F, 0, True, True),
    ("seis-outra-ordem", 0xF6, 0xFF, True, True),
    (FIM, 255, 255, True, True),
]


def flag(g, n, state):
    off = g.c.read32(0x030052CC) + 0x1E30 + n // 8
    bit = 1 << (n % 8)
    b = g.c.read8(off)
    g.c.write8(off, b | bit if state else b & ~bit)
    assert g.flag(n) == state


def script(g):
    c = g.c
    assert g.unlocked()
    context = Regional.warp.__globals__["CONTEXT"]
    c.write16(0x02001506, 0x5555)
    c.write32(context, 0x100)
    # Special JourneySilphCoPermission, seguido de end.
    for i, b in enumerate(bytes([0x25, 0x76, 0x02, 0x02])):
        c.write8(context + 16 + i, b)
    c.write32(context + 8, context + 16)
    c.write8(context - 4, 1)
    c.write8(context - 3, 0)
    c.frames(30, 0)
    result = c.read16(0x02001506)
    assert g.unlocked() and result in (0, 1), result
    return bool(result)


def estado(g):
    assert g.location() == (37, 10) and g.position() == (24, 16) and g.unlocked()
    permission = script(g)
    mask = g.progress()["insignias"]
    ids = sorted(int(n) for n in g.actors())
    guardas = [n for n in ids if 1 <= n <= 8]
    civis = [n for n in ids if 9 <= n <= 14]
    vitoria = g.flag(0x181B)
    esperado = permission and not vitoria
    return dict(
        kanto=mask[1].bit_count(),
        hoenn=mask[0].bit_count(),
        mascaras=mask,
        celadon=g.flag(0x183C),
        silph_liberada=permission,
        vitoria_181b=vitoria,
        ocultar_civis_181c=g.flag(0x181C),
        rockets_na_camera=guardas,
        civis_na_camera=civis,
        ocupacao_esperada=esperado,
        coerente=bool(guardas) == esperado and bool(civis) != esperado,
    )


def executar(edition, bridge, output, rom=None):
    assert __debug__
    if rom is None:
        rom = Path("roms") / f"Pokemon-Journey-Gen1-4-{edition}.gba"
        assert (
            digest(rom)
            == json.loads(Path("mods/hoenn/gen1-4-npc-117/manifest.json").read_bytes())[
                edition
            ]["rom_sha256"]
        )
    sha = digest(rom)
    raw = rom.read_bytes()
    ids = []
    for i in range(5):
        k, _, _, n, ptr = struct.unpack_from("<BBBxII", raw, 0x89FFC0 + 12 * i)
        assert k == 1
        ids.extend(struct.unpack_from(f"<{n}H", raw, ptr - 0x8000000))
    assert len(ids) == 19
    lib = ctypes.CDLL(str(Path(bridge).resolve()))
    lib.image.restype = ctypes.c_void_p
    lib.read32.restype = ctypes.c_uint32
    report = dict(rom=sha, coordenadas=[24, 16], missoes=ids, fases={})
    output.mkdir(parents=True, exist_ok=True)
    for nome, kanto, hoenn, celadon, missoes in FASES:
        with TemporaryDirectory() as td:
            pasta = Path(td)
            save = pasta / "seed.sav"
            if nome == FIM:
                with ZipFile(BASE / f"ilhas-228/balcao/{edition}.zip") as z:
                    save.write_bytes(z.read("A/lilycove.sav"))
            else:
                with ZipFile(
                    HERE.parent / "integracao-ia1-pos-210/provas/saves.zip"
                ) as z:
                    save.write_bytes(z.read(f"{edition}/Pallet.sav"))
            g = Regional(lib, rom.resolve(), save, pasta, FIELD)
            g.output = pasta
            g.inputs, g.steps, g.meta = [], [], {}
            try:
                g.fast_text()
                if nome not in ("zero", FIM):
                    for base, mask in [(0x1AB0, kanto), (0xB5D, hoenn)]:
                        for i in range(8):
                            flag(g, base + i, bool(mask & (1 << i)))
                    # Missões nativas obrigatórias. Mt. Moon, Cerulean e resgate de Fuji.
                    for off, mask in (
                        (0x1F5A, 0x7E),
                        (0x1F44, 0x20),
                        (0x205C, 0x20),
                        (0x205D, 0x80),
                        (0x1F5C, 0x38),
                        (0x216E, 0x20),
                    ):
                        for b in range(8):
                            if mask & (1 << b):
                                flag(
                                    g,
                                    (off - 0x1E30) * 8 + b,
                                    not (nome == "seis-sem-fuji" and off == 0x216E),
                                )
                    for n in (0x416B, 0x4159):
                        lib.write16(
                            lib.read32(0x030052CC) + 0x2198 + 2 * (n - 0x4000), 1
                        )
                        assert g.var(n) == 1
                    flag(g, 0x183C, celadon)
                    for i, n in enumerate(ids):
                        flag(g, 0x500 + n, missoes or i != 0)
                g.warp((37, 10), 24, 16)
                lib.frames(140, 0)
                antes = estado(g)
                print(edition, nome, antes, flush=True)
                assert antes["mascaras"][:2] == [hoenn, kanto] and antes[
                    "vitoria_181b"
                ] == (nome == FIM)
                assert antes["silph_liberada"] == (
                    kanto.bit_count() >= 6
                    and missoes
                    and celadon
                    and nome != "seis-sem-fuji"
                )
                sha_save = g.save_continue(pasta / "retorno.sav")
                lib.frames(140, 0)
                depois = estado(g)
                assert antes == depois, (antes, depois)
                report["fases"][nome] = dict(
                    antes=antes, apos_continue=depois, base=digest(save), save=sha_save
                )
            finally:
                lib.stop()
    (output / f"{edition}.json").write_text(json.dumps(report, indent=2) + "\n")
    return [k for k, v in report["fases"].items() if not v["antes"]["coerente"]]


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Use Python sem -O.")
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("ed", choices=("Normal", "Hard"))
    cli.add_argument("bridge", type=Path)
    cli.add_argument("out", type=Path)
    modo = cli.add_mutually_exclusive_group()
    modo.add_argument("--reproduzir", action="store_true")
    modo.add_argument(
        "--candidata",
        type=Path,
        help="ROM com a mesma tabela de missões e os IDs do #240",
    )
    args = cli.parse_args()
    ed = args.ed
    erros = executar(ed, args.bridge, args.out, args.candidata)
    if args.reproduzir:
        assert erros == [r[0] for r in FASES[:6]], erros
    elif erros:
        sys.exit(f"Ocupação incompatível na rua de Saffron em {ed}: {erros}")
