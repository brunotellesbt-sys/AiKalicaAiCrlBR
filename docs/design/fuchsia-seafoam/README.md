# De Fuchsia a Seafoam pela Rota 34

**Para chegar ao porto**, siga para o norte pela passagem de seis casas da Rota 34. Na Rota 19, continue ao norte até a ponta do tablado e caminhe até a porta vermelha. A saída lateral de Surf continua aberta. **Para entrar em Seafoam**, siga pelo canal para oeste e vire ao norte sob o símbolo da caverna. Entre as duas formações rochosas fica a passagem para a praia da Rota 20. A porta oeste está em frente ao desembarque.

## Antes e depois

À esquerda está o #407. À direita está a nova versão. As linhas mostram o Big Map junto ao barco, a antiga barreira ao sul da Rota 19 e a aproximação de Seafoam. As capturas usam as mesmas posições de campo.

![Porto, abertura ao norte e chegada à ilha na edição Normal](Normal.png)

[Hard](Hard.png) · [Posições no Big Map da Normal](mapa-Normal.png) · [Posições no Big Map da Hard](mapa-Hard.png)

## O que mudou

A posição calculada para a Rota 19 deslocava o marcador até o oceano. Na água em frente ao barco, o GPS passa de (71,58) para (68,58). Na saída lateral, passa de (77,59) para (72,60). O extremo leste da 20 passa de (59,59) para (67,61). As duas escalas usam a mesma projeção.

Havia duas redes de água sobre o mesmo traçado do Big Map. Seguindo pela Rota 34, o jogador encontrava uma fileira de pedras abaixo de Fuchsia e passava ao sul de Seafoam sem ter como virar para a ilha. Agora esse mesmo canal desemboca nos dois destinos. Não foi preciso desenhar outra rota ou mover a ilha. A Rota 20 entre Cinnabar e a 19, as duas portas de Seafoam e a ligação de Surf a leste continuam disponíveis.

## Conferência das edições

| Edição Gen 1–4 | Início do SHA-256 | Capturas, posições e comandos |
| --- | --- | --- |
| Normal | `35d9b1ef` | [Normal.zip](Normal.zip) |
| Hard | `909c1832` | [Hard.zip](Hard.zip) |

Cada pacote contém `antes/campo.json` e `depois/campo.json` com o SHA-256 da ROM usada. Os ensaios partem da bateria de 24 insígnias do projeto. O roteiro prepara a posição inicial de cada ensaio e usa o controle do mGBA para as travessias, portas, menus e retornos.

- Reproduzimos os dois bloqueios antes da edição e atravessamos as seis colunas de cada abertura nos dois sentidos depois da edição.
- O trecho de 176 passos entre a antiga barreira e o sul de Seafoam foi percorrido nos dois sentidos. O retorno reproduziu todas as posições em ordem inversa.
- Saímos da barreira até o terminal, entramos, saímos, retomamos o Surf com A e voltamos ao ponto de partida. Conferimos as duas saídas a oeste e a saída a leste da Rota 19.
- Partimos do canal, desembarcamos na areia, entramos pela porta oeste de Seafoam, voltamos à praia e usamos Surf de volta ao canal. A porta leste foi conferida separadamente a partir da entrada na areia.
- Conferimos a posição no Big Map em 1× e 2× e usamos SAVE e Continue na primeira linha navegável de cada passagem. A revisão cobre estes trajetos e a entrada do primeiro andar da caverna.

[Montagem, coordenadas e patches](../../../mods/hoenn/gen1-4-fuchsia-seafoam/README.md) · [Pedido no #403](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/403#issuecomment-8306261170)
