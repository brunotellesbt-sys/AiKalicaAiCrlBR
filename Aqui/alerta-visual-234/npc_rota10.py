"""Controle do caso 13 com o sprite que o emulador efetivamente exibiu."""

import argparse
import ctypes
import hashlib
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from capturar import FIELD, HERE, RIGHT, UP, Regional

# É a assinatura dos pixels incompletos, independente do offset do gráfico na ROM.
BROKEN = "0e2c7c246682089806eb6d5e42fb4b09dadc37c1f954491c509e06493b2da3c2"
PROFILE = "e00cab55243f09507e0cee5dd9e303a41f0a4d019d8a1d2eb7cab4fdfc287c08"
# ID local, posição do NPC, posição do jogador, direção
CASES = ((5, (13, 44), (13, 45), UP), (3, (15, 70), (10, 72), RIGHT))


def check(core, rom, save, folder, edition):
    game = Regional(core, rom, save, folder, FIELD)
    game.inputs, game.steps, game.meta = [], [], {}
    results = []
    try:
        game.fast_text()
        for number, (x, y), (px, py), key in CASES:
            game.warp((37, 28), px, py)
            core.frames(140, 0)
            game.press(key, 1, 42)
            # O terceiro ator anda de um lado para o outro. Esperar até parar.
            for _ in range(600):
                position = game.actors().get(str(number))
                core.frames(20, 0)
                if position and position == game.actors().get(str(number)):
                    break
            else:
                raise ValueError(f"Ator {number} ausente ou em movimento em {edition}")
            if game.position() != (px, py) or position[1] != y or abs(position[0] - x) > 2:
                raise ValueError(f"Rever a posição do ator {number} ou a câmera em {edition}")
            x, y = position
            # Localizar o objeto 16x32 na OAM do GBA pela posição relativa à câmera.
            matches = []
            for address in range(0x07000000, 0x07000400, 8):
                a = core.read16(address)
                b = core.read16(address + 2)
                if a & 0xC300 != 0x8000 or b & 0xC000 != 0x8000:
                    continue
                if (b & 511, a & 255) == (112 + 16 * (x - px), 56 + 16 * (y - py)):
                    matches.append(core.read16(address + 4) & 1023)
            if len(matches) != 1:
                raise ValueError(f"Conferir o sprite {number} de {edition} no mGBA")
            start = 0x06010000 + 32 * matches[0]
            frame = bytes(core.read8(start + i) for i in range(256))
            signature = hashlib.sha256(frame).hexdigest()
            if signature not in (BROKEN, PROFILE):
                raise ValueError(f"Perfil inesperado em {edition}, ator {number}: {signature}")
            print(edition, number, hex(start), signature, "cortado" if signature == BROKEN else "perfil inteiro")
            results.append(signature == BROKEN)
    finally:
        core.stop()
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ponte")
    parser.add_argument("roms", type=Path)
    parser.add_argument("--reproduzir", action="store_true", help="Exigir o defeito nos quatro controles da base")
    args = parser.parse_args()
    core = ctypes.CDLL(args.ponte)
    core.read32.restype = ctypes.c_uint32
    core.image.restype = ctypes.c_void_p
    broken = []
    with ZipFile(HERE.parent / "integracao-ia1-pos-210/provas/saves.zip") as archive:
        for edition in ("Normal", "Hard"):
            with TemporaryDirectory() as tmp:
                save = Path(tmp) / "base.sav"
                save.write_bytes(archive.read(f"{edition}/Pallet.sav"))
                rom = args.roms / f"Pokemon-Journey-Gen1-4-{edition}.gba"
                broken.extend(check(core, rom.resolve(), save, Path(tmp), edition))
    if args.reproduzir:
        if not all(broken):
            raise SystemExit("A base de reprodução não corresponde aos quatro casos históricos.")
    elif any(broken):
        raise SystemExit("Caso 13 reprovado. A Rota 10 ainda exibe o quadro cortado.")


if __name__ == "__main__":
    main()
