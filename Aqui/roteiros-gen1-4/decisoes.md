# Decisões de roteiro da IA 6 · Gen 1–4

**[Alerta permanente #238 · caso 16](../alerta-visual-234/README.md#16--rival-em-vários-lugares-com-leaf).** Com Leaf em Kanto, Brendan oferecia o mesmo primeiro duelo nos quatro portos. O #243 passou a exigir a chamada na balsa. [Estado da revisão após o #250](../ia6-kanto/torre-four/README.md). A IA 6 deve garantir um único local ativo por personagem e etapa, inclusive entre cenas nativas e portos. Preservar a escolha da ordem, as quatro vitórias, a revanche e o Continue. Conferir os quatro protagonistas, as regiões de início e os saves antigos nas duas edições.

**[Saffron · #236, caso 15](../alerta-visual-234/README.md).** A IA 6 coordena a Silph com a IA 2, responsável pela rua. Restringir a ocupação ao intervalo entre a liberação de Giovanni (a partir da 6ª insígnia de Kanto com Celadon e missões regionais completas) e a vitória. Antes e depois, manter a cidade civil, com passagem livre e diálogos coerentes. Preservar a aliança em Hoenn. Testar saves antigos, derrota, abandono e retomada nas duas edições. A [ocupação do #245](../ia6-kanto/ocupacao-silph/README.md) implementou o controle da missão. A IA 2 mantém a revisão da rua.

A referência é a [revisão de 12/12, commit 1727b630](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/tree/1727b63021430402d60b01e77cbc3a2873ed99a9/Aqui/roteiros-gen1-4). O [guia dos capítulos entregues](../../docs/design/lendas/README.md) reúne as imagens e os caminhos no jogo.

| Proposta | Resposta do autor sobre o roteiro | Sugestão da IA 6 e consequência |
| --- | --- | --- |
| [Abertura](README.md#abertura-proposta) | Pendente | **Ajustar.** Escolher protagonista e depois cidade por região. Retirar a pergunta BOY/GIRL e conservar a entrada de nome. Uma confirmação permite voltar sem gravar a escolha. As [24 partidas](../ia6-kanto/quatro-aberturas/README.md) mostram que hoje a seleção final prevalece. |
| [Ho-Oh e os três cães](ho-oh-e-os-caes.md) | Implementado | O memorial e o resgate acontecem na Treasure Beach, ao sul da Ilha 1. O faroleiro fica junto às rochas da praia. |
| [Heatran](heatran.md) | Implementado | A investigação começa na entrada sul da Victory Road. A defesa de Golem em Magma Heart é uma cena separada da captura. |
| [Uxie, Mesprit e Azelf](trio-dos-lagos.md) | Implementado | As três bolsas aceitam qualquer ordem e levam ao depoimento em Cerulean. |
| [Latias e Latios](eventos-originais.md#latias-e-latios) | Implementado | Na praia leste de Lilycove, a filha do cartógrafo compara os desenhos. O pai entrega o Eon Ticket no porto. A entrega respeita Oldale, a escolha de cor e as regras vigentes das capturas. |
| [Deoxys](eventos-originais.md#deoxys) | Implementado | O cientista descreve a resposta ao sinal em Mossdeep durante a entrega original do AuroraTicket. |
| [Mew](eventos-originais.md#mew-e-mewtwo) | Implementado | Após o resgate em Cinnabar, a marinheira de Lilycove entrega o Old Sea Map para a viagem a Faraway Island. |
| [Mewtwo](eventos-originais.md#mew-e-mewtwo) | Implementado | O vigia e Giovanni respondem à visita à Cerulean Cave depois do resgate. O final independe da viagem a Faraway Island. |
| [Porygon e Arceus](arceus.md) | Aprovado | [Capítulo entregue](../../mods/hoenn/porygon-prayer/README.md). Preservar a retomada com Arceus já capturado. |

## Critérios de referência para revisão

- Nos três capítulos com rival, conferir as quatro variantes da [matriz de protagonistas](README.md#protagonista-e-três-rivais) em nome, sprite, fala e reencontro. Usar o protagonista salvo. A cidade decide o professor.
- Para cada bilhete, conferir bolsa cheia, nova tentativa, posse na bolsa ou PC e conversa após Continue. A entrega só avança com sucesso. Respeitar perdas elegíveis já tratadas e evitar dois doadores independentes.
- Jogar a cena com e sem captura anterior. Separar a vitória narrativa da captura. Conferir os dois finais de Mew e Mewtwo em ambas as ordens e em saves anteriores à atualização.
- Salvar antes e depois de cada mudança permanente e reabrir pelo menu. Para a abertura, testar também voltar antes da confirmação e abrir uma bateria antiga sem repetir o processo.
