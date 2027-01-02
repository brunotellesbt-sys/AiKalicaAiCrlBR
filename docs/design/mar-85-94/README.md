# Rota 85 ↔ Rota 94 a leste de Ever Grande

[Pedido e localização](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/403#issuecomment-8306691449) · [Montagem](../../../mods/hoenn/gen1-4-mar-85-94/README.md) · [Hashes e patches](../../../mods/hoenn/gen1-4-mar-85-94/manifest.json)

Para seguir do ponto fotografado na Rota 85, desça pelo canal, acompanhe a curva para a direita e siga para o sul. A chegada à Rota 94 fica ao lado da encosta de Ever Grande. A volta usa a mesma passagem. O acesso pela lateral da cidade continua aberto.

| Edição | ROM em roms/ | Comparações | Arquivos originais |
| --- | --- | --- | --- |
| Normal | [4eee2fbf](../../../roms/Pokemon-Journey-Gen1-4-Normal.gba?raw=1) | [Surf](Normal.png) · [Big Map](mapa-Normal.png) | [Telas, mapas completos e saves](Normal.zip) |
| Hard | [e6b0cb85](../../../roms/Pokemon-Journey-Gen1-4-Hard.gba?raw=1) | [Surf](Hard.png) · [Big Map](mapa-Hard.png) | [Telas, mapas completos e saves](Hard.zip) |

## Antes à esquerda, depois à direita

A primeira linha mostra o antigo fim da 85. A segunda mostra a entrada norte da 94. Nas duas últimas, um passo separa a câmera de Ever Grande da de Coast04. A lateral agora continua visível ao mudar de mapa.

![Duas entradas de Surf e câmeras junto à encosta](Normal.png)

As duas primeiras linhas mostram a ligação com o cursor afastado. A última mostra o marcador da 85 junto ao limite antigo. O traço passa pelo mar à direita do símbolo de Ever Grande.

![Big Map nos dois zooms e marcador da Rota 85](mapa-Normal.png)

## Provas

- Base do #409 em `59dc0b93`, já com a costa do #407 e as mudanças do #408. O par anterior parou nas pedras ao apertar para baixo na 85 e para cima na 94. O par atual atravessou as seis colunas com Surf e voltou por elas. Cada percurso usou 36 passos em cada sentido. As saídas para Sea344, a cidade, Sea405 e Sea412 foram percorridas nos dois sentidos.
- O [teste de campo](../../../tools/stability/campo_decisoes.py) prepara a posição inicial por script com a bateria de 24 insígnias e Repel. As travessias usam o direcional do mGBA. O [roteiro de reprodução](../../../mods/hoenn/gen1-4-mar-85-94/provar.py) registra o GPS em 1× e 2×, três fases de cada câmera junto à encosta e a passagem junto às flores. Em cada edição, duas baterias gravadas no par anterior foram abertas no par novo. Após a travessia, SAVE e Continue conservaram a posição e o Surf.
- Os PNGs J1490 e J1525 nos ZIPs são vistas completas das grades, renderizadas a partir dos blocos da ROM e do quadro inicial do nadador. As comparações acima usam telas do emulador. Os resumos JSON registram hashes de ROM e bateria e as coordenadas do marcador.
- O Porymap conferiu 11.799 arquivos para as duas edições. Os testes de regressão verificam a presença da faixa física no índice do Atlas, o bloqueio em qualquer uma das extremidades, os dois desenhos do mapa e a aplicação e reversão dos patches.
