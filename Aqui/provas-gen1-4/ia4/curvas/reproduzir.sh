#!/bin/bash
# Da raiz do repositório, para uma edição por vez.
set -euo pipefail
ed=${1:?Normal ou Hard}
case "$ed" in Normal|Hard) ;; *) exit 2;; esac
base=$(realpath "$2")  # #228, arquivos com o nome completo de roms/
old=$(realpath "$3")   # #210, Normal.gba e Hard.gba
bridge=$(realpath "$4")
out=$(realpath -m "$5")
ia=Aqui/provas-gen1-4/ia4
mod=mods/hoenn/gen1-4-curvas-praia
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
mkdir -p "$work"/{base,atual,regressao} "$out"/{final,telas}
name="Pokemon-Journey-Gen1-4-$ed.gba"
ln -s "$base/$name" "$work/base/$ed.gba"
for stage in atual regressao; do
    ln -s "$PWD/roms/$name" "$work/$stage/$ed.gba"
done
cp "$mod/manifest.json" "$work/atual/"
python3 - "$work" <<'PY'
import json, pathlib, sys
work = pathlib.Path(sys.argv[1])
meta = json.loads((work / "atual/manifest.json").read_bytes())
old = json.loads(pathlib.Path("mods/hoenn/gen1-4-varas-sevii/manifest.json").read_bytes())
reg = {k: dict(rom_sha256=v['rom_sha256'], parent_sha256=old[k]['rom_sha256'])
       for k, v in meta.items()}
(work / "regressao/manifest.json").write_text(json.dumps(reg))
PY
python3 -u "$ia/curvas/nativo.py" "$ed" "$base" "$bridge" "$out/final"
for job in fachadas/{circuito,retomadas,mar} vestibulos/{campanha,rotas}; do
    python3 -u "$ia/$job.py" "$ed" "$old" "$work/regressao" "$bridge" "$out/final"
done
python3 -u "$ia/fachadas/vistas.py" "$ed" "$work/base" "$work/atual" "$bridge" "$out/telas" --only 0 1 2 3 4 5 6 7 13 14
