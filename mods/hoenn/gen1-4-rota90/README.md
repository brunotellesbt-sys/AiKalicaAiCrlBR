# Rota 90, Rota 91 e Artisan Cave

[Guia do caminho e comparações](../../../docs/design/rota90/README.md) · [Atlas](atlas.png) · [Projeto Porymap](../../../Porymap/Journey-Gen1-4.zip) · [Versões e hashes](manifest.json)

Esta camada vem depois de [Sul de Hoenn](../gen1-4-sul-hoenn/README.md), PR #356. Os arquivos BPS de ida e volta são específicos de cada edição da Gen 1–4.

## Caminhos na água

- Há uma só saída para oeste em 94.25. A ligação com a 129 foi retirada nos dois sentidos. Os recifes fecham x=79, y=24–38 da 129 e x=0, y=7–12 da junção. A 129 ainda se liga à 128 e à 130 e permite Dive. Para chegar à 91, desça pela 130, abaixo de Mirage Island.
- A saída oeste leva pela 90 até a 91. Na posição da foto, o GPS passa de (125,99) para (125,98), sobre a linha. Na 91 o corredor ocupa as linhas 1 a 6 de 94.49, com a descida para 94.66 nas colunas 25 a 30.
- Para seguir em direção à 93, desça pela junção 94.25 até a curva 94.62 e vire à direita. A saída antiga no sul da 129 levava a essa curva fora do lugar. Agora há um recife ali. O Atlas preserva a água do #356 em x=119–127, y=96 nas duas escalas. O ponto da 129 fica em (128,96).

A praia 94.88 tem uma única entrada do mar para a Artisan Cave, em (16,17). A porta leva a 24.100, em (11,17). O piso inferior é 24.99. O outro ícone de caverna coincidia com o ponto da **Battle Frontier** (26.4). O Atlas passou a mostrar um quadrado azul em (115,104) e uma caverna em (119,105). O cursor identifica os dois lugares. A praia, o interior, os acessos da Frontier e os NPCs ficaram intactos.

## Sincronização com a ROM

[montar.py](montar.py) confere a base, prepara as conexões e dimensões, exporta o projeto e aplica as [148 edições de terreno](grade.tsv) no Porymap 6.3.1. Depois importa as grades nas duas ROMs e compara uma nova exportação ao projeto editado. O [manifesto](manifest.json) lista os 13 arquivos diferentes no projeto.

J1546 passou de 8 × 23 para 8 × 29 em `0x122BE00`. A junção deve terminar em y global 797, imediatamente antes da curva em 798. Sem essas seis linhas, mesmo com conexões recíprocas e água nas bordas, a câmera projeta recifes e bloqueia a passagem. As tabelas da 129 e da junção permanecem nos endereços de origem, ambas com três conexões. A origem de J1580 subiu de 793 para 785. Os deslocamentos para J1570 e de volta são −1 e +1.

[rumo.s](rumo.s) começa em `0x4EBD00` e termina antes de `0x4EC180`. Ajusta o GPS, libera o buffer nas trocas locais de gráficos entre bancos e atualiza a câmera no Continue. Um save no trecho retirado da 91 retorna à linha 4. Na saída sul da 129, o jogador sobe da linha 39 para a 38. Nos recifes laterais, volta uma coluna para a água, em x=78 na 129 ou x=1 na junção. Use o save do menu do jogo. Um estado instantâneo do emulador pode restaurar a memória da versão anterior.

## Testes e reprodução

Na raiz do repositório, coloque as duas ROMs, o SHA256SUMS e o Journey-Gen1-4.zip do #356 diretamente na pasta apontada por `BASE356`. A montagem requer Porymap 6.3.1, binutils para ARM e Pillow. As provas usam a biblioteca de desenvolvimento do mGBA.

```sh
m=mods/hoenn/gen1-4-rota90
tmp=$(mktemp -d)
python3 tools/porymap/instalar.py
export PATH="$HOME/.local/bin:$PATH"
python3 "$m/montar.py" "$BASE356" "$tmp/final"
cmp Porymap/Journey-Gen1-4.zip "$tmp/final/Porymap/Journey-Gen1-4.zip"
python3 tools/porymap/migrar.py conferir
PORYMAP_CTRL_S=1 python3 -m unittest discover -s tools/porymap -v
python3 tools/hoenn/gen1_4_downloads.py
python3 tools/hoenn/gen1_4_stability.py
PYTHONPATH=tools/hoenn python3 -m unittest test_gen1_4_rota90 test_gen1_4_sul_hoenn test_gen1_4_recifes_sul test_gen1_4_retorno_mirage test_gen1_4_stability
cc -O2 -fPIC -shared tools/rom_hacks/mgba_bridge.c -o "$tmp/mgba.so" -lmgba
for ed in Normal Hard; do
    cmp "roms/Pokemon-Journey-Gen1-4-$ed.gba" "$tmp/final/roms/Pokemon-Journey-Gen1-4-$ed.gba"
    PYTHONPATH=tools/hoenn python3 "$m/provar.py" "$tmp/mgba.so" "$BASE356" roms "$tmp/provas" "$ed"
done
```

[Normal](provas/Normal.zip) · [Hard](provas/Hard.zip) · [Verificações](../../../tools/hoenn/test_gen1_4_rota90.py)

O [roteiro](provar.py) posiciona o jogador no início de cada ensaio, usa texto rápido e repelente e registra os passos em `run.json`. Testa seis posições de ida e volta em sete divisas, confere cinco saves do #356 por edição e abre o Atlas nas duas escalas. No percurso contínuo, o direcional leva do recife oeste da junção até a 93, volta pela 90, passa pelo ponto do cursor, segue pela 91, desce à praia e entra e sai da Artisan Cave.
