# IA 5 · Lavender, capturas alternativas e embarque nas ilhas

**Normal e Hard, Gen 1–4.** Na campanha do #183, a Pokédex ainda indicava água retirada em Lavender. A correção afeta somente a tabela AREA. Nas mesmas candidatas, a captura de Mewtwo, Mew ou Deoxys em um local bloqueou a segunda captura no outro, nas duas ordens. Os roteiros de entrega de itens e as entradas das câmaras continuam iguais.

[Prova Normal](Normal.json) · [Prova Hard](Hard.json) · [Montador, BPS e instruções](../../../mods/hoenn/gen1-4-lavender-habitats/README.md) · [Teste no mGBA](provas.py)

## Onde procurar Wailmer e Wailord

O cruzamento das 1.836 casas retiradas pelo recorte com a tabela nativa localizou quatro pontos antigos por espécie. O inventário dos 19 mapas desconta também as enseadas sem saída e os nadadores remanejados pela [IA 3](../../provas-gen1-4/ia3/lavender-v10/README.md). O teste abriu a AREA de ambas as espécies pelo menu e leu as posições que o jogo desenhou antes e depois. Cada uma passou de **32 para 29 marcadores**. A correção conservou os outros 28 pontos de cada espécie.

| Mapa da indicação antiga | Ponto do Atlas | Resultado para as duas espécies |
| --- | --- | --- |
| JourneyAtlasSea081 | (88, 54) | Retirado. O mapa ficou sem água de Surf utilizável. |
| JourneyAtlasSea099 | (81, 56) | Retirado pelo mesmo motivo. |
| JourneyAtlasSea115 | (74, 58) | Retirado pelo mesmo motivo. |
| JourneyAtlasScene021 | (75, 59) | Corrigido para (75, 60), sobre a faixa de Surf preservada. |

[Antes e depois dos 19 mapas na Normal](mapas-Normal.json) · [Antes e depois na Hard](mapas-Hard.json)

Em cópias da [bateria de Surf da IA 3](../../provas-gen1-4/ia3/fechamento/partidas.zip), o jogador começou em (2, 5) de Scene021. O teste preparou o total de insígnias de Kanto e Hoenn e leu a fase devolvida pelo jogo. Em seguida, nadou entre x = 1 e x = 4, recusou a renovação do Repel e aguardou o encontro aleatório. Todos os combates começaram dentro de (75, 60) no Atlas.

| Insígnias preparadas | Fase | Encontro observado em cada edição | Passos | Casa local |
| ---: | ---: | --- | ---: | --- |
| 0 | 0 | Wailmer | 262 | (2, 5) |
| 6 | 1 | Wailmer | 266 | (4, 5) |
| 12 | 2 | Wailord | 377 | (1, 5) |

Cada linha mostra uma amostra por edição. O teste de fase zero começou na água e não comprova acesso a Surf sem insígnias. A tabela de encontros e as chances de cada espécie permanecem intactas.

## Uma captura por espécie

Cada ordem começou com uma cópia independente do [save de 24 insígnias da IA 2](../../provas-ia2-gen1-4/24-insignias/). O teste posicionou o jogador perto dos dois eventos e forneceu uma Master Ball. Os controles iniciaram a batalha, capturaram o Pokémon, salvaram pelo menu e abriram Continue depois de reiniciar o emulador. A verificação leu a espécie do adversário e o registro de captura na Pokédex. No evento original, o teste comparou a mensagem de recusa com a da ROM. Na câmara, conferiu a ausência do ator.

| Espécie | Câmara primeiro → resultado no evento original | Evento original primeiro → resultado na câmara |
| --- | --- | --- |
| Mewtwo | Genesis Cave → recusa em Cerulean Cave B1F | Cerulean Cave B1F → sala vazia em Genesis Cave |
| Mew | Genesis Cave → recusa em Faraway Island | Faraway Island → sala vazia em Genesis Cave |
| Deoxys | Rusturf Tunnel → recusa em Birth Island | Birth Island → sala vazia em Rusturf Tunnel |

**Fuga e nocaute.** Nos seis locais por edição, fugir permitiu uma nova batalha ao voltar. Depois de nocautear, salvar e reabrir, a Pokédex continuou sem captura. As três câmaras permitiram nova tentativa. Os três eventos originais permaneceram sem o ator na revisita imediata e foi possível batalhar na câmara correspondente. Para controlar o resultado da luta, o ensaio restaurou os PP e aumentou atributos temporários do aliado em batalha.

**Rotina pós-Liga.** Outra cópia de cada save após nocaute executou diretamente o script do Hall da Fama da região. Em Hoenn, a rotina `0x08389F63` limpou as flags de derrota de Mew e Deoxys e as duas batalhas reabriram. Em Kanto, `0x08389FA7` manteve a flag `0x1A38` e Mewtwo continuou ausente em Cerulean. O teste isolou esses scripts. A prova adicional abaixo percorreu a Liga de Kanto.

### Mewtwo após o primeiro título de Kanto

Nas duas edições, o save de 24 insígnias começou sem o título de Kanto. Depois do nocaute em Cerulean, o jogador foi posicionado no Centro Pokémon do Planalto Índigo. Dali até o Hall da Fama, os controles atravessaram as portas e venceram Lorelei, Bruno, Agatha, Lance e Blue. O ensaio restaurou a equipe entre as batalhas e reforçou os atributos e os PP de Ice Beam do aliado durante as lutas.

A gravação automática do Hall da Fama foi reaberta após reiniciar o emulador. O título permaneceu registrado e a espécie nº 150 continuou sem captura. Nas revisitas com posição preparada, **Mewtwo permaneceu ausente em Cerulean e abriu batalha em Genesis Cave**. Essa prova cobre a primeira vitória em Kanto. A recuperação depois de outros títulos não foi avaliada. Preservar a alternativa de Genesis Cave ao revisar os acessos.

[Percurso da Liga](liga.py) · [Normal](liga-Normal.json) · [Hard](liga-Hard.json)

## De Lilycove até as ilhas e de volta

Com a balsa ativa, os saves de teste receberam o S.S. Ticket, o item da viagem e a autorização correspondente. O teste começou diante da atendente em Lilycove. A viagem de barco, a caminhada, a sequência do triângulo ou a perseguição de Mew, a captura, o SAVE, o Continue na ilha e o retorno de barco até a atendente foram feitos pelos controles. A Pokédex conservou a captura ao voltar. As duas viagens passaram nas duas edições.

| Item | Autorização do evento | Primeira apresentação | Viagem |
| --- | --- | --- | --- |
| AuroraTicket (730) | `0xBCB` | `0x1AF` | Lilycove → Birth Island de Hoenn → Deoxys → Lilycove |
| Old Sea Map (731) | `0xBCC` | `0x1B0` | Lilycove → Faraway Island → Mew → Lilycove |

Para cada viagem, três controles retiraram um requisito por vez. Sem S.S. Ticket, sem o item especial ou sem a autorização, a primeira apresentação não ocorreu. O estado do bilhete permaneceu em zero e o teste saiu do diálogo em Lilycove. Não foi testado o embarque por Vermilion.

**Atualização após o #191.** A [IA 4](../../provas-gen1-4/ia4/deoxys/README.md) confirmou a entrega do AuroraTicket com a autorização, a nova tentativa após liberar espaço e a saída de saves antigos de Rusturf. A [IA 5](../bilhetes/recuperacao.md) testou os embarques em Lilycove e Vermilion com o bilhete de Mossdeep. O Old Sea Map continua sem fornecedor confirmado na campanha. [Roteiros](../../roteiros-gen1-4/eventos-originais.md)

## Compatibilidade com os interiores

Em ambas as edições, a AREA da campanha do #183 e a da composição com [os interiores do #184](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/pull/184) em `8074c42` mantiveram os pontos de Jirachi (138, 94), Heatran (48, 75), Cresselia e Darkrai (182, 72) e Shaymin (68, 14). O teste sobre o #184 cobriu a AREA das sete espécies, incluindo Wailmer e Wailord. Os testes de Surf, das ilhas e das capturas alternativas usaram a composição do #183.

[AREA no #184 Normal](interiores-Normal.json) · [AREA no #184 Hard](interiores-Hard.json)

A IA 1 integrou a migração de saves do #180 e a correção de Lavender no #188. A troca futura das entradas de Moon-Dream Cave e Gratitude Grotto exigirá nova verificação das coordenadas.
