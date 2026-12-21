# L2 · Curva de Cinnabar

[Normal](Normal.zip) · [Hard](Hard.zip) · [Comparação](../../docs/design/curva-cinnabar/README.md) · [Montagem](../../mods/hoenn/gen1-4-curva-cinnabar/README.md)

Em cada edição, o teste prepara as posições iniciais e usa os controles no mGBA. Nos dois lados, o save do #330 volta pelo Continue, o jogador ocupa a casa liberada em Surf, testa o bloqueio para cima e para a direita, salva, reinicia e retorna. O teste a pé vai de (20,0) a (23,2) e volta. Cada ZIP traz os originais, quatro baterias e o registro das direções e hashes.

A triagem [a leste](leste.json) passou sem alertas. A triagem [ao norte](norte.json) sinaliza a água bloqueada em (23,48) na Rota 21 Sul. Ela fica além da diagonal entre (22,48) e (23,49). A partir de (22,49), o mGBA confirmou que as duas pedras impedem o avanço. Mantivemos água de fundo em (23,48) para preservar a fileira única.
