# A mata no limite de Celadon

[Normal e Hard](../../../roms/README.md) · [Provas no mGBA](mgba.zip) · [Comparação das bordas](borda.json) · [Montagem e patches](../../../mods/hoenn/gen1-4-mata-celadon/README.md)

Ao criar a conexão ao sul para o porto, a câmera passou a preencher parte do limite da cidade com água. O mapa de Celadon ainda tinha sua borda de árvores. A câmera agora repete essa mata onde termina o terreno real.

| Posição | Antes, #286 | Depois |
|---|---|---|
| Sul, (25, 37) | ![Água cortando a mata](sul-antes.png) | ![Copas contínuas](sul.png) |
| Sudoeste, (4, 37) | ![Duas faixas de água](canto-antes.png) | ![Mata no canto](canto.png) |
| Oeste, (4, 31) | ![Água ao lado do ginásio](oeste-antes.png) | ![Árvores à esquerda do ginásio](oeste.png) |
| Noroeste, (4, 2) | ![Água a oeste da loja](noroeste-antes.png) | ![Mata ao lado da loja](noroeste.png) |

As capturas da tabela são da Normal. O [ZIP](mgba.zip) contém as duas edições, os registros de movimento, as telas em três instantes, os saves novos e as capturas após Continue.

## Testes

Por edição, usei quatro cópias da bateria de 24 insígnias com posição inicial preparada, repelente, texto FAST e mGBA sem limite de quadros. Salvei pelo menu no #286 e carreguei a bateria na ROM corrigida. Testei o bloqueio nas quatro posições e nas duas direções de cada canto. Percorri 98 passos pelos controles, incluindo a ida até (14, 1) no canal e a volta pela calçada. Salvei, reiniciei e usei Continue nos quatro pontos. As posições foram preservadas.

O [teste de câmera](borda.py) executou a função da ROM nas 4.050 posições da grade carregada pelo mGBA, por edição e versão. Comparei a versão anterior ao porto, a do #286 e a correção. As 1.098 posições sem terreno próprio voltaram a exibir os mesmos quadrantes de árvore da versão anterior ao porto. Dessas, 413 exibiam água no #286. A grade de colisão e todas as posições com terreno próprio permaneceram idênticas ao #286.
