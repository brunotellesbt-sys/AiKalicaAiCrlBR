"""Reproduz a chegada, o SAVE, o Continue e a saída pelos controles do jogo."""

import argparse
import ctypes
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(HERE.parent / "rodada-144"), str(ROOT / "Aqui/provas-gen1-4/ia4")]
from verificar import validate_save
from percorrer import Field, FIELD, digest
from campo import field_ready, place_outside


def expected_rom(edition, version):
    if version == "ivs-dewford":
        ivs = ROOT / "mods/hoenn/gen1-4-dewford-ivs/validation.json"
        return json.loads(ivs.read_bytes())["editions"][edition]["candidate_sha256"]
    coast = json.loads((ROOT / "mods/hoenn/atlas-reef-seams/validation.json").read_bytes())["campaign"][
        edition
    ]
    if version in {"corrigida", "loja", "rivais"}:
        patch = json.loads((ROOT / "mods/hoenn/gen1-4-four-island/validation.json").read_bytes())[edition]
        return (patch if version == "corrigida" else patch[version])["rom_sha256"]
    return coast["parent" if version == "publica" else "sha256"]


def at(run, loc, pos):
    assert field_ready(run) and list(run.location()) == loc and list(run.position()) == pos, (
        run.location(),
        run.position(),
        loc,
        pos,
    )


def screenshot(core, path):
    pixels = ctypes.string_at(core.image(), 240 * 160 * 4)
    Image.frombytes("RGBA", (240, 160), pixels).convert("RGB").save(path, optimize=True)


def finish_dialogue(run):
    for count in range(80):
        if run.unlocked():
            return count
        run.press(1, hold=2, wait=55)
    raise AssertionError("Cena não liberou os controles")


def exercise(run, case, output, metadata):
    name = case.get("controle", case["map_id"])
    island = case["map_id"] == "MAP_FOUR_ISLAND"
    scene = 0x4186 if island else 0x40D0 if case["tipo"] == "recepção" else None
    run.fast_text()
    progress = run.progress()
    report = dict(**metadata, map_id=case["map_id"], progresso=progress)
    if name == "rota4-apos-eren":
        at(run, case["alvo"], case["chegada"])
        run.move(64)
    else:
        place_outside(run, tuple(case["origem"]), *case["partida"])
    at(run, case["origem"], case["partida"])
    if scene:
        assert run.var(scene) == 0
    for key in case["entrada"]:
        run.move(key)
        if list(run.location()) == case["alvo"]:
            break
    if case["tipo"] == "atendente":
        run.press(1)
        for count in range(16):
            if list(run.location()) == case["alvo"]:
                break
            run.press(1, hold=2, wait=55)
        report["confirmacoes_de_transporte"] = count
    assert list(run.location()) == case["alvo"]
    report["primeira_casa"] = list(run.position())
    if scene:
        report["confirmacoes_da_cena"] = finish_dialogue(run)
        assert run.var(scene) == 1 and report["confirmacoes_da_cena"] > 0
        report["variavel_da_cena"] = [scene, 0, 1]
    if name == "MAP_FOUR_ISLAND" and metadata["versao"] in {"publica", "candidata"}:
        at(run, case["origem"], case["partida"])
        assert report["primeira_casa"] == case["chegada"]
        screenshot(run.c, output / (name + ".png"))
        return dict(
            **report,
            estado="devolvido ao mar pela cena",
            apos_cena=list(run.location()),
            posicao_apos_cena=list(run.position()),
        )
    at(run, case["alvo"], case["chegada"])
    surfing = bool(run.c.read8(0x02001560) & 8)
    assert run.progress() == progress and surfing == case["surf_na_chegada"]
    screenshot(run.c, output / (name + ".png"))
    save = output / (name + ".sav")
    sha = run.save_return(save)
    at(run, case["alvo"], case["chegada"])
    assert run.progress() == progress and bool(run.c.read8(0x02001560) & 8) == surfing
    if scene:
        assert run.var(scene) == 1
    report.update(
        estado="ida, Continue e volta",
        grupo_numero=case["alvo"],
        depois_continue=list(run.position()),
        save_sha256=sha,
        surf_depois_continue=surfing,
    )
    validate_save(save.read_bytes(), report)
    for key in case["saida"]:
        run.move(key)
        if list(run.location()) == case["origem"]:
            break
    at(run, case["origem"], case["retorno"])
    assert run.progress() == progress
    report["retorno"] = list(run.position())
    if name == "MAP_FOUR_ISLAND":
        run.move(16)
        at(run, case["alvo"], case["chegada"])
        assert run.var(scene) == 1
        report["revisita_sem_cena"] = list(run.position())
    return report


def main():
    cases = json.loads((HERE / "percursos.json").read_bytes())
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("edicao", choices=["Normal", "Hard"])
    parser.add_argument("versao", choices=["publica", "candidata", "corrigida", "loja", "rivais", "ivs-dewford"])
    for arg in ("rom", "biblioteca", "saida"):
        parser.add_argument(arg, type=lambda v: Path(v).resolve())
    parser.add_argument("--map", choices=[r.get("controle", r["map_id"]) for r in cases])
    args = parser.parse_args()
    sha = digest(args.rom.read_bytes())
    assert sha == expected_rom(args.edicao, args.versao)
    args.saida.mkdir(parents=True, exist_ok=True)
    core = ctypes.CDLL(str(args.biblioteca))
    core.image.restype = ctypes.c_void_p
    core.read32.restype = ctypes.c_uint32
    for case in cases:
        name = case.get("controle", case["map_id"])
        if args.map and args.map != name:
            continue
        seed = (
            ROOT / "Aqui/ia6-kanto/saves/normal-rota4-apos-eren.sav"
            if name == "rota4-apos-eren"
            else HERE.parent / "24-insignias" / (args.edicao.lower() + "-24-insignias.sav")
        )
        meta = dict(
            edicao=args.edicao,
            versao=args.versao,
            rom_sha256=sha,
            bateria=str(seed.relative_to(ROOT)),
            bateria_sha256=digest(seed.read_bytes()),
        )
        with TemporaryDirectory() as tmp:
            run = Field(core, args.rom, seed, Path(tmp), FIELD)
            try:
                report = exercise(run, case, args.saida, meta)
            finally:
                core.stop()
        (args.saida / (name + ".json")).write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
        print(args.edicao, args.versao, name, flush=True)


if __name__ == "__main__":
    main()
