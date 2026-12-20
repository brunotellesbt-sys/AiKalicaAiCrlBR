# Celadon e o desembarque de Vermilion · Gen 1–4

**[Normal](provas/Normal.zip) · [Hard](provas/Hard.zip) · [Manifesto e SHA-256](manifest.json)**

Para retomar uma partida, abra a ROM atualizada e carregue o último save pelo **Continue**. Um estado rápido do emulador pode restaurar a memória do momento da falha.

## Celadon

O ponto da foto fica em JourneyCeladonChannel (96.9), na coluna 14 da linha 0. Um passo para cima leva a CeladonCity (37.6), em (46,39). No par do #313, cada travessia acrescentava uma cópia temporária dos gráficos. Na quinta passagem o controle parava de responder e o destino lido deixava de ser Celadon.

O [ajuste](montar.py) confere que os dois bancos primários apontam para a mesma arte e paleta. A chamada em `0x1A6F50` passa pelo adaptador em `0x51AAA0`, que reaproveita os gráficos nesses dois sentidos. O banco secundário, os metatiles e as paletas continuam com o carregamento do motor. As demais divisas seguem a cadeia do #312.

## Vermilion

Ao desembarcar em (23,34), o jogador vê o cais até o fim da tela. O Porymap 6.3.1 repetiu o piso e as duas laterais da linha 37 nas linhas 38 e 39 de J486. São dez blocos nas colunas 21 a 25. O exterior do navio, os dois faróis, as pedras, os personagens e os três pontos de passagem ficaram iguais.

| Linhas | Antes | Depois, da esquerda para a direita |
|---|---|---|
| 38 e 39 | `152B` × 5 | `152C 0702 05C1 0703 152A` |

Os dez blocos continuam bloqueados. A tabela de câmera recebe as substituições depois das do #308, para que o Continue também mostre a extensão ao carregar um save antigo no cais.

## Prova no mGBA

Cada ZIP guarda as posições em `campo.json`, as capturas dos dois locais e os saves. A prova reproduz o problema original, cruza a divisa corrigida seis vezes em cada sentido e confirma zero cópias pendentes. Em Vermilion o percurso começa no exterior do navio, entra na cidade e volta. O teste relê os dez blocos na memória após carregar o save anterior e o novo.

Para reproduzir, use em BASE as ROMs do [#313](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/pull/313) e o SHA256SUMS correspondente. OUT deve apontar para uma pasta nova e LIB para a biblioteca de teste do mGBA.

```sh
python3 tools/porymap/instalar.py
export PATH="$HOME/.local/bin:$PATH"
M=mods/hoenn/gen1-4-trava-celadon
python3 "$M/montar.py" "$BASE" "$OUT"
for ed in Normal Hard
do
  python3 "$M/provar.py" "$LIB" "$BASE" "$OUT/roms" "$OUT/provas" "$ed"
done
PYTHONPATH=tools/hoenn python3 -m unittest tools/hoenn/test_gen1_4_trava_celadon.py
python3 tools/porymap/migrar.py conferir
python3 tools/hoenn/gen1_4_downloads.py
```
