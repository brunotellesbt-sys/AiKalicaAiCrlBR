# De Celadon a Vermilion por Surf

[Abrir as ROMs](../../../roms/README.md) · [Canal inteiro](canal.png) · [Atlas](../../../mods/hoenn/gen1-4-porto-celadon/mapa.png) · [Projeto Porymap](../../../Porymap/Journey-Gen1-4.zip) · [Montagem](../../../mods/hoenn/gen1-4-porto-celadon/README.md)

![Porto com ponte única alinhada à casa e farol na água à direita](porto.png)

A partir dos dois arbustos da foto, siga a calçada para o sul. A praia permite circular em frente à casa vermelha, passar de um lado para o outro e chegar à água sem pisar na ponte. O barqueiro explica o trajeto. Não há viagem automática.

O centro da ponte e a porta estão na coluna 22 do canal. A fachada ocupa sete colunas e seis linhas. As linhas 13 e 14 ficam livres para pedestres. A ponte ocupa as colunas 21 a 23, entre as linhas 15 e 20. O farol fica na água, nas colunas 24 e 25. As pedrinhas laterais usam o mesmo bloco de uma casa das rotas marítimas 19, 20 e 21 de Kanto.

Siga para o sul e vire para leste após a segunda ilhota. A terceira fica perto da chegada. A passagem oeste de Vermilion tem dez casas de largura, entre as linhas 16 e 25. A volta pode ser feita pelo mesmo caminho.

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
| Percurso | 331 passos registrados. Ida e volta ao ponto da foto, a pé |
| Barqueiro | Entrada, conversa, Save, Continue e retorno pelas duas saídas |
| Praia | Caminhada até as duas margens ao lado da ponte. A direção sozinha não inicia Surf |
| Batalhas | Quatro vitórias por abordagem, IDs 173, 462, 1448 e 1446 |
| Ilhotas | Desembarque a pé e novo uso de Surf nas três |
| Atlas | Quatro posições verificadas em 1× e 2× |
| Baterias novas | Continue dentro da casa, na ponte, na curva, em Vermilion e em Celadon |
| Baterias anteriores | Cinco casos por edição. Praça, passagem e três posições sobre os novos recifes |

O [teste de compatibilidade](antigos.py) grava cada bateria na edição anterior. Na versão nova, as posições livres são mantidas e quem estava sobre o novo limite volta uma casa para a água. O teste exige um movimento válido após cada reinício. Guarde uma cópia da bateria do jogo e use **Continue**. Os estados instantâneos de uma ROM antiga não foram testados.

O ZIP contém os registros por edição, as capturas, as baterias de teste e as somas individuais. A auditoria está em [test_gen1_4_porto_celadon.py](../../../tools/hoenn/test_gen1_4_porto_celadon.py). Os testes se limitam aos mapas alterados.
