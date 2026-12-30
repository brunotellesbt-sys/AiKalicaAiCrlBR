# Mochila · Gen 1–4 Normal e Hard

O limite é de **999 unidades de cada item**. Ao chegar a 999 poções, ainda é possível pegar uma Super Potion. Se houver 998 poções, cabe mais uma. Uma compra de duas é recusada por inteiro e sem cobrança.

## Antes à esquerda e depois à direita

As capturas são do mGBA na edição Normal. As duas edições têm os quadros originais e as baterias em [Normal.zip](../../../Aqui/mochila/Normal.zip) e [Hard.zip](../../../Aqui/mochila/Hard.zip).

A milésima poção abria outra pilha. Agora a primeira fica em 999 e a segunda não é criada.

![Comparação da tentativa de guardar a milésima poção](limite.png)

Para reproduzir o bloqueio de Cyrus, ocupamos as 620 posições com pilhas repetidas num save de teste. Antes, a missão parava no pedido de espaço. Agora as três Orbs chegam e a missão avança da etapa 4 à 7.

![Cyrus pede espaço à esquerda e entrega a primeira Orb à direita](entrega.png)

## Saves anteriores

Quem já tinha mais de 999 unidades somadas em pilhas antigas mantém o que conseguiu. O jogador precisa reduzir esse total para menos de 999 antes de receber mais do mesmo item. Se todas as posições estiverem ocupadas, o jogo reúne duas pilhas antigas de um mesmo item para abrir espaço. Nesse caso, pode aparecer um saldo antigo acima de 999. A operação preserva o total.

[Como reproduzir](../../../Aqui/mochila/README.md) · [Montagem](../../../mods/hoenn/gen1-4-mochila/README.md)
