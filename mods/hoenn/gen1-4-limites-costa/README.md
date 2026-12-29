# Costas e florestas da Gen 1–4

[Antes e depois no mGBA](../../../docs/design/limites-costa/README.md) · [Normal](provas/Normal.zip) · [Hard](provas/Hard.zip)

## Origem dos cortes

Quando uma conexão do mapa termina, o motor ainda precisa desenhar alguns tiles além da grade. Um mesmo fundo de água podia aparecer atrás de uma floresta, de uma encosta, de um edifício e de um trecho de mar. O problema também aparecia ao contrário, com mata no meio de canais. Em outros pontos, o próprio mapa tinha peças incompletas, como as bases das árvores no trecho estreito de Kanto.

A triagem leu as bordas de 1.029 mapas externos e cruzou os intervalos com as conexões. Também procurou água em contato direto com copas e troncos dentro da grade e nos encontros entre mapas. A confirmação visual foi por amostragem no mGBA. O total de 40 mapas corrigidos inclui as câmeras dos dois lados de uma mesma divisa.

## Grade e câmera

O Porymap 6.3.1 edita cinco arquivos do [projeto](../../../Porymap/Journey-Gen1-4.zip).

| Layout | Células | Acabamento |
| --- | ---: | --- |
| J6, Lilycove | 2 | Última pedra em (0, 30) e colisão na lateral da encosta em (1, 30). |
| J37, Rota 121 | 47 | A água entre x=67 e a divisa de Lilycove usa a altura de Surf. |
| J505, Rota 14 | 88 | Copa, folhagem e base de 11 árvores cabem entre a cerca e a água. |
| J1214, JourneyAtlasScene016 | 80 | Mar no lugar da faixa de grama e das bordas de terra. As pedras mantêm a barreira que os troncos formavam. |
| J1514, JourneyAtlasSea393 | 12 | Contorno de água na chegada à Rota 104, incluindo a quina inferior. |

O projeto tem 229 células editadas em relação ao #359. J505 e J1514 preservam colisão, altura e comportamento. J6 fecha a fresta no recife. Em J37, os tiles de água estavam na altura de terra e forçavam a saída de Surf. Em J1214, as seis antigas células de grama livre agora são navegáveis. Os 30 troncos bloqueados viraram pedras, e as 44 peças da margem antiga viraram água. Eventos, conexões e mapa-múndi foram preservados.

Em 39 mapas, a lista `BANDS` de [montar.py](montar.py) descreve a vista fora da grade. J6, J37, J505 e J1514 também têm ajustes na grade. As coordenadas são locais e os intervalos incluem os dois extremos. A primeira faixa que cobre o ponto fornece um tile ou um padrão de 2×2. A tabela compartilha padrões repetidos e guarda tiles únicos diretamente com o bit 15 ligado.

[fundo.s](fundo.s) ocupa a reserva entre Atlas Oeste e a abertura, de `0x46E8C0` até antes de `0x46F000`. O diretório começa em `0x46E960`. As faixas que excedem a primeira reserva usam a parte vazia entre a tabela das praias e o Repel, de `0x471A60` até antes de `0x472000`. A montagem exige que ambas as reservas estejam zeradas na base e mantém cada grupo de faixas inteiro. A consulta em `0x15170A` atende o exterior da grade virtual. Em `0x151786`, o motor já leu a grade e só passa adiante o sentinela `0x3FF`. As células carregadas dos vizinhos têm prioridade. Fora das faixas, a consulta continua no código anterior, incluindo os ajustes de Dewford e do porto de Cerulean. As faixas fora da grade são apenas visuais.

## Vista dos mapas vizinhos

O deslocamento de uma conexão também vale para o trecho que a câmera exibe depois do fim da grade. As margens compartilhadas usam as mesmas peças nas duas vistas. Em três diagonais, a montagem lê a grade real e compara o banco de cada peça antes de incluí-la no fundo.

| Câmera | Quina de origem | Posição na câmera | Lado |
| --- | --- | --- | --- |
| Rota 118 | Rota 111 em (33, 133) | (−7, −7) | 7 |
| Rota 123 | Rota 119 em (33, 133) | (−7, −7) | 7 |
| Rota 121 | Lilycove em (0, 30) | (80, 20) | 8 |

Na Rota 14 há uma sobreposição. As células (0, 0) e (1, 0) de JourneyAtlasSea080 permitem Surf. Na vista de JourneyAtlasCoast26, a Rota 14 projeta as bases da mata na mesma posição. O fundo termina a floresta um tile antes na câmera de Sea080 para manter a água visível. Os registros `mar14-ida`, `mar14-chegada` e `mar14-volta` mostram a diferença.

Na margem sul da Rota 120, a fileira de 13 árvores começa uma linha abaixo da borda do lago. As copas, o centro e os troncos têm a mesma posição na câmera da Rota 121. A quina de Lilycove inclui as edições de J6 ao gerar o fundo da Rota 121.

O registro `depois.surf` em `teste.json` contém os 37 comandos da travessia e das tentativas de avançar nos bloqueios. O roteiro confere a posição e o estado de Surf a cada comando, inclusive na entrada e na saída de Lilycove, nas duas faces do recife e no trecho de Kanto.

## Reprodução

Usar a raiz do repositório e o par do #359, da revisão `22987c3`. A pasta de entrada deve reunir as duas ROMs Gen 1–4, SHA256SUMS e Journey-Gen1-4.zip daquela revisão. A saída precisa ser uma pasta nova. A montagem usa Porymap 6.3.1 e GNU Arm Binutils.

```sh
python3 tools/porymap/instalar.py
python3 mods/hoenn/gen1-4-limites-costa/montar.py "$BASE359" "$SAIDA"
python3 tools/porymap/migrar.py conferir
PYTHONPATH=tools/hoenn:tools/porymap python3 -m unittest tools.hoenn.test_gen1_4_limites_costa
```

Os arquivos BPS de ida e volta e os hashes em [manifest.json](manifest.json) permitem aplicar ou retirar só esta etapa. O teste compara os bytes das duas ROMs fora das células, chamadas e reserva documentadas acima.

[provar.py](provar.py) usa o mesmo adaptador de mGBA da praia de Dewford. O roteiro posiciona o jogador nos pontos de revisão e prepara o estado do PokéNav para evitar que o tutorial cubra a captura. São 68 câmeras fixas e 13 pontos onde o direcional cruza a divisa e volta. A travessia adicional entre a Rota 106 e Dewford usa os controles do jogo e inclui o Continue nas duas versões e a abertura do save anterior na versão nova.

```sh
for ed in Normal Hard; do
    python3 mods/hoenn/gen1-4-limites-costa/provar.py "$MGBA_SO" "$BASE359" roms "$PROVAS" "$ed"
done
```
