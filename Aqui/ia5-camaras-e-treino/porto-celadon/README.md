# De Celadon a Vermilion por Surf

**[Revisão do pátio e das duas laterais da praia](../patio-celadon/README.md).** As imagens abaixo registram a primeira entrega do porto no #282.

[Abrir as ROMs](../../../roms/README.md) · [Canal inteiro](canal.png) · [Atlas](../../../mods/hoenn/gen1-4-porto-celadon/mapa.png) · [Projeto Porymap](../../../Porymap/Journey-Gen1-4.zip) · [Montagem](../../../mods/hoenn/gen1-4-porto-celadon/README.md)

![Porto com ponte única alinhada à casa e farol na água à direita](porto.png)

A partir dos dois arbustos da foto, siga a calçada para o sul. A ponte começa na porta da casa vermelha. É possível descer pela areia dos dois lados. A pedra fecha a passagem na água entre a praia e o farol.

**Balsa.** Fale com o barqueiro dentro da casa. Ele usa o World Ticket e o menu de regiões dos demais portos. Para voltar, escolha **KANTO → CELADON PORT**. O barco pequeno fica do lado de fora, à esquerda da ponte. Dentro da casa fica apenas o barqueiro.

**Surf.** Para chegar à praia oeste de Vermilion, use Surf na ponta da ponte. Siga para o sul e vire para leste após a segunda ilhota. Passe pela terceira e desembarque. A passagem oeste de Vermilion tem dez casas de largura, entre as linhas 16 e 25. A volta pode ser feita pelo mesmo caminho.

## Posições no Porymap

O centro da ponte e a porta estão na coluna 22 do canal. A fachada ocupa sete colunas e seis linhas. A soleira ocupa (22, 14) e a primeira tábua central fica em (22, 15). A ponte ocupa as colunas 21 a 23, até a linha 20. O barco de Pallet ocupa as colunas 19 e 20 nas linhas 19 e 20. A rocha ocupa as colunas 24 e 25 nas linhas 16 e 17 e o farol ocupa as três linhas seguintes. As pedrinhas laterais usam o mesmo bloco de uma casa das rotas marítimas 19, 20 e 21 de Kanto.

## Mapas e imagens

| Local | Antes | Depois |
| --- | --- | --- |
| Celadon, 37.6 | [Grade anterior](celadon-antes.png) | [Saída pela posição 46, 36](celadon.png) |
| Canal, 96.9 | Novo | [Praia, três ilhotas e treinadores](canal.png) |
| Casa, 96.10 | Nova entrada | [Interior e barqueiro](barqueiro.png) |
| Vermilion, 37.5 | [Grade anterior](vermilion-antes.png) | [Entrada oeste e limites do porto](vermilion.png) |

As vistas acima usam os bancos e os primeiros quadros de objetos disponíveis no projeto Porymap. As capturas em jogo, com o horário da campanha, estão no [arquivo de provas do mGBA](mgba.zip). Os sprites e eventos variáveis podem mudar durante a partida.

## Verificação nas duas edições

A [travessia](jogar.py) parte de uma cópia da bateria de 24 insígnias de cada edição. O ensaio prepara apenas a posição de partida em Celadon, usa texto rápido, repelente e emulação sem limitador. A equipe recebe reforço temporário de atributos e PP em batalha. O movimento, o comando de Surf, as abordagens, as saídas e o retorno são executados por botões. Os ajustes de teste não integram os downloads.

| Prova por edição | Resultado |
| --- | --- |
| Percurso | 357 passos registrados. Ida e volta ao ponto da foto, a pé |
| Barqueiro | Entrada, cancelamento, Save, Continue e retorno pelas duas saídas |
| Balsa | Ida e volta a Pallet em Kanto, Dewford em Hoenn e Two Island em Sevii |
| Bloqueios | Tentativas de atravessar a pedra, o farol e o casco com Surf nas duas alturas de cada peça |
| Praia | Caminhada até as duas margens ao lado da ponte. A direção sozinha não inicia Surf |
| Batalhas | Quatro vitórias por abordagem, IDs 173, 462, 1448 e 1446 |
| Ilhotas | Desembarque a pé e novo uso de Surf nas três |
| Atlas | Quatro posições verificadas em 1× e 2× |
| Baterias novas | Continue dentro da casa, na ponte, na curva, em Vermilion e em Celadon |
| Baterias anteriores | Nove casos por edição. Praça, passagem, três recifes e quatro saves da primeira versão do porto |

O [teste de compatibilidade](antigos.py) usa a base do PR e a primeira versão do porto. Ao carregar uma partida antiga, quem estava no espaço da casa vai para a frente dela. Quem estava no lugar da pedra, do barco ou de um recife volta à água. Quem salvou no interior encontra o barqueiro com o menu de viagem e sem o navio antigo. O teste exige um movimento válido após cada reinício. Guarde uma cópia da bateria do jogo e use **Continue**. Os estados instantâneos de uma ROM antiga não foram testados.

O ZIP contém os registros por edição, as capturas, as baterias de teste e as somas individuais. A auditoria está em [test_gen1_4_porto_celadon.py](../../../tools/hoenn/test_gen1_4_porto_celadon.py). A auditoria verifica as listas de Kanto de todas as origens. Os testes no emulador cobrem os três destinos citados.
