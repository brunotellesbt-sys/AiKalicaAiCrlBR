# IA 2 · Primeiras partidas Gen 1–4

30/11/2026. Branch `work/ia2-gen1-4-hoenn`, base `4037467729fa85b9c874db672a09b169393efe98`. As duas partidas começaram pelo menu NEW GAME, com Red em Littleroot e Mudkip como inicial. Usei mGBA 0.10.5 com entradas por quadro, fast-forward durante os trechos repetitivos e a opção de texto FAST do próprio jogo. Os confrontos registrados foram jogados com controles, sem cheats ou reforço da equipe.

| Edição | SHA-256 da ROM publicada | Ponto alcançado na partida |
| --- | --- | --- |
| Gen 1–4 Hard | `cdbe7d577e0239722542bd0ccbe2cc164f0dcf5fac12e3834d965d0c95901bda` | Vitória sobre May na Rota 103, 0 insígnias. |
| Gen 1–4 Normal | `a43b89a54f5905cf774c3b14210a524405dcce03f75e7e0b9e41f34b030ba217` | Resgate de Birch e entrega de Mudkip. Partida local de comparação da abertura. |

## Confrontos observados

| Caso | Equipes | Resultado |
| --- | --- | --- |
| Hard, resgate de Birch | Mudkip Nv. 5 × Zigzagoon Nv. 2 | Tackle e Water Gun. Mudkip terminou com 19/20 PS. O primeiro turno rodou a 4×. |
| Normal, resgate de Birch | Mudkip Nv. 5 × Zigzagoon Nv. 2 | Tackle e Water Gun. Mudkip terminou com 20/20 PS. O adversário usou Growl. |
| Hard, May na Rota 103 | Mudkip Nv. 5 × Treecko Nv. 1 | Vitória em dois Tackles. Bullet Seed acertou três vezes e tirou 10 PS. Mudkip terminou com 10/20 PS. |

O Treecko de nível 1 é compatível com a escala documentada para treinadores fora de ginásios. A camada `live-gym-levels` usa `JourneyWildLevel()`, que permite níveis 1 a 7 com uma equipe de média 5. Um confronto ilustra o efeito da escala e da cobertura de golpes. Para propor um ajuste, ainda falta observar a variação em outras tentativas e comparar com a Normal. [Regra de nível](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/blob/4037467729fa85b9c874db672a09b169393efe98/tools/hoenn/prepare_live_gym_levels.py) · [Fórmula](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/blob/4037467729fa85b9c874db672a09b169393efe98/tools/hoenn/wild.c)

Na Hard, atravessei as rotas 101 e 103 com a equipe de campanha. Registrei Drifloon no nível 7 e no nível 5 e Volbeat no nível 1. Usei o Centro Pokémon de Oldale antes do duelo com May. Mudkip recebeu um apelido durante a sequência de entradas no laboratório, como aparece nas capturas. [Abertura do duelo](provas-ia2-gen1-4/may-vs-mudkip.png) · [Bullet Seed](provas-ia2-gen1-4/may-turn1-outcome.png) · [Três acertos](provas-ia2-gen1-4/may-turn2-ready.png) · [Vitória](provas-ia2-gen1-4/may-done-outcome.png)

## Fast-forward e texto FAST

O teste comparou três repetições por velocidade no diálogo e duas no deslocamento, em cada ROM. O núcleo nativo foi cadenciado à taxa real do GBA de 59,73 quadros/s e a 4× dessa taxa. A medida é de tempo de relógio do emulador sem interface gráfica ou sincronização de áudio. O tempo de decisão do jogador depende de quem está jogando.

| Medida nas duas edições | Padrão | Acelerado | Redução |
| --- | ---: | ---: | ---: |
| Trecho de 600 quadros do diálogo e entrega na casa da mãe | 10,05 s a 1× | 2,51 s a 4× | 75% |
| Deslocamento de Littleroot até a Rota 101, 600 quadros | 10,05 s a 1× | 2,51 s a 4× | 75% |
| Renderização da fala “I have a gift to help you on your journey!” | 189 quadros em MID | 51 quadros em FAST | 73% |

O ensaio de texto acionou a mesma fala com um toque de A e contou quadros até completar a região dos pixels da fala. As imagens finais coincidiram em MID e FAST. A 1×, isso equivale a cerca de 3,16 s e 0,85 s. O ajuste FAST persistiu nas duas partidas após SAVE pelo menu, reinício do núcleo e Continue. [Temporização e hashes](provas-ia2-gen1-4/velocidade-texto.json) · [FAST na Hard após Continue](provas-ia2-gen1-4/hard-fast-retained.png) · [FAST na Normal após Continue](provas-ia2-gen1-4/normal-fast-retained.png)

No deslocamento, as duas velocidades chegaram ao mesmo ponto em cada edição. Algumas repetições tiveram pequenas diferenças de cor nos canais verde e azul. Os hashes RGB variaram nessas repetições, enquanto o canal vermelho coincidiu em todos os quadros finais de cada edição. [Medições e entradas](provas-ia2-gen1-4/velocidade-deslocamento.json) · [Chegada Hard](provas-ia2-gen1-4/rota101-hard-4x.png) · [Chegada Normal](provas-ia2-gen1-4/rota101-normal-4x.png)

## Saves de retomada

As baterias foram gravadas pelo menu do jogo e reabertas num núcleo mGBA recém-iniciado. Para usar uma cópia em outro emulador, dê a ela o mesmo nome da ROM correspondente, com a extensão `.sav`.

- **Hard.** [Save após May](provas-ia2-gen1-4/Route103-Hard.sav) · [Continue na Rota 103](provas-ia2-gen1-4/route103-continue.png) · [Mudkip com 10/20 PS após Continue](provas-ia2-gen1-4/route103-party-after-continue.png) · [Save anterior em Littleroot](provas-ia2-gen1-4/Littleroot-Hard.sav)
- **Normal.** [Save em Littleroot após Birch](provas-ia2-gen1-4/Littleroot-Normal.sav) · [Continue em Littleroot](provas-ia2-gen1-4/normal-littleroot-continue.png) · [Vitória sobre Zigzagoon](provas-ia2-gen1-4/normal-enemy-fainted.png)

O próximo marco da campanha Hard é retornar ao laboratório e avançar para a primeira insígnia. Os confrontos de Eren, Luffy e PWT com equipes de campanha das duas dificuldades ficam para os marcos correspondentes. A candidata comum e a publicação são da IA 1. [Plano das seis IAs](PLANO-SEIS-IAS-GEN1-4.md)
