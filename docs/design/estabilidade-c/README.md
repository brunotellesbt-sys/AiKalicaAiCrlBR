# Galactic · derrota, retorno e conclusão

As imagens comparam momentos da mesma ROM do #375, à esquerda antes da ação e à direita depois. Este PR acrescenta a verificação de progresso. Os gráficos do jogo permanecem iguais.

**Normal · Primeiro recruta.** Na tentativa preparada resta 1 PS. Após a derrota e o Continue, a equipe volta recuperada para a revanche.

![Primeira tentativa e revanche](revanche.png)

**Hard · Último requisito.** Com 17 vitórias, Cyrus exige o último recruta. Com 18, inicia o confronto.

![Falta um recruta e início da cena](requisito.png)

**Normal · Celas.** Antes do confronto e depois de concluir, salvar, reiniciar e voltar à mesma posição.

![Celas antes da missão e na revisita](celas.png)

[Roteiro, hashes e limites](../../../Aqui/estabilidade-c/README.md) · [Originais da Normal](../../../Aqui/estabilidade-c/Normal.zip) · [Originais da Hard](../../../Aqui/estabilidade-c/Hard.zip)

As duplas em `prisao/` usam `derrota-luta` e `recruta-1570-luta`, `falta-1-fala` e `liberado-fala`, `liberado` e `revisita`. O [gerador do #319](../../../tools/antes_depois.py) amplia os PNGs de 240 × 160 em 2× sem suavização, com 5 px de separação.
