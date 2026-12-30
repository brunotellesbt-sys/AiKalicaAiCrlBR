# IA B · Ginásios extras e desníveis

[Relatório, tabelas e reprodução](../../../Aqui/revisao-b/README.md) · [Normal](../../../Aqui/revisao-b/Normal.zip) · [Hard](../../../Aqui/revisao-b/Hard.zip)

## Caso 11 · Oito salas

A [galeria do #345](../ginasios-unicos/README.md) compara cada planta sem decoração, os mapas completos e as câmeras de jogo. A primeira correção do [piso de Fallarbor no ponto da foto 11](../../../Aqui/provas-gen1-4/ia4/plantas-235/11.png) ocorreu no #247. A comparação abaixo mostra a entrada antes e depois do redesenho do #345. A sala da direita continua nas duas ROMs auditadas.

![Ginásio de Bugsy antes e depois do redesenho do bosque](../ginasios-unicos/fallarbor-entrada.png)

## Caso 14 · Quatro retornos prioritários

À esquerda aparece a grade anterior ao nivelamento do #290, recuperada pela camada `gen1-4-sem-bases` da Normal, SHA-256 `18d40bdc`. À direita aparece a Normal do #364, `80f1b6e1`. O mGBA usou a mesma posição inicial em cada par. As mudanças de terreno pertencem ao histórico do jogo. Esta revisão acrescenta as provas de ida, SAVE, reinício, Continue e volta.

![Rota 104 em (29,51) e Rota 15 em (71,8)](rotas.png)

[Original da Rota 104](originais/104.png) · [Original da Rota 15](originais/15.png)

![Shoal Cave na maré baixa em (19,3) e Battle Frontier em (28,8)](caverna.png)

[Original de Shoal Cave](originais/shoal.png) · [Original da Battle Frontier](originais/frontier.png)

As imagens da direita estão no ZIP Normal, com os nomes `104-inicio.png`, `15-inicio.png`, `shoal-inicio.png` e `frontier-inicio.png`. Cada edição também contém as capturas após a volta. As comparações foram montadas por [antes_depois.py](../../../tools/antes_depois.py).
