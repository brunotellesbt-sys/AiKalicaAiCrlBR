# Fundo do lago nas Rotas 120 e 121

[Antes e depois no mGBA](../../../docs/design/mata-lago/README.md) · [Normal](provas/Normal.zip) · [Hard](provas/Hard.zip) · [Hashes](manifest.json)

## Onde editar

A Rota 120 usa J36, com 40 × 100 células. A mata ao sul aparece nas linhas 100 a 107, fora da grade jogável. A Rota 121 usa J37 e enxerga as últimas sete colunas desse fundo. O deslocamento da vista da 120 para a 121 é de −40 em x e −80 em y.

A montagem parte das ROMs e do projeto completo do #360. [montar.py](montar.py) expõe o fundo numa cópia de J36, com as oito primeiras colunas de J37 à direita para conferir o encaixe. O Porymap 6.3.1 edita 92 células e devolve os blocos lidos no editor. A faixa [fundo.bin](fundo.bin) tem 48 × 8 blocos de 16 bits. A montagem compara o resultado das duas câmeras com essa faixa.

- Linha 100, colunas 9 a 11. Três copas pequenas em terra junto à encosta, com o metatile `0xCE`.
- Linha 100, colunas 12 a 37. A curva `0xD8` começa duas casas antes e a margem segue com `0xD9`.
- Linha 100, colunas 38 a 44. A sombra de `0xCB` continua até a curva `0x1A2`. A grama sombreada `0x1B6` encontra a diagonal `0x1E3`. A segunda ponta usa `0x13F`. Cada degrau termina com `0x7D`.
- Linha 101, colunas 12 a 39. O topo da mata usa a copa pequena inteira `0x0E`. Abaixo dela, `0xC6` e `0xC7` continuam na mesma fase do fundo nativo.

A primeira versão do #361 usava a curva clara e iniciava uma parede reta onde faltava o degrau. [Comparação em Surf](../../../docs/design/mata-lago/quina-Normal.png). A revisão usa quatro blocos vazios de P10B9050, combinando quadrantes de 8 × 8 pixels da própria rota. A montagem verifica que nenhuma grade ou borda usa esses índices. O único arquivo diferente no [projeto completo](../../../Porymap/Journey-Gen1-4.zip) é `data/tilesets/primary/p10b9050/metatiles.bin`.

As duas ROMs reutilizam os registros de fundo e as três estampas das árvores grandes, exclusivas dessas vistas. Cada ROM difere do #360 em 142 bytes. Os mapas jogáveis, colisões, eventos, conexões, Atlas e a prioridade dos mapas vizinhos permanecem iguais.

## Reprodução

Na raiz do repositório, aponte `BASE360` para uma pasta com as ROMs Normal e Hard da Gen 1–4, SHA256SUMS e Journey-Gen1-4.zip do commit `7ad90ffb4168faed000a8b834a5d3d53ff8bf204`. Use Pillow e a biblioteca de desenvolvimento do mGBA.

```sh
m=mods/hoenn/gen1-4-mata-lago
tmp=$(mktemp -d)
python3 tools/porymap/instalar.py
export PATH="$HOME/.local/bin:$PATH"
python3 "$m/montar.py" "$BASE360" "$tmp/final" "$tmp/oficina"
cmp Porymap/Journey-Gen1-4.zip "$tmp/final/Porymap/Journey-Gen1-4.zip"
cmp "$m/fundo.bin" "$tmp/final/montagem/fundo.bin"
python3 tools/porymap/migrar.py conferir
python3 tools/hoenn/gen1_4_downloads.py
python3 tools/hoenn/gen1_4_stability.py
PYTHONPATH=tools/hoenn python3 -m unittest test_gen1_4_mata_lago test_gen1_4_limites_costa test_gen1_4_stability
cc -O2 -fPIC -shared tools/rom_hacks/mgba_bridge.c -o "$tmp/mgba.so" -lmgba
for ed in Normal Hard; do
    cmp "roms/Pokemon-Journey-Gen1-4-$ed.gba" "$tmp/final/roms/Pokemon-Journey-Gen1-4-$ed.gba"
    python3 "$m/provar.py" "$tmp/mgba.so" "$BASE360" "$tmp/final/roms" "$tmp/provas" "$ed"
done
```

O terceiro argumento da montagem é opcional. Para inspecionar as fileiras, abra `porymap "$tmp/oficina"` e escolha Route120. A cópia de revisão tem 48 × 108 células. O ZIP da campanha mantém as dimensões originais.

[provar.py](provar.py) usa posicionamento assistido para as cinco fotos de Surf e para o início da travessia. O direcional cruza a divisa e testa o bloqueio ao sul nas duas pontas de terra. Com repelente, o teste percorre as 27 colunas de água de x=12 a x=38 e tenta avançar para sul em cada uma. Os saves são do menu do jogo. O [teste de regressão](../../../tools/hoenn/test_gen1_4_mata_lago.py) compara a área em comum das capturas, as tabelas nas ROMs e a restauração do par do #360.
