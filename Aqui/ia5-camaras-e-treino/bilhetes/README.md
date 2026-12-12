# IA 5 · Bilhetes, Southern Island e saves de Rusturf

**Atualização após o #190.** A candidata mais recente inclui a reposição para saves antigos, a entrega do AuroraTicket em Mossdeep e os testes das duas ilhas com embarque em Hoenn e Kanto. [Recuperação, viagens e 24 saves](recuperacao.md)

## Registro do #189

**Na campanha v11 do #188, a entrega do Eon Ticket podia ser perdida com a bolsa cheia.** Nas duas edições Gen 1–4, o atendente de Oldale autorizava a viagem e encerrava a distribuição sem entregar o item. A candidata conserva a entrega pendente e só autoriza a viagem depois que o item entra na bolsa.

[Prova Normal](Normal.json) · [Prova Hard](Hard.json) · [Teste no mGBA](bilhetes.py) · [Patches, hashes e reprodução](../../../mods/hoenn/gen1-4-eon-ticket/README.md)

## Como reproduzir a perda

Use uma cópia com a distribuição do Eon Ticket pendente. Suba a escada do Centro Pokémon de Oldale e fale com o atendente à esquerda do balcão do segundo andar, com o bolso de itens-chave cheio. Libere espaço, salve pelo menu, reinicie e abra Continue.

| Resultado por edição | v11 do #188 | Com o ajuste |
| --- | --- | --- |
| Primeira conversa com o bolso cheio | Não avisa sobre espaço. Consome a entrega e marca a autorização. | Avisa que a bolsa está cheia. Conserva a entrega sem autorizar a viagem. |
| Após liberar espaço e reabrir o save | Nenhum Eon Ticket e nenhuma entrega pendente. | Nenhum Eon Ticket e uma entrega pendente. |
| Voltar ao atendente | O bilhete continua ausente. | Recebe um Eon Ticket e libera a viagem. |
| Receber com espaço desde o início e conversar novamente | Um bilhete após Continue. | Um bilhete após Continue. |

A prova prepara a variável de distribuição do Mystery Gift em uma cópia do save. O atendente entrega o bilhete pelo script do jogo. O teste não simula o recebimento de um evento externo. Para reproduzir a falta de espaço, ocupou os 96 slots com cópias da Mach Bike e restaurou o conteúdo original antes de salvar. O #189 previne novas perdas. A [reposição no balcão](recuperacao.md) é posterior.

## O que a mãe entrega

Partindo do [save de campeão de Hoenn](../../provas-ia2-gen1-4/ligas-gen1-4/), o jogador desceu do quarto de Littleroot, conversou com a mãe, escolheu a cor da notícia, salvou e voltou a falar com ela após Continue. O saldo final foi **um S.S. Ticket**. O ensaio com a bolsa cheia também permitiu voltar para recebê-lo. O Eon Ticket, o AuroraTicket e o Old Sea Map continuaram ausentes e suas autorizações permaneceram desligadas. A cena com a mãe funciona sem preparar a distribuição de Oldale.

## Latias e Latios

Cada edição passou por quatro casos independentes. Após falar com a mãe e obter o Eon Ticket no balcão, o teste posicionou o jogador diante da atendente de Lilycove. Os controles iniciaram a viagem e percorreram a ilha até o encontro. As visitas às câmaras começaram junto ao Pokémon.

| Cor da notícia | Captura em Southern Island primeiro | Captura na câmara primeiro | Outra batalha ainda disponível |
| --- | --- | --- | --- |
| Vermelho, valor 0 | Latios nº 381. Câmara vazia após Continue. | Latios nº 381. A ilha recusou a segunda captura. | Latias nº 380 |
| Azul, valor 1 | Latias nº 380. Câmara vazia após Continue. | Latias nº 380. A ilha recusou a segunda captura. | Latios nº 381 |

- **Ilha primeiro.** Com seis insígnias de Hoenn e oito de Kanto, a mensagem de bloqueio apareceu. O save foi reaberto, as duas insígnias ausentes de Hoenn foram acrescentadas à cópia e a reentrada pela porta abriu a batalha. Visitar cedo não consumiu o encontro.
- **Câmara primeiro.** O [save de 24 insígnias](../../provas-ia2-gen1-4/24-insignias/) foi posicionado no quarto para a cena inicial. A captura na câmara persistiu depois de salvar e reiniciar. O teste comparou a mensagem de recusa da ilha com o texto da ROM.
- **Limites.** A prova usou uma Master Ball nas capturas. As viagens não comprovam um fornecedor de campanha para o Eon Ticket. O capítulo do cartógrafo e os encontros errantes continuam fora deste ajuste.

## AuroraTicket e Old Sea Map na v11

Na campanha do #188, com a etapa da Galactic em 7, o jogador foi posicionado na saída do ginásio de Mossdeep. Seguiu a pé até o Centro Espacial, falou com o cientista do primeiro andar e com dois personagens do segundo, incluindo o cientista que anda pela sala. Após sair, salvar e reiniciar, continuou sem AuroraTicket e sem autorização para Birth Island.

O teste procurou operandos diretos dos comandos de item e de flag no trecho entre `gStdScripts` e `gFieldEffectScriptPointers`, de `0x293408` até antes de `0x3F66A0`. Os JSONs registram os offsets encontrados. A distribuição do Eon Ticket em `0x3918AE` serve de controle positivo.

| Item | Onde o jogo confere o item | Onde confere a autorização | Entrega direta e ativação encontradas no trecho |
| --- | --- | --- | --- |
| AuroraTicket | Lilycove `0x2D7FB4` e Vermilion `0x3409DD` | `0x2D7FAB` e `0x3409D4` | Nenhuma |
| Old Sea Map | Lilycove `0x2D7FE6` | `0x2D7FDD` | Nenhuma |

A busca não cobre todas as chamadas em código nativo, scripts externos ou entregas por valores calculados. Na v11 do #188, a busca não identificou um fornecedor normal para nenhum dos dois itens. O [#185](../lavender/README.md) comprovou as viagens com requisitos preparados. A [IA 4 implementou a entrega em Mossdeep no #190](../../provas-gen1-4/ia4/deoxys/README.md). A marinheira do arco de Giovanni permanece nos [roteiros em revisão](../../roteiros-gen1-4/eventos-originais.md).

## Saves antigos de Deoxys

Nas duas edições, o mGBA abriu a ROM do #161, posicionou o jogador junto à porta em Rusturf e entrou na câmara pelos controles. O teste criou dois saves de geometria 10 no interior, um antes e outro depois de capturar Deoxys. Ao abrir cada save na candidata de geometria 11, conferiu a posição, o ator, a flag de captura e a Pokédex. O jogador voltou pelo túnel, saiu em Verdanturf (8, 2), salvou e abriu novamente o jogo. Os quatro saves mantiveram o resultado correto.

O #189 ainda tinha a porta de Rusturf. O [#190](../../provas-gen1-4/ia4/deoxys/README.md) removeu a entrada e repetiu os testes de saída com saves antigos.
