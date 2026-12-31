# IA B · Cinnabar e revisão da Pokédex

[Normal](Normal.zip) · [Hard](Hard.zip) · [Galeria](../../../docs/design/inicio-cinnabar/README.md) · [119 registros conferidos](triagem.tsv)

## Partida nova

[partida.py](partida.py) usa somente botões no mGBA. A abertura reaproveita a sequência de comandos de Kanto. O jogador cancela a confirmação de Circuit, escolhe Cinnabar, desce do caminhão e chega ao quarto. Após o bloqueio da saída antes do inicial, fala com Oak e com o pai, sai para a rua, retorna, salva e reinicia. O Continue volta à sala. O jogador caminha até o porto, recebe o World Ticket e desembarca em Lavender. Cada arquivo contém partida.json, new.sav e as capturas originais.

O [teste de regressão](../../../tools/hoenn/test_gen1_4_inicio_cinnabar.py) confere também os scripts dos moradores, as 32 origens anteriores e a reversão das duas camadas. A revanche de Blaine foi conferida nos dados da casa. O percurso de partida nova termina antes das insígnias.

## Revisão do #391

A [lista anterior](../fechamento-385/revisao.tsv) apontava 119 registros sem prova pelo percurso padrão. A revisão foi feita sobre a base do #398. O filtro de AREA passou de 2.374 para 2.318 marcações ativas, com indicações alternativas para as 46 espécies afetadas.

| Motivo | Registros | Ação |
|---|---:|---|
| Sem tabela ou piso para encontro terrestre nos quatro mapas 35.4, 37.12, 37.15 e 37.61 | 35 | Retirar indicações terrestres |
| A água permite Surskit. Masquerain aparece na grama da Route 103 a partir da segunda faixa de insígnias | 8 | Retirar as indicações aquáticas de Masquerain |
| Sem água em 37.59 ou sem grama em 92.63 | 10 | Retirar as indicações incompatíveis |
| Dois pontos de água isolados em 36.0 | 3 | Retirar os pontos de Horsea, Seadra e Kingdra e preservar Route 12 |
| 19 canais estreitos | 48 | Manter |
| 10 trechos de mergulho | 13 | Manter |
| Passagem 92.54 ligada a 92.26, 92.55 e 92.57 | 2 | Manter |

Em 96.4 existem dois registros por espécie para Finneon e Lumineon. Os 63 marcadores mantidos representam 61 pares distintos de mapa e espécie. O arquivo margens.json registra a ida e a volta, o modo Surf ou Dive e um sorteio nativo por par, com método, faixa de insígnias e número de tentativas. Também registra as tentativas bloqueadas no cais de Navel Rock. A planilha revisao.tsv dentro de cada ZIP é a saída conservadora do teste automático. A decisão final está em [triagem.tsv](triagem.tsv).

Por edição, habitats.json confere a contagem de AREA para 493 espécies, 108 percursos, 7.173 sorteios e três encontros de caverna. A cobertura inclui 438 espécies comuns, 54 especiais e o ovo de Phione. As provas da Pokédex usam posições e insígnias controladas, com as rotinas originais de sorteio. Não houve captura individual de todas as espécies.

## Reproduzir

Use a raiz do repositório, o par do #398 em `$base`, uma pasta vazia em `$out`, Pillow e libmgba-dev. O script de galeria lê a grade em ambos os cartuchos e compara as coordenadas de AREA no mGBA.

```sh
set -e
p=Aqui/estabilidade-b/inicio-cinnabar
cc -O2 -shared -fPIC tools/rom_hacks/mgba_bridge.c -lmgba -o "$out/mgba.so"
for ed in Normal Hard; do
    python3 "$p/partida.py" "$out/mgba.so" "$base" roms "$out" "$ed"
    python3 tools/stability/habitats_385.py "$out/mgba.so" "$ed" "$out"
    python3 tools/stability/area_385.py "$out/mgba.so" "$ed" "$out"
done
python3 "$p/galeria.py" "$out/mgba.so" "$base" roms "$out"
PYTHONPATH=tools/hoenn python3 -m unittest tools/hoenn/test_gen1_4_inicio_cinnabar.py
```
