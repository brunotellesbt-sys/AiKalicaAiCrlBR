"""Repete a campanha lunar da IA 3 entre #243 e o par atual, sem alterar os testes."""

from pathlib import Path
import json
import subprocess
import sys
import tempfile
import shutil

ROOT = Path(__file__).resolve().parents[3]
IA3 = Path("Aqui/provas-gen1-4/ia3/campanha-lunar")
MODS = Path("mods/hoenn")


def main(version="gen1-4-costa-234"):
    lib, base, current, out, *filters = sys.argv[1:]
    if not __debug__:
        raise SystemExit("Execute sem -O.")
    valid = {
        f"{step}-{ed}"
        for step in ("portas", "surf", "dex")
        for ed in ("Normal", "Hard")
    }
    if set(filters) - valid:
        raise ValueError(f"Etapa desconhecida. Use {sorted(valid)}")
    with tempfile.TemporaryDirectory() as temp:
        tmp = Path(temp)
        (tmp / IA3).mkdir(parents=True)
        (tmp / MODS / "gen1-4-lavender-lunar").mkdir(parents=True)
        for sub in [
            "Aqui/ia5-camaras-e-treino",
            "Aqui/provas-ia2-gen1-4",
            "Aqui/provas-gen1-4/ia4",
            IA3.parent / "lua",
            MODS / "gen1-4-chamada-portos",
        ]:
            (tmp / sub).symlink_to(ROOT / sub, target_is_directory=True)
        # Manter a origem do ensaio da IA 3 e conferir o destino pelo manifesto desta entrega.
        original = ROOT / MODS / "gen1-4-lavender-lunar/manifest.json"
        final = json.loads(
            (ROOT / MODS / version / "manifest.json").read_bytes()
        )
        before = json.loads(original.read_bytes())
        manifest = {
            ed: dict(
                parent_sha256=before[ed]["parent_sha256"],
                rom_sha256=final[ed]["rom_sha256"],
            )
            for ed in ("Normal", "Hard")
        }
        (tmp / original.relative_to(ROOT)).write_text(json.dumps(manifest))
        for step in ("portas", "surf", "dex"):
            script = IA3 / (step + ".py")
            shutil.copyfile(ROOT / script, tmp / script)
            for ed in ("Normal", "Hard"):
                if filters and f"{step}-{ed}" not in filters:
                    continue
                name = f"Pokemon-Journey-Gen1-4-{ed}.gba"
                subprocess.run(
                    [
                        sys.executable,
                        tmp / script,
                        ed,
                        Path(base) / name,
                        Path(current) / name,
                        lib,
                        Path(out) / step,
                    ],
                    check=True,
                )
                print(step, ed, "OK", flush=True)


if __name__ == "__main__":
    main()
