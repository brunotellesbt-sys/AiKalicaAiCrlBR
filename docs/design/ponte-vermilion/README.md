# Vermilion · A ponte continua até a borda sul

[Último pedido do autor · #403](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/403#issuecomment-8306393918) · [Alterações no Porymap](../../../mods/hoenn/gen1-4-ponte-vermilion/grade.tsv) · [Decisões do projeto](../../../tools/stability/decisoes.json)

O Surf termina junto aos faróis. O jogador continua a pé pelo centro da ponte até o navio. O canal de Celadon, a Rota 6 e a Rota 11 continuam acessíveis.

## Antes e depois no mGBA

À esquerda, a base do #407 ainda mostrava o terminal cortado. À direita, a ponte restaurada na mesma posição. Nas duas linhas de baixo, o jogador tenta avançar para o sul pelo lado oeste e pelo lado leste. Na versão corrigida, ele para na frente das pedras.

![Ponte, limite oeste e limite leste](comparacao.png)

| Edição | Antes | Depois | Baterias, posições e originais |
|---|---|---|---|
| Normal | ![Normal antes](Normal-antes.png) | ![Normal depois](Normal-depois.png) | [Normal.zip](Normal.zip) |
| Hard | ![Hard antes](Hard-antes.png) | ![Hard depois](Hard-depois.png) | [Hard.zip](Hard.zip) |

## Por que a ponte sumiu

O #404 abriu uma passagem de Surf sob o terminal ao interpretar o aviso de preservação de rotas. O desenho passou a ter água no lugar do piso e uma barreira na borda inferior. O #405 validava essa volta por baixo. A revisão 2 de Vermilion substitui esse requisito. A primeira revisão fica registrada para reproduzir os testes históricos.

O reparo inverte somente as 293 células alteradas pelo #404 nas linhas 33 a 39 de J486. A fileira de 20 pedras a oeste e 21 a leste termina nas bases dos faróis. Além dela há água comum de cenário. A ponte recupera o piso e os apoios até a linha 39. Os três acessos ao navio na linha 34, os personagens e a entrada da Rota 6 foram preservados. O mapa geral e os outros mapas ficam iguais à base.

## Como conferir

- Partindo de (23,33), andar para o sul até (23,34), entrar no exterior do navio em 35.4 (32,5) e voltar à ponte. O trecho que continua pela borda é o acabamento original da transição.
- Pelo canal de Celadon, são 28 passos até (16,32). Da Rota 11, são 21 passos até (37,32). Nas duas aproximações, pressionar para baixo mantém o jogador em y=32. A volta é pelo mesmo acesso.
- A Rota 6 continua ligada ao norte da cidade. As três entradas possuem nove, dez e três pares de casas, respectivamente para Rota 6, Celadon e Rota 11.
- Um save antigo em Surf em (23,37) retorna a (19,32). Em (34,37), retorna a (37,32). Nas duas edições foram verificados o novo save, o segundo Continue e a movimentação. Um save a pé em (23,34) continua no cais.
- O teste da entrega rejeita tanto a versão com água sob o cais quanto a retirada isolada da última linha da ponte.

O mGBA usou baterias de teste e posicionamento inicial preparado. Os passos, o limite de Surf, a ida ao navio, a volta e os saves foram conferidos pelos controles.
