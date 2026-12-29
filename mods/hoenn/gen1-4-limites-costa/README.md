# Costas e florestas da Gen 1–4

[Antes e depois no mGBA](../../../docs/design/limites-costa/README.md) · [Normal](provas/Normal.zip) · [Hard](provas/Hard.zip)

## Origem dos cortes

Quando uma conexão do mapa termina, o motor ainda precisa desenhar alguns tiles além da grade. Um mesmo fundo de água podia aparecer atrás de uma floresta, de uma encosta, de um edifício e de um trecho de mar. O problema também aparecia ao contrário, com mata no meio de canais. Em outros pontos, o próprio mapa tinha peças incompletas, como as bases das árvores no trecho estreito de Kanto.

A triagem leu as bordas de 1.029 mapas externos e cruzou os intervalos com as conexões. Também procurou água em contato direto com copas e troncos dentro da grade e nos encontros entre mapas. A confirmação visual foi por amostragem no mGBA. O total de 32 mapas corrigidos inclui as câmeras dos dois lados de uma mesma divisa.

## Grade e câmera

O Porymap 6.3.1 edita três arquivos do [projeto](../../../Porymap/Journey-Gen1-4.zip).

| Layout | Células | Acabamento |
| --- | ---: | --- |
| J505, Rota 14 | 88 | Copa, folhagem e base de 11 árvores cabem entre a cerca e a água. |
| J1214, JourneyAtlasScene016 | 31 | Arbustos e flores substituem 30 bases sem copa. A margem fecha na ponta leste. |
| J1514, JourneyAtlasSea393 | 12 | Contorno de água na chegada à Rota 104, incluindo a quina inferior. |

Os bits de colisão e altura e o comportamento de cada célula são iguais aos da base. Não há mudança nos eventos, conexões ou no mapa-múndi.

Em 31 mapas, a lista `BANDS` de [montar.py](montar.py) descreve a vista fora da grade. J505 e J1514 também têm ajustes na grade. As coordenadas são locais e os intervalos incluem os dois extremos. A primeira faixa que cobre o ponto fornece um tile ou um padrão de 2×2. A tabela compartilha padrões repetidos e guarda tiles únicos diretamente com o bit 15 ligado.

[fundo.s](fundo.s) ocupa a reserva entre Atlas Oeste e a abertura, de `0x46E8C0` até antes de `0x46F000`. A consulta em `0x15170A` atende o exterior da grade virtual. Em `0x151786`, o motor já leu a grade e só passa adiante o sentinela `0x3FF`. As células carregadas dos vizinhos têm prioridade. Fora das faixas, a consulta continua no código anterior, incluindo os ajustes de Dewford e do porto de Cerulean. A edição é visual e não cria novos pontos navegáveis.

## Reprodução

Usar a raiz do repositório e o par do #359, da revisão `22987c3`. A pasta de entrada deve reunir as duas ROMs Gen 1–4, SHA256SUMS e Journey-Gen1-4.zip daquela revisão. A saída precisa ser uma pasta nova. A montagem usa Porymap 6.3.1 e GNU Arm Binutils.

```sh
python3 tools/porymap/instalar.py
python3 mods/hoenn/gen1-4-limites-costa/montar.py "$BASE359" "$SAIDA"
python3 tools/porymap/migrar.py conferir
PYTHONPATH=tools/hoenn:tools/porymap python3 -m unittest tools.hoenn.test_gen1_4_limites_costa
```

Os arquivos BPS de ida e volta e os hashes em [manifest.json](manifest.json) permitem aplicar ou retirar só esta etapa. O teste compara os bytes das duas ROMs fora das células, chamadas e reserva documentadas acima.

[provar.py](provar.py) usa o mesmo adaptador de mGBA da praia de Dewford. O roteiro posiciona o jogador nos pontos de revisão e prepara o estado do PokéNav para evitar que o tutorial cubra a captura. A travessia entre a Rota 106 e Dewford usa os controles do jogo e inclui o Continue nas duas versões e a abertura do save anterior na versão nova.

```sh
for ed in Normal Hard; do
    python3 mods/hoenn/gen1-4-limites-costa/provar.py "$MGBA_SO" "$BASE359" roms "$PROVAS" "$ed"
done
```
