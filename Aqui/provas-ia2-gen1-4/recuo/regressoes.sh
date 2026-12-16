#!/usr/bin/env bash
# Execute na raiz do projeto. O argumento é uma pasta de trabalho nova.
set -eu
: "${1:?Uso: bash regressoes.sh /diretorio/novo}"
mkdir "$1"
work=$(cd "$1" && pwd)
out="$work/reg"
target="$PWD/roms"
ia2=Aqui/provas-ia2-gen1-4
ia3=Aqui/provas-gen1-4/ia3
ia4=Aqui/provas-gen1-4/ia4
gym="$ia4/plantas-235"
lab="$ia2/recuo"
lib="$work/mgba.so"
field="$work/campo.so"
export PYTHONPATH="$PWD/tools/hoenn:${PYTHONPATH:-}"
cc -O2 -shared -fPIC tools/rom_hacks/mgba_bridge.c -lmgba -o "$lib"
cc -O2 -shared -fPIC "$ia2/rodada-144/bridge_campo.c" -lmgba -o "$field"

extract_pair() {
    mkdir "$work/$1"
    for ed in Normal Hard; do
        n=Pokemon-Journey-Gen1-4-$ed.gba
        git show "$2:roms/$n" > "$work/$1/$n"
    done
}
extract_pair 243 2a199ab01a75a17c5f88904694772dce180619a1
extract_pair 245 7d8ae0441ee374efbdb4cc5c10c242b8b4f58ac5
extract_pair 253 3b9e26828471497b084c94d1c4ccfa86ecbf0f68
extract_pair 256 1d7b7f4706acf5b8beb29659a09ccdce6379845f
python3 mods/hoenn/gen1-4-costa-234/montar.py "$work/253" "$work/costa"

python3 mods/hoenn/gen1-4-fallarbor/montar.py "$work/costa" "$work/255"
mkdir -p "$work/triagem" "$out"
for ed in Normal Hard; do
    n=Pokemon-Journey-Gen1-4-$ed.gba
    python3 "$lab/recuo.py" "$field" "$work/256" "$target" "$work/run" "$ed"
    python3 "$lab/rota.py" "$field" "$target" "$work/run" "$ed"
    for stage in antes depois; do
        pair="$target"
        if [ "$stage" = antes ]; then pair="$work/256"; fi
        python3 "$lab/mapas.py" "$field" "$pair" "$ed" "$work/mapas/$stage"
        python3 "$lab/ledges.py" "$pair/$n" "$work/triagem/$ed-$stage.json"
    done
done
python3 "$lab/arquivar.py" "$work/run" "$work/campo.zip"

for ed in Normal Hard; do
    n=Pokemon-Journey-Gen1-4-$ed.gba
    python3 "$ia2/fallarbor-234/campo.py" "$field" "$work/costa" "$target" "$out/fallarbor" "$ed"
    python3 "$ia2/alerta-234/legado.py" "$field" "$work/245" "$target" "$out/legado" "$ed"
    unzip -p "$gym/provas.zip" "$ed/circuito.sav" > "$work/$ed.sav"
    python3 "$gym/legado.py" "$work/245/$n" "$target/$n" "$lib" "$work/$ed.sav" "$out/ginasios/$ed"
    PYTHONPATH="$PWD/$ia4/camaras:$PYTHONPATH" python3 "$lab/portos.py" "$lib" "$work/255" "$target" "$out/lavender" lavender "$ed"
    PYTHONPATH="$PWD/$ia4/camaras:$PYTHONPATH" python3 "$lab/portos.py" "$field" "$work/253" "$target" "$out/costa" costa "$ed"
done
python3 "$ia2/fallarbor-234/rio.py" "$field" "$target" "$out/rio"
python3 Aqui/alerta-visual-234/ia1/v13/triagem.py "$target" "$out/triagem"
python3 "$ia3/rota114/retomar.py" "$lib" "$target" "$lab/rota114.json" "$out/rota114"
python3 "$ia3/water-path/reabrir.py" "$lib" "$out/retomadas" --roms "$target" --margem-248
python3 "$ia3/candidata-248/cruzar.py" "$lib" "$target" "$out/retomadas" "$out/travessias"
python3 "$ia3/portos-234/portos.py" "$lib" "$out/portos" --roms "$target" --pallet-248
python3 -c "import runpy; runpy.run_path('$ia2/costa-234/lunar.py')['main']('gen1-4-recuo')" \
    "$lib" "$work/243" "$target" "$out/lunar"
python3 "$lab/arquivar.py" "$out" "$work/regressoes.zip"
