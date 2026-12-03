# Fechamento da IA 2 nas duas edições Gen 1–4

Estas candidatas aplicam à base `phione-frontier` os reparos da prisão Galactic, do embarque local no S.S. Tidal e do retorno da praça da Frontier. A IA 2 usou os mesmos dois binários para testar os viajantes, o torneio e o pós-jogo no mGBA 0.10.5. A publicação da versão comum no player cabe à IA 1.

| Edição | BPS para aplicar sobre o GBA da base | SHA-256 do GBA testado |
| --- | --- | --- |
| Normal | [Patch Normal](Pokemon-Journey-Gen1-4-Normal.bps) | `3c7809ba90519be42b59e173eac277b263fec065977c4a0bac3cdffc0fbfeaab` |
| Hard | [Patch Hard](Pokemon-Journey-Gen1-4-Hard.bps) | `5fb5648ec83ace101f9d75c163ed0408cc8d0a4a65789f3bc93a958e9d1c4435` |

O manifesto identifica o SHA de entrada de cada edição. Aplique apenas o BPS correspondente à sua ROM. Para reproduzir os arquivos, use `python3 tools/hoenn/prepare_gen1_4_postgame_repairs.py --parent phione-frontier --base-dir PASTA_DOS_GBAS --output PASTA_DOS_PATCHES --rom-dir PASTA_DE_TESTE`. Os GBAs de entrada devem se chamar `Pokemon-Journey-Gen1-4-Normal.gba` e `Pokemon-Journey-Gen1-4-Hard.gba`. O modo original do gerador continua produzindo os dois BPS do PR #135 byte a byte. [Manifesto das candidatas](builds.json) · [Base integrada](../phione-frontier/README.md)

## Luffy na Rota 106 com duas insígnias

| Equipe ao entrar na rota | Vitórias na Normal | Vitórias na Hard | Níveis observados no Solrock e no Lotad |
| --- | ---: | ---: | --- |
| Wartortle 25, 72 PS, sem reservas. Insígnias de Brock e Misty | 2/6 | 0/6 | Solrock 20–27, Lotad 20–27 |
| Marshtomp 16, 50 PS, e Paras 4, 18 PS. Insígnias de Roxanne e Wattson | 5/6 | 4/6 | Solrock 6–10, Lotad 7–11 |

Parti do save da IA 6 após Misty, curei Wartortle em um Centro Pokémon e usei um atalho para deixá-lo em Dewford. A outra equipe saiu pela porta da Granite Cave com o save da campanha de Hoenn. As duas chegaram à Rota 106 pelos controles. Para cada equipe, reabri a mesma bateria seis vezes por edição, com relógio fixo e esperas de 0, 37, 89, 155, 223 e 301 quadros antes da travessia. Em todos os pares, Normal e Hard sortearam os mesmos níveis. Usei texto FAST e fast-forward. Os golpes foram escolhidos pelo mesmo critério de tipo, força e PP, sem itens de batalha nem bônus temporários. As duas baterias trazem Surf da preparação anterior. [Save de Misty](../../../Aqui/ia6-kanto/saves/normal-insignia-de-misty.sav) · [Wartortle em Dewford](provas/kanto-apos-misty-em-dewford.sav) · [Marshtomp e Paras na Granite Cave](../../../Aqui/provas-ia2-gen1-4/luffy-rota106/Granite-Cave-antes-Luffy.sav)

**Mantive o primeiro Luffy e o requisito de duas insígnias.** A Hard foi mais exigente nas duas equipes. Marshtomp e Paras venceram quatro dos seis confrontos na Hard. Wartortle sozinho chegou mais forte e também enfrentou adversários de níveis mais altos. Espécie, golpes, reserva e média de níveis mudam entre as duas equipes. Os seis pares por equipe permitem comparar o mesmo confronto entre edições, sem estimar a taxa de vitória de todos os jogadores. Depois de uma vitória em cada edição, o Continue preservou a marca de Luffy e foi possível reatravessar a divisa sem repetir a luta. [Resultados por tentativa](provas/resultados.json) · [Golpes e PS por turno](provas/turnos.json.gz) · [Vitória Normal](provas/luffy-vencido-normal.sav) · [Vitória Hard](provas/luffy-vencido-hard.sav)

## Quando as campanhas enfrentaram os viajantes

| Encontro | Insígnias para liberar | Insígnias no teste jogado com a equipe de Hoenn | O que os saves da campanha de Kanto comprovam |
| --- | ---: | ---: | --- |
| Eren 1, Rota 4 | 1 | 1 | Vitória já gravada com 1 |
| Luffy 1, Rota 106 | 2 | 2 | Ainda pendente após Erika com 3. Na cópia pós-Misty, vitória neste reteste com 2 |
| Eren 2, Rota 112 | 5 | 5 | Vitória já gravada no save da Frontier com 22 |
| Luffy 2, Rota 13 | 7 | 7 | Vitória já gravada com 22 |
| Luffy 3, convés do Abandoned Ship | 11 | 11 | Vitória já gravada com 22 |
| Eren 3, Rota 17 | 13 | 13 | Vitória já gravada com 22 |
| Luffy 4, Water Path | 15 | 15 | Vitória já gravada com 22 |
| Eren 4, Rota 123 | 20 | 20 | Vitória já gravada com 22 |

Os marcos de Hoenn vêm de cópias de campanha identificadas no diário, com atalhos de viagem. Nos 22 saves publicados de Kanto, o registro após Erika tem apenas Eren 1 (`0x0001`), e o da qualificatória já tem os oito (`0x368d`). Isso situa as sete vitórias restantes entre esses dois saves. A insígnia exata de cada vitória desse intervalo não ficou registrada. No reteste do primeiro Eren com o Wartortle 19, o encontro iniciou com uma insígnia nas duas edições. Larvitar 21 e Gible 19 venceram nas duas. A execução anterior da IA 6 havia vencido com outro sorteio. [Saves, insígnias e marcas de cada encontro](provas/resultados.json) · [Diário de Hoenn](../../../Aqui/IA2-DIARIO-GEN1-4.md) · [Diário de Kanto](../../../Aqui/ia6-kanto/README.md) · [Requisitos do jogo](../../../tools/hoenn/data/crossover-badges/progression.inc)

**Mantive a escala de Eren nas duas edições.** No quarto encontro, a equipe de Hoenn com Marshtomp 35 e cinco reservas de níveis 4 a 10 venceu nas duas dificuldades. Ao evoluir as reservas, o jogo também elevou os níveis do adversário. Na repetição com essa equipe, Eren venceu nas duas edições. Esses resultados e os dois sorteios do primeiro Eren mostram por que vale comparar a composição e os níveis das equipes em cada confronto. [Quarto Eren com as equipes de campanha](../../../Aqui/IA2-DIARIO-GEN1-4.md)

## Prisão, navio e torneio

| Percurso no mGBA | Resultado nas duas candidatas |
| --- | --- |
| Prisão Galactic antes e depois do desfecho | As três celas tinham colisão 3 antes do final e 0 depois. Entrei a pé nos três centros, salvei na cela leste e caminhei de novo após Continue a frio. |
| Lilycove → Slateport → Frontier → PWT | Mostrei o bilhete, embarquei, encontrei Scott e descansei na cabine. Salvei em Slateport e reiniciei antes de escolher a Frontier. Do cais, atravessei a praça e o Battle Dome até o PWT. O save reabriu na recepção com Scott registrado e os controles responderam. |
| Praça da qualificatória | Com cinco insígnias, o personagem atravessou a praça e voltou. Com 20 e antes da vitória, a cena apresentou os seis participantes. |
| Copa Gen 1 com a equipe evoluída de campanha | As duas edições sortearam Erika, Lorelei e Red. A equipe conseguiu 2, 3 e 2 KOs, respectivamente, e terminou o grupo com zero pontos. Após o retorno à recepção, os 600 bytes dos seis Pokémon coincidiam com o registro anterior à inscrição. |

O save inicial do navio é uma cópia do campeão de Hoenn com bilhete, posicionado junto à atendente. A viagem a partir do balcão foi pelos controles. O torneio usou separadamente o save com a equipe evoluída do PR #145. [Balcão Normal](provas/balcao-lilycove-normal.sav) · [Balcão Hard](provas/balcao-lilycove-hard.sav) · [Chegada ao PWT Normal](provas/pwt-apos-navio-normal.sav) · [Chegada ao PWT Hard](provas/pwt-apos-navio-hard.sav) · [Cela leste Normal](provas/cela-normal.sav) · [Cela leste Hard](provas/cela-hard.sav) · [Equipe inscrita](../../../Aqui/provas-ia2-gen1-4/pwt-equipe-evoluida/recepcao.sav)

**Mantive também as regras do PWT.** A equipe que chegou pela campanha foi eliminada na fase de grupos. Em outra inscrição já documentada, uma equipe competitiva preparada venceu a Copa Gen 1 nas duas dificuldades e recebeu 10 BP. A diferença entre esses dois elencos pesou mais nos resultados observados do que a troca de edição com o mesmo elenco. [Copa com equipe competitiva](../../../Aqui/provas-ia2-gen1-4/pwt-gen1-equipe-regular/comparacao.json) · [Copas com a equipe de campanha](../../../Aqui/provas-ia2-gen1-4/pwt-equipe-evoluida/comparacao.json)
