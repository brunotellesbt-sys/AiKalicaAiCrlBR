"""Mover o nadador do lado de fora para a margem interna de Sea 31."""

from hashlib import sha256
from pathlib import Path
from runpy import run_path
from tempfile import TemporaryDirectory
import json
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "tools/porymap"))
common = run_path(str(HERE.parent / "gen1-4-sem-bases/montar.py"))
MAP = "JourneyAtlasScene014"
EVENTS = f"data/maps/{MAP}/map.json"
CODE = 0x478080
CALL = 0x46E036


def install(data, edition):
    return common["transform"](data, edition, False, HERE)


def parent(data, edition):
    return common["transform"](data, edition, True, HERE)


def edit(project):
    from testar import execute

    path = project / EVENTS
    info = json.loads(path.read_bytes())
    (swimmer,) = info["object_events"]
    if (swimmer["journey_local_id"], swimmer["script"], swimmer["x"], swimmer["y"]) != (
        1,
        "JourneyScript_083E6C35",
        10,
        9,
    ):
        raise ValueError("Evento divergente no mapa 90.66")
    swimmer["x"] = 5
    path.write_text(json.dumps(info, indent=2, ensure_ascii=False) + "\n")
    # Remover a divisória interna. Acima de y=10 o recife ainda separa o cenário.
    common["edit"](project, 1182, MAP, [(6, y, 0x1643, 0x112B) for y in range(10, 17)])
    # Abrir o mapa já editado no Porymap e conferir os dois destinos,
    # o alcance do treinador, a passagem central e a barreira lateral.
    cfg = project / "porymap.user.cfg"
    js = project / "canal.js"
    settings = cfg.read_bytes()
    try:
        cfg.write_text(f"recent_map_or_layout={MAP}\nuse_encounter_json=1\ncustom_scripts=canal.js:1\n")
        js.write_text("""
export function onMapOpened(name) {
    if (name !== "JourneyAtlasScene014") return;
    for (let y = 7; y <= 16; ++y) {
        for (let x = 0; x <= 6; ++x) {
            const tile = x === 0 || (x === 6 && y < 10) ? 0x1643 : 0x112B;
            if (map.getBlock(x, y).rawValue !== tile) throw new Error("Canal divergente");
        }
    }
    utility.log("NADADOR_OK");
}
""")
        with TemporaryDirectory() as temp:
            execute("porymap", Path(temp), project, "NADADOR_OK")
    finally:
        cfg.write_bytes(settings)
        js.unlink(missing_ok=True)


def patch_continue(raw, code):
    call = common["call"]
    if raw[CALL : CALL + 4] != call(0x477F40, CALL):
        raise ValueError("Continue incompatível com o #300")
    if not 0 < len(code) <= 0x100 or any(raw[CODE : CODE + len(code)]):
        raise ValueError("Área do Continue indisponível")
    data = bytearray(raw)
    data[CODE : CODE + len(code)] = code
    data[CALL : CALL + 4] = call(CODE, CALL)
    return bytes(data)


def build(base, out):
    import migrar
    from aplicar_edicoes import patch

    source = migrar.pair(base)
    ref = json.loads((HERE.parent / "gen1-4-sea31/manifest.json").read_bytes())
    if any(sha256(raw).hexdigest() != ref[ed]["rom_sha256"] for ed, raw in source.items()):
        raise ValueError("Usar as duas ROMs do #300")
    with TemporaryDirectory() as temp:
        root = Path(temp)
        before, editor, after = (root / k for k in ("antes", "editor", "depois"))
        migrar.export(before, source)
        shutil.copytree(before, editor)
        edit(editor)
        changes = migrar.differences(before, editor)
        if changes != {EVENTS, "data/layouts/J1182/map.bin"}:
            raise ValueError(changes)
        obj = root / "continue.o"
        binary = root / "continue.bin"
        subprocess.run(["arm-none-eabi-as", HERE / "continue.s", "-o", obj], check=True)
        subprocess.run(["arm-none-eabi-objcopy", "-O", "binary", "-j", ".text", obj, binary], check=True)
        code = binary.read_bytes()
        final = {ed: patch_continue(patch(raw, editor, changes), code) for ed, raw in source.items()}
        migrar.export(after, final)
        if migrar.differences(after, editor):
            raise ValueError("A releitura das duas ROMs diverge do Porymap")
        migrar.save_pair(out, source, final, changes, after)


if __name__ == "__main__":
    build(*map(Path, sys.argv[1:]))
