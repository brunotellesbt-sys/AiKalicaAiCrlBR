# Curva nordeste de Cinnabar

Base do #330, `fab8214e`. [Antes e depois](../../../docs/design/curva-cinnabar/README.md) · [Testes e saves](../../../Aqui/l2-curva/README.md) · [Manifesto](manifest.json).

No Porymap 6.3.1, duas casas passam de pedra para água navegável. J621 (22,49) usa água comum e J511 (0,1) conserva a face da margem. A diagonal mantém as pedras de J621 (22,48) e (23,49) e de J511 (0,0) e (1,1). Nenhuma mudança na terra, em Dewford ou em recursos compartilhados.

A rotina de Continue encadeia a do #330 usando 0x154BC00 e a tabela em 0x154BD00 no fim da reserva anterior. Para reproduzir, coloque as ROMs Gen 1–4, SHA256SUMS e Journey-Gen1-4.zip da base na pasta `base`. Na raiz, com [Porymap](../../../tools/porymap/README.md), binutils ARM, Pillow e libmgba-dev instalados, execute em Bash.

```bash
set -e
export PATH="$HOME/.local/bin:$PATH" PYTHONPATH=tools/hoenn:tools/porymap
pack=mods/hoenn/gen1-4-curva-cinnabar
python3 "$pack/montar.py" base saida
gcc -shared -fPIC -O2 tools/rom_hacks/mgba_bridge.c -o mgba.so -lmgba
for ed in Normal Hard
do
    python3 "$pack/provar.py" mgba.so base saida/roms provas "$ed"
done
python3 -m unittest test_gen1_4_curva_cinnabar
```
