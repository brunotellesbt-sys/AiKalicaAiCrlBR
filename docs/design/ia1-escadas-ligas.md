# IA 1 · Retomar o jogo em Kanto e nas cavernas

A [montagem conjunta](../../mods/hoenn/gen1-4-escadas-ligas/README.md) conserva a geometria 12, a tabela AREA e o Atlas do #215. Os dois ajustes atuam ao abrir **Continue**. O primeiro restaura o desenho das entradas das cavernas. O segundo recupera a região do mapa atual para que o jogo consulte o título da Liga certa.

| Resultado no mGBA | [Normal](../../mods/hoenn/gen1-4-escadas-ligas/native/Normal.json) | [Hard](../../mods/hoenn/gen1-4-escadas-ligas/native/Hard.json) |
| --- | --- | --- |
| Partidas retomadas com a posição, região, equipe e insígnias corretas | 117 | 117 |
| Vestíbulos do grupo 83 com retorno ao exterior e reentrada | 14 | 14 |
| Passagens internas do grupo 97 com ida e volta | 41 | 41 |
| Lorelei após vencer apenas Hoenn | 1164 | 1164 |
| Lorelei após vencer apenas Kanto | 1470 | 1470 |

## Liga de Kanto

Nos dois saves da sala 35.75 por edição, a seção era 137. No #215 o jogo tratava a região como Hoenn depois de reiniciar. Assim, o primeiro desafio de Kanto usava a equipe de revanche e a revanche usava a equipe inicial. Reabri os mesmos saves da [IA 2](../../Aqui/provas-ia2-gen1-4/crise-sootopolis/DUAS-LIGAS.md). A versão conjunta restaurou o indicador de Kanto antes da conversa. Os quatro duelos terminaram em vitória e os cinco adversários de cada luta corresponderam à equipe correta. Os níveis podem variar.

## Entradas e câmeras

Os mapas 83.0 a 83.9, 83.11, 83.13, 83.15 e 83.17 usam as [bordas da IA 4](ia4-vestibulos-gen1-4.md). A montagem compara os 6.776 blocos de cada edição e recusa mudanças de colisão, altura e atributos. A comparação dos panoramas no mGBA delimita as mudanças de pixels às bordas e às duas casas da escada. As [vistas do #216](../../Aqui/provas-gen1-4/ia4/vestibulos/README.md) documentam o desenho de origem.

Para cada sala, a partida começou em (13, 19) no #215. Depois do SAVE pelo menu, o jogo reabriu na versão conjunta. O teste percorreu os ramais, voltou à escada, gravou e reiniciou. O jogador saiu pela direita, voltou ao vestíbulo e deu um passo para a esquerda. Nas duas edições, a conferência dos 484 blocos de cada sala passou após o Continue e a reentrada. As aproximações submersas a partir da superfície ficam fora do roteiro. As 15 salas associadas a gerações posteriores contam apenas como percursos.

A Moon-Dream Cave continua em 92.36. Cresselia e Darkrai foram capturados nas duas ordens e a saída devolveu o jogador à praia. Shaymin permanece em Cerulean. Foram conferidas as indicações AREA, os bloqueios e três partidas antigas por edição. A ligação provisória ao norte de Lavender fica fora da distribuição.
