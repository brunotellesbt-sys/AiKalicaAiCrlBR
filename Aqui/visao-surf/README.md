# Ativação pelo movimento do jogador

[Normal](Normal.zip) · [Hard](Hard.zip) · [Galeria](../../docs/design/visao-surf/README.md) · [Lista de eventos](../../mods/hoenn/gen1-4-visao-surf/guardas.tsv)

Cada arquivo traz os hashes em `roms.json`, as capturas originais e `ativacao.txt`. Em cada linha aparecem o ID, edição, rota, x, y, direção, alcance, posição inicial, alvo, posição efetiva, posição do nadador após a aproximação e estado do controle. `False` indica que o evento assumiu o controle para iniciar a conversa. As imagens de `old/` usam a base do #379, com a mochila realocada nas vistas da galeria.

No mGBA, partir de uma cópia da bateria de Lilycove da mesma edição, com texto rápido e Repel. Posicionar por warp na casa de partida indicada no registro, em Surf. Dar um passo lateral para o alvo no limite da visão, sem apertar A. O nadador se aproxima e para na casa adjacente. Foi conferido o disparo dos 13 que estavam de costas e dos dois antes isolados, 1947 e 1954. Dez batalhas também foram jogadas até a vitória na [sessão combinada](../estabilidade-b/README.md).
