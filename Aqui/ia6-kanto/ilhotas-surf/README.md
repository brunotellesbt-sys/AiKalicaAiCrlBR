# Provas de Surf e encontros

[Normal](Normal.zip) · [Hard](Hard.zip) · [Comparações](../../../docs/design/ilhotas-surf/README.md) · [Roteiro](campo.py)

Cada arquivo inclui os PNGs sem ampliação e resultado.json com hashes, posições, tipos de terreno, sorteios e registros de treinadores. O roteiro usa uma cópia da bateria de Lilycove, prepara os pontos de partida e altera as insígnias em memória para verificar três fases. Esses ensaios não representam uma campanha completa.

- O Continue de uma bateria anterior reabre na grama da Rota 26. O roteiro lê no mGBA o comportamento dos 1.210 blocos das 97 ilhotas e realiza seis sorteios por mapa e fase, totalizando 1.152 por edição.
- O jogador caminha sem Repel nas rotas 26 e 97 e na ilha 93.9 até encontrar um Pokémon selvagem. As três capturas começam por `selvagem-`.
- A interação com Milo usa os controles normais, passa pela vitória e retorna ao Surf. O roteiro salva e reabre a partida para conferir que a vitória ficou registrada separadamente. Para os demais nadadores, o ensaio consulta os times e testa as flags com as funções nativas em uma bateria de teste independente.
- Os 12 originais de comparação por edição correspondem aos seis pares montados com [antes_depois.py](../../../tools/antes_depois.py). A galeria usa a Normal.
