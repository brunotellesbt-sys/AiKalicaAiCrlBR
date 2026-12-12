"""Verify both sets of recorded AREA tests with the standard library."""

from hashlib import sha256
import json
from pathlib import Path
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PACK = ROOT / "mods/hoenn/gen1-4-area-paginas"


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def verify(ed):
    parent = json.loads((PACK.parent / "gen1-4-norman/completa/lavaridge.json").read_bytes())[ed]
    meta = json.loads((PACK / "manifest.json").read_bytes())[ed]
    data = json.loads((HERE / f"{ed}.json").read_bytes())
    assert data["edicao"] == ed
    seed = ROOT / f"Aqui/provas-ia2-gen1-4/24-insignias/{ed.lower()}-24-insignias.sav"
    assert data["partida"] == digest(seed)
    assert digest(PACK / f"{ed}.bps") == meta["bps_sha256"]
    assert data["tabela"] == meta["locations_sha256"]
    before, now, future = (data[k] for k in ("antes", "campanha", "simulacao"))
    assert before["sha256"] == meta["parent_sha256"] == parent
    assert now["sha256"] == meta["rom_sha256"] != future["sha256"]
    counts = now["contagem"]
    assert counts == before["contagem"] and len(counts) == 493
    assert sum(min(n, 32) for n in counts) == before["total"] == 779
    assert sum(counts) == now["total"] == 975 and counts.count(0) == 1 and counts[488] == 0
    controls = [152, 153, 154, 284, 320, 321, 333, 334, 385, 386, 485, 488, 489, 490, 491, 492]
    for species in controls:
        original, updated = (part["entradas"][str(species)] for part in (before, now))
        assert original["rodapes"] == updated["rodapes"]
        assert updated["paginas"] == [counts[species - 1]] == original["paginas"]
        if species in (320, 321):
            assert updated["passos_zoom"] == 58 and updated["registros"] == 29
    for species in ("456", "457"):
        original = before["entradas"][species]
        assert original["paginas"] == [32] and original["passos_zoom"] == 32
        assert not original["centro_amarelo_32"]
        for part, x in ((now, 176), (future, 178)):
            case = part["entradas"][species]
            assert case["paginas"] == [32, 32, 32, 32, 2] and len(set(case["rodapes"])) == 5
            assert case["centro_amarelo_32"] and case["centros_conferidos"] == 130
            assert case["registro_99"] == [24417, x, 99] and case["passos_zoom"] == 260
    # The two independent runs produced identical pixels. Store each file once.
    with ZipFile(HERE / "imagens.zip") as z:
        assert len(data["imagens"]) == 52 and len(z.namelist()) == 40
        archived = {name: sha256(z.read(name)).hexdigest() for name in z.namelist()}
        assert set(archived.values()) == set(data["imagens"].values())
        assert all(data["imagens"][k] == v for k, v in archived.items())
    for file in HERE.glob("campanha-*.png"):
        assert data["imagens"][file.name] == digest(file)
    print(ed, "· 493 contagens, 196 registros recuperados, 16 controles e 52 capturas conferidos")
    return counts


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Execute sem otimização para manter as verificações ativas")
    assert verify("Normal") == verify("Hard")
