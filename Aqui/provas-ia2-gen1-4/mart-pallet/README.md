# Poké Mart de Pallet

Saia pela rua ao sul do jardim, vire à esquerda antes da ponte do porto e desça pela margem. O prédio de telhado azul tem duas flores junto à entrada. Quem já jogava pode usar **Continue** com o save da bateria.

| Antes | Depois | Entrada |
| --- | --- | --- |
| ![Quatro árvores ao lado do porto](antes.png) | ![Loja no mesmo ponto após carregar o save](depois.png) | ![Calçada livre diante do Mart](fachada.png) |

| Balcão | Compra |
| --- | --- |
| ![Atendente à esquerda e cliente junto à prateleira](balcao.png) | ![Potion comprada e saldo de 2.800](compra.png) |

## Teste no mGBA

| Edição | Arquivos da partida | Dinheiro | Potion na bolsa |
| --- | --- | --- | --- |
| Normal | [Capturas, saves e registro](Normal.zip) | 3.000 → 2.800 | 0 → 1 |
| Hard | [Capturas, saves e registro](Hard.zip) | 3.000 → 2.800 | 0 → 1 |

O [teste reproduzível](../../../mods/hoenn/gen1-4-mart-pallet/provar.py) posicionou Red uma vez perto do cais na versão do #314 e salvou pelo menu. Na versão atualizada, carregou a mesma bateria, caminhou desde a rua até a loja e conferiu os dez itens do balcão. Comprou uma Potion, salvou dentro da loja, reiniciou e verificou saldo, item e posição.

Cada partida incluiu três entradas e saídas. As casas azuis ao lado do tapete mantiveram o jogador dentro da loja. Sair pelo tapete vermelho devolveu o controle em frente à porta. O jogador voltou a pé até a rua do porto. A prova abrange só Pallet e o novo interior.
