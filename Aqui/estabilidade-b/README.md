# IA B · Primeira entrega do aviso #376

[Surf no #403 · Rota 6, canal de Celadon, Vermilion, Rota 11 e Rota 129](surf-403/README.md)

[Cinnabar e AREA · Partida nova e decisão sobre os 119 registros](inicio-cinnabar/README.md)

[Torre e habitats no #385 · Provas das duas edições e planilha das 493 espécies](fechamento-385/README.md)

[Segunda entrega após #381 · 20 divisas, eventos e regras de integração](expansao/README.md)

[Normal](Normal.zip) · [Hard](Hard.zip) · [Roteiro e limites da medição](../../tools/stability/README.md) · [Código do monitor](../../tools/stability/run.py)

Base de integração do #379, com a correção de Lavender do #378. O par final contém [a realocação da mochila](../../mods/hoenn/gen1-4-reserva-mochila/README.md) e os [nadadores](../visao-surf/README.md). O tratamento da memória temporária já vem do #375.

| Prova no mGBA | Normal | Hard |
|---|---:|---:|
| ROM final, prefixo SHA-256 | 18373ea9 | f0b3fae8 |
| Falhas reproduzidas com cinco buffers no #374 | 5 | 5 |
| Dessas, telas de falta de memória | 2 | 2 |
| Travessias finais em oito pares, 30 por par | 240 | 240 |
| Buffers pendentes no campo ao final de cada travessia | 0 | 0 |
| Sessão combinada, travessias extras | 4 | 4 |
| Aberturas e fechamentos de menu | 30 | 30 |
| Batalhas vencidas e retorno ao campo | 10 | 10 |
| SAVE, reinício e Continue com os dois slots válidos | 5 | 5 |
| Pico de bytes ocupados na sessão combinada | 87.844 | 87.844 |
| Mínimo de bytes livres na sessão combinada | 27.260 | 27.260 |
| Bytes livres após cada uma das dez batalhas | 104.224 | 104.224 |

A regressão histórica em Sea120–Sea124 e Sea440–Sea441 exibiu a mensagem de AllocInternal na quinta troca. Sea472–Coast28, Sea482–Coast28 e Sea040–Sea046 falharam na posição. Os controles foram Sea495–Coast01, Sea000–Coast07 e Sea040–Coast23. Cada ZIP guarda as posições, as amostras, os comandos, os hashes completos e as cinco telas históricas.

Durante a sessão combinada, houve até dois buffers transitórios e uma leitura durante a limpeza do heap por edição. O cabeçalho voltou a ser válido na amostra seguinte. Os dez encontros terminaram com a mesma quantidade livre e as vitórias persistiram. Na preparação, uma chamada do PokéNav interrompia o roteiro de travessias com a bateria de Lilycove. A sessão combinada abre os menus depois de quatro cruzamentos. As séries de 30 usam a bateria de 24 insígnias.

Esta execução cobre os casos indicados. A campanha completa, as demais reservas de memória e a exigência do check na proteção de main seguem fora da prova.
