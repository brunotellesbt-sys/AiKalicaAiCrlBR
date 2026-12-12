# Da 17ª à 22ª insígnia · Gen 1–4

Nas duas ordens testadas, a quarta vitória nos portos abriu o ginásio que recusara a entrada. Os reencontros aconteceram em Pallet, Dewford e Fuchsia, independentemente de qual líder concedeu cada insígnia. **A 22ª liberou a verificação da história no navio.** O guarda ainda exigiu o resgate de Sootopolis nas quatro partidas.

A IA 6 usou a variante `campanha` do [#183](../../../mods/hoenn/gen1-4-rival-team-fix/README.md) na Normal e na Hard. A [correção das pistas de Eren](../../../mods/hoenn/gen1-4-wishstar-clue/README.md) foi feita depois desta série e tem provas e hashes próprios.

## Duas ordens por edição

| Insígnias | Red com origem em Kanto | May com origem em Hoenn |
| --- | --- | --- |
| 17 | Slateport indicou [Lavender Port](lavender.png). Vitória sobre May no estaleiro da Rota 12. | Fallarbor indicou [Slateport](slateport.png). Vitória sobre Red no cais da cidade. |
| 18 | Candice em Slateport | Bugsy em Fallarbor |
| 19 | Morty em Lavender e Leaf em Pallet, com cinco Pokémon | Whitney em Lilycove e Brendan em Pallet, com cinco Pokémon |
| 20 | Bugsy em Fallarbor e Brendan na Rota 107, com cinco Pokémon | Candice em Slateport e Leaf na Rota 107, com cinco Pokémon |
| 21 | Whitney em Lilycove e Leaf na Rota 19, com seis Pokémon | Morty em Lavender e Brendan na Rota 19, com seis Pokémon |
| 22 | Oak e nova visita ao compartimento do navio | Oak e nova visita ao compartimento do navio |

A fala do guarda mudou de [faltam insígnias](navio-21.png) para [ajude Luffy em Sootopolis](navio-22.png). Os oito encontros dos viajantes já constavam da bateria inicial. A passagem pelo quarto porto terminou com `0x6D4F` em SaveBlock2 + `0x9A`. Os reencontros gravaram `0x6D61`, `0x6D63` e `0x6D67` em `0x407F`. Porygon permaneceu em zero em `0x4083`.

| Edição e origem | Vitórias | Derrotas | SAVE e Continue após combate |
| --- | ---: | ---: | ---: |
| Normal · Kanto | 9 | 0 | 9 |
| Normal · Hoenn | 9 | 0 | 9 |
| Hard · Kanto | 9 | 5 | 14 |
| Hard · Hoenn | 9 | 1 | 10 |
| **Total** | **36** | **6** | **42** |

As derrotas mantiveram as insígnias e os registros dos rivais. Na Hard, Red venceu Bugsy na sexta tentativa, chamando [Dragonite com Fire Punch](bugsy.png) logo após a queda de Garchomp. May venceu Candice na segunda tentativa, com Tyranitar como único sobrevivente e 46 PS. Os cinco líderes entregaram suas insígnias em cada uma das quatro sequências.

## Dewford e o peso das reservas

Na série de Dewford, o mesmo Marshtomp de nível 35, com 60/100 PS, venceu **6 de 6** com cinco companheiros de níveis 4, 10, 6, 8 e 9. Com as cinco reservas já nocauteadas também venceu **6 de 6**. Sozinho perdeu **6 de 6**. Os 100 bytes do Pokémon inicial eram idênticos. A média inteira da equipe caiu de 35 para 12 com as reservas. A equipe de Brendan mudou de nível e de estágio evolutivo. Veja a primeira rodada da Hard [com reservas](marshtomp.png) e [sozinho](solo.png).

| Primeiro Pokémon | Média | Níveis observados do rival | Vitórias Normal | Vitórias Hard |
| --- | ---: | --- | ---: | ---: |
| Blastoise | 50 | 45–52 | 3/3 | 0/3 |
| Dragonite | 50 | 45–52 | 3/3 | 0/3 |
| Lapras | 50 | 45–52 | 2/3 | 0/3 |
| Swampert | 27 | 22–29 | 2/3 | 2/3 |
| Venomoth | 27 | 22–29 | 3/3 | 0/3 |
| Marshtomp e cinco reservas | 12 | 7–14 na Normal, 7–13 na Hard | 3/3 | 3/3 |
| Marshtomp e as cinco reservas nocauteadas | 12 | 7–14 | 3/3 | 3/3 |
| Marshtomp sozinho | 35 | 30–37 | 0/3 | 0/3 |
| **Total** | | | **19/24** | **8/24** |

O [cálculo da média](../../../tools/hoenn/wild.c) inclui os membros da equipe que não são ovos. A [regra de níveis](../../../tools/hoenn/prepare_live_gym_levels.py) usa a média menos cinco até a média mais dois para os rivais. Os líderes recebem de menos um a mais cinco. A composição pode facilitar o combate mesmo na Hard. A variante com as reservas nocauteadas manteve o benefício de enfrentar níveis menores mesmo com um único Pokémon apto a lutar. Só Marshtomp atacou nas 18 lutas desse grupo. As amostras medem essas partidas e escolhas de golpes. A [série da IA 2 no #186](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/blob/4e910deeafed52fef57a5f8f0ba21e959318e781/Aqui/provas-ia2-gen1-4/campanha-portos/README.md) também identificou o efeito com Swampert nos três reencontros. A regra de níveis permanece inalterada.

## O quarto duelo nos quatro portos

Para separar o efeito da média do número de integrantes, fizemos mais 48 lutas. Cada porto foi o último do circuito em uma cópia com 20 insígnias. Nas duas variantes, Red enfrentou Leaf (1307) com Marshtomp nível 35 e 60/100 PS. Em ambas, os cinco companheiros estavam nocauteados. O teste trocou apenas os cinco registros completos pelas respectivas versões evoluídas da bateria da IA 2 e zerou os PS dessas reservas. O verificador confere a personalidade e o treinador de origem dos cinco, reconstrói os oito saves e compara byte por byte.

| Reservas sem PS | Média da equipe | Níveis de Leaf | Normal | Hard |
| --- | ---: | --- | ---: | ---: |
| Níveis 4, 10, 6, 8 e 9 | 12 | 7–14 | 12 vitórias em 12 | 12 vitórias em 12 |
| Níveis 24, 26, 31, 22 e 28 | 27 | 22–29 | 0 vitórias em 12 | 0 vitórias em 12 |

Vermilion, Slateport, One Island e Lavender tiveram o mesmo resultado nas três esperas de 0, 31 e 67 quadros por edição. Somente Marshtomp escolheu golpes. Cada vitória completou o circuito e cada derrota manteve o porto pendente. As tentativas são independentes, sem SAVE após a luta. [Lavender na Hard com as reservas fracas](lavender-baixas.png) · [Mesma luta com as evoluídas](lavender-evoluidas.png) · [Controles e adversários dos quatro portos](portos.json.gz)

**Próxima decisão de balanceamento.** Um jogador pode facilitar um duelo incluindo companheiros fracos que já caíram. Antes de alterar a regra, testar seis Pokémon de níveis próximos em campanha contínua e medir como o rival reage a baixas durante o percurso. Excluir os nocauteados da média também permitiria reduzir a dificuldade deixando cair um integrante forte.

## Método e limites

- As quatro sequências partem de cópias da [equipe competitiva do PWT](../../provas-ia2-gen1-4/pwt-gen1-equipe-regular/PWT-time-competitivo.sav), com seis Pokémon preparados no nível 50. A preparação fixou herói, origem, texto FAST, três vitórias de porto e os marcadores iniciais de líderes e insígnias. Começamos com oito de Kanto, seis de Hoenn e três extras. A equipe já tinha atributos, itens e golpes de competição.
- O mGBA usou fast-forward. Para encurtar o percurso, o teste posicionou o jogador no Continue junto a portas, líderes, rivais, enfermeira e guarda. Comandos do jogo fizeram as entradas, curas, batalhas e gravações. Após a preparação, cada sequência carregou o último SAVE, inclusive nas derrotas. O teste preservou o ganho natural de experiência. Faltam as campanhas desde o início, com deslocamentos, interiores e treinamento normal.
- As 48 lutas adicionais em Dewford usaram cópias de três saves — [qualificatória](../saves/normal-frontier-qualificatoria.sav), [equipe evoluída com doces](../../provas-ia2-gen1-4/pwt-equipe-evoluida/antes-eren4.sav) e [chegada a Slateport](../../provas-ia2-gen1-4/frontier-campanha/hard-chegada-slateport.sav). O teste trocou os lugares dos integrantes inteiros e preparou duas cópias adicionais de Marshtomp. Em uma, zerou apenas os PS das cinco reservas. Na outra, retirou as reservas. Cada tentativa reiniciou a mesma bateria com espera de 0, 31 ou 67 quadros antes de virar para o rival 1324. Não houve gravação dessas partidas avulsas.
- O controle automatizado escolheu golpes por potência, precisão, atributos, tipo e PP. Na revanche contra Bugsy, ajustamos a escolha do substituto após o nocaute. Duas execuções interrompidas no menu de substituição contra Morty ficaram fora da contagem. O controle passou a conferir a posição e os PS do substituto.

[Partidas e checkpoints](partidas.zip) · [Controles, equipes e resultados](mgba.json.gz) · [Verificador](verificar.py)

Execute na raiz do repositório com Python 3. O verificador lê os dados preservados, confere os setores de save usados, a geração anterior, equipes, comandos, resultados, portas e retomadas. Para repetir uma luta manualmente, abra a bateria anterior na campanha do #183 e vá ao ponto indicado em `start.map`.

```sh
python3 -B Aqui/ia6-kanto/progressao-17-22/verificar.py
```
