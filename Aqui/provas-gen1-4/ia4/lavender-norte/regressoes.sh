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
lab="$ia4/lavender-norte"
lib="$work/mgba.so"
field="$work/campo.so"
export PYTHONPATH="$PWD/tools/hoenn"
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
python3 mods/hoenn/gen1-4-costa-234/montar.py "$work/253" "$work/costa"

python3 "$lab/mapas.py" "$target" "$lib" "$out/mapas"
python3 "$lab/estojo.py" "$target" "$lib" "$out/estojo"
for ed in Normal Hard; do
    n=Pokemon-Journey-Gen1-4-$ed.gba
    rom="$target/$n"
    sav="$work/$ed.sav"
    unzip -p "$gym/provas.zip" "$ed/circuito.sav" > "$sav"
    python3 "$gym/legado.py" "$work/245/$n" "$rom" "$lib" "$sav" "$out/ginasios/$ed"
    python3 "$gym/jogar.py" "$ed" "$rom" "$lib" "$out/ligas/$ed/percurso" --use "$sav"
    python3 "$gym/lados.py" "$rom" "$lib" "$sav" "$out/ligas/$ed/lados"
    python3 "$gym/alternativas.py" "$rom" "$lib" "$out/ligas/$ed"
    python3 "$ia2/alerta-234/legado.py" "$field" "$work/245" "$target" "$out/legado" "$ed"
    python3 "$ia2/costa-234/costa.py" "$field" "$work/253" "$target" "$out/costa" "$ed"
    python3 "$ia2/fallarbor-234/campo.py" "$field" "$work/costa" "$target" "$out/campo" "$ed"
done
python3 "$ia3/water-path/reabrir.py" "$lib" "$out/retomadas" --roms "$target" --margem-248
python3 "$ia3/candidata-248/cruzar.py" "$lib" "$target" "$out/retomadas" "$out/travessias"
python3 "$ia3/portos-234/portos.py" "$lib" "$out/portos" --roms "$target" --pallet-248
python3 -c "import runpy; runpy.run_path('$ia2/costa-234/lunar.py')['main']('gen1-4-lavender-norte')" \
    "$lib" "$work/243" "$target" "$out/lunar"
python3 Aqui/ia6-kanto/chamada-portos/visitas.py "$field" "$target" "$out/balsa"
