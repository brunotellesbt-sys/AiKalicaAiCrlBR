# Plano das seis IAs · Gen 1–4 Normal e Hard

> [!IMPORTANT]
> **IA 1, IA 2, IA 3, IA 4, IA 5 e IA 6 — releiam este documento antes de retomar o trabalho.** A distribuição mudou após o PR #162. Usem a linha da sua IA e o arquivo de mapas desta rodada. Antes de repetir um teste antigo, procurem o save, o resultado e o hash da ROM já testada. [Nova distribuição por mapa](redistribuicao-mapas-gen1-4.tsv)

**Balanço de 5 de dezembro de 2026.** Dos 24 resultados definidos no quadro abaixo, 3 já tinham prova na abertura do projeto e 19 têm prova até o PR #162. O índice passou de **12,5% para 79,2%**, um avanço de **66,7 pontos percentuais**. A próxima rodada reserva **60 horas por IA**, com as seis começando em paralelo.

## Qual versão usar

| Referência | Estado conferido |
| --- | --- |
| Início do projeto das seis IAs | O PR #125, de 30/11, organizou a equipe sobre a base jogável do #124, repartiu 1.615 IDs, registrou os roteiros e mediu o avanço rápido. O plano original estimava 840 h de trabalho e mais 360 h condicionais para novos capítulos. [Plano original](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/blob/4037467729fa85b9c874db672a09b169393efe98/Aqui/PLANO-SEIS-IAS-GEN1-4.md) |
| ROM que o jogador recebe | O Pages do #161 integra os seis cortes A, B, E, H, J e K, a campanha, o protagonista persistente, Phione, a Pokédex, Porygon e o reparo de Matt. Baixamos os dois GBAs e conferimos o SHA-256 de cada um contra o manifesto servido. Normal `bb152f6414d0deb4bf235e376fac3f9fc8fb898f62afd7869da724d011fe57da` e Hard `b2b30bdf5003f66ac2a8b6cd7eb5090b600ebbfc6b479fd060c9a96fa54c9be5`. O save de 22 insígnias do #159 já tem prova de recuperação. [Manifesto público](https://brunotellesbt-sys.github.io/AiKalicaAiCrlBR/games/versions.json) · [Execução do Pages](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/actions/runs/47538184791) · [Provas de Matt e da campanha](../mods/hoenn/gen1-4-atlas-campaign/README.md) |
| Base comum da nova rodada | `main` no merge do #162, commit `3a94f9422991cfb88ce0e2c0778c064879778caf`. O #160 entregou reparos de recifes, barcos e balsa em duas linhas anteriores. O #162 compilou o corte ao sul de Lavender sobre o #158. As duas entregas precisam chegar juntas à campanha pública do #161. [Reparos marítimos](../mods/hoenn/atlas-reef-seams/README.md) · [Candidata de Lavender](../mods/hoenn/lavender-coast-cut/README.md) |

## Como calculamos o avanço

O índice é uma reconstrução por entregas, pois o #125 trazia horas **previstas**. Cada um dos quatro resultados enumerados em cada linha vale um ponto. Uma entrega parcial fica em aberto até haver evidência para o resultado inteiro. A coluna inicial registra o que já estava documentado no #125. A final usa a mesma régua até o #162. Os PRs dão a evidência e podem sustentar mais de um resultado diferente.

| Frente | Quatro resultados e situação no #162 | #125 | #162 | Evidência |
| --- | --- | ---: | ---: | --- |
| Organização e entrega pública | ✓ fila com escopo e donos · ✓ FAST e avanço rápido medidos · ✓ montagem conjunta reproduzível · ✓ Jogar e Baixar verificados no Pages | 2 | 4 | [Organização e medição](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/pull/125) · [Montagem](../mods/hoenn/gen1-4-atlas-campaign/README.md) · [Publicação](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/actions/runs/47538184791) |
| Campanhas e combates | ✓ Normal de Kanto com 24 insígnias e dois títulos · ✓ Hard de Hoenn com 24 insígnias · ✓ ritmo dos oito encontros de Eren e Luffy comparado · ✓ copas do PWT com equipes da campanha | 0 | 4 | [Normal](ia6-kanto/README.md) · [Hard e PWT](IA2-DIARIO-GEN1-4.md) · [Oito encontros](ia6-kanto/ritmo-e-pre-requisitos.md) |
| Geografia | ✓ 944 registros marítimos classificados · ✓ percursos marítimos, divisas, treinadores e balsas testados · ○ comprovação por ID do lote de 671 · ○ fechamento visual dos oito ginásios extras e do estojo na rodada Gen 1–4 | 0 | 2 | [Fila marítima e limites de cada teste](provas-gen1-4/ia3/fechamento/README.md) · [Provas anteriores dos ginásios](../mods/hoenn/extra-gyms-validation/) · [Registro da IA 4](IA1-INTEGRACAO-GEN1-4.md) |
| Espécies e personagens | ✓ ovo exclusivo de Phione · ✓ censo das 493 espécies e pistas da Pokédex · ○ acesso físico por habitat e fase consolidado com o terreno final · ✓ quatro protagonistas e três rivais preservados após Continue | 0 | 3 | [Espécies e fases](IA5-ACESSO-E-POKEDEX.md) · [Partidas de verificação](ia5-homologacao/README.md) |
| História | ✓ roteiros, abertura e distribuição dos rivais escritos · ✓ resgate, Wishstar e Titãs jogados · ✓ Galactic e quarteto da Creation Cave concluídos · ✓ Porygon e Arceus implementados e testados nas duas ordens de captura | 1 | 4 | [Roteiros](roteiros-gen1-4/README.md) · [Diário da campanha](IA2-DIARIO-GEN1-4.md) · [Duas ordens de captura](provas-ia2-gen1-4/creation-porygon/README.md) |
| Compatibilidade e fechamento | ✓ prisão, viagem no S.S. Tidal e retorno ao PWT com retomada · ✓ saves antigos migrados e Matt recuperado · ○ todos os reparos costeiros vigentes publicados na mesma campanha · ○ decisão do autor registrada sobre as demais propostas | 0 | 2 | [Prisão e viagem](ia5-homologacao/README.md) · [Saves antigos e Matt](../mods/hoenn/gen1-4-atlas-campaign/README.md) · [Propostas em revisão](roteiros-gen1-4/README.md) |
| **Total** | **✓ com prova · ○ aberto** | **3/24** | **19/24** | **16 dos 21 resultados inicialmente abertos foram fechados (76,2%).** |

Os 79,2% medem resultados documentados. A auditoria dos 671 IDs vale um ponto inteiro mesmo consumindo muitas horas. O percentual de horas realmente trabalhadas é desconhecido. A implementação de histórias adicionais entra na estimativa de esforço quando o autor define o escopo.

## O que falta e quem faz

**Duas semanas de 30 h por IA, 360 horas-pessoa no total.** Os três blocos de cada linha somam 60 h e incluem registro das provas. As quantidades de mapas variam com a complexidade. Os 105 IDs de câmaras seguem um modelo repetível, enquanto a migração de saves em Lavender exige reproduzir posições e estados antigos. As horas são uma estimativa para esta rodada.

| IA | Primeiro bloco independente | Segundo bloco | Último bloco e critério de entrega |
| --- | --- | --- | --- |
| **1 · Montagem e publicação** | **18 h.** Partir dos GBAs do #161, reproduzir os hashes e portar os reparos do #160 à fonte comum. | **24 h.** Transpor o corte do #162 para essa base e montar as duas candidatas. Conferir os dois níveis do Atlas, porto e corredor sul, 19 mapas, 1.836 posições de Surf e os três nadadores. | **18 h.** Incorporar a migração e as correções AREA que se mostrarem necessárias. Verificar Jogar e Baixar, revisões e hashes no Pages após o merge da candidata. Entregar manifesto e resultado por edição. A IA 1 é a única que escreve na distribuição. |
| **2 · Rotas, cidades e combates** | **12 h.** Cruzar as provas existentes com os **144 IDs** atribuídos, incluindo rotas terrestres, cidades e arenas. | **36 h.** Testar lacunas alcançáveis nas duas dificuldades, com entrada, saída e time de campanha. Reservar casos de combate para gatilhos ou treinadores afetados pela nova composição. | **12 h.** Entregar a situação dos 144 IDs e os saves de regressão. Reaproveitar a comparação de Eren/Luffy e as 48 batalhas do PWT. Para cada divergência nova, indicar local, equipe e diferença observada. |
| **3 · Lavender, saves e acesso marítimo** | **18 h.** Usar a candidata do #162 para localizar saves nas três faixas retiradas e definir destinos navegáveis. Cobrir os dois lados do porto e o corredor principal. | **30 h.** Implementar e testar a migração local com SAVE e dois Continues. Cruzar os **90 IDs** de acesso pelo mar com a fila já encerrada do #160 e validar as lacunas. | **12 h.** Entregar a migração à IA 1, os saves antes/depois e a tabela dos 90 IDs. Repetir somente as divisas, barcos e embarques atingidos pela composição. |
| **4 · Cavernas, ginásios e estojo** | **12 h.** Localizar o PR, branch ou provas da entrega anterior relatada à IA 1. Vincular o que for aproveitável aos **166 IDs** desta frente. | **36 h.** Completar as lacunas de cavernas e interiores de evento. Nos oito ginásios extras, conferir identidade visual, colisão, líder, recompensa e retorno. | **12 h.** Entregar situação dos 166 IDs, matriz dos oito ginásios e estojo 8/8/8 após Continue. Identificar o consumidor de cada layout compartilhado que precisar de reparo. |
| **5 · Pokédex, câmaras e habitats** | **15 h.** Cruzar os **105 IDs** de câmaras com a tabela das 493 espécies e as fases regionais. Identificar entradas exclusivas de outras gerações e recuperar a prova de acesso onde já existe. | **33 h.** Conferir acesso, saída, gatilho e AREA nas lacunas. Recalcular as indicações afetadas pelas águas removidas em Lavender. Preparar a correção de dados quando a indicação levar a terreno retirado. | **12 h.** Entregar os 105 resultados, a relação habitat/fase com provas ou pendências nomeadas e a lista AREA antes/depois para a IA 1. Preservar a regra da creche e as capturas anteriores. |
| **6 · Interiores e decisões narrativas** | **12 h.** Cruzar os **166 IDs** de interiores com os saves de Kanto, Hoenn e Sevii. Preparar para o autor a lista curta de decisões abaixo. | **36 h.** Completar portas, acessos, retorno e Continue nos interiores sem prova. Usar os quatro protagonistas nos pontos em que a identidade muda fala, rival ou abertura. | **12 h.** Entregar os 166 resultados e um quadro de decisões com resposta, versão do roteiro e consequência. Enquanto aguarda o autor, seguir nos interiores. Conferir Matt novamente se uma alteração tocar B2F, o ginásio de Mossdeep ou o carregamento do save. |

### Fila de mapas e divisão da escrita

A planilha nova distribui os **671 IDs** do antigo lote terrestre em 144 + 90 + 166 + 105 + 166. Cada ID aparece uma vez. São 318 registros de cavernas, 203 de interiores, 94 de rotas terrestres, 35 de cidades, 14 de ginásios, cinco de interiores de evento e dois de estádios. A IA 1 trabalha na integração. A referência consolidada da antiga IA 4 continua por localizar, portanto o primeiro passo é associar provas existentes a cada ID. [Planilha desta rodada](redistribuicao-mapas-gen1-4.tsv) · [Inventário original](mapas-seis-ias-gen1-4.tsv)

Dos 944 registros do outro lote, 596 tiveram percurso ou evento observado nas duas edições, 273 foram retirados do Atlas, 74 têm o layout inteiramente bloqueado e um é um protótipo desativado. A fila marítima inteira já tem desfecho registrado. Somadas, as filas cobrem os **1.615 IDs** originais. [Fila marítima por ID](provas-gen1-4/ia3/fechamento/fila.tsv)

Cada IA pode iniciar da mesma revisão com sua própria branch, saves e relatório. Para cada ID, registrar a aplicabilidade em Gen 1–4, a evidência reaproveitada ou obtida nas duas edições, o retorno e qualquer impedimento. Um mapa fora de escopo recebe a justificativa. A dona do ID escreve no mapa, a IA 5 cuida das tabelas de espécies, a IA 3 da migração de Lavender e a IA 1 dos arquivos comuns de compilação e publicação. Uma alteração de borda pode ser validada pelos dois lados com o mesmo save. [Guia de divisas e câmeras](SKILL-DIVISAS-E-CAMERAS.md)

Na marca de **30 h por IA**, comparar horas gastas, IDs com desfecho e lacunas complexas. Se houver desequilíbrio, transferir um grupo inteiro de mapas e atualizar a dona na planilha antes de iniciar a edição. A integração final depende da migração da IA 3 e dos dados AREA da IA 5. As outras frentes entregam provas por lote e só repetem trechos afetados. Se as 60 h forem insuficientes, registrar os IDs restantes e projetar as horas pela vazão observada.

### Decisões narrativas e escopo futuro

A IA 6 reúne a decisão do autor sobre a **abertura em uma única seleção de personagem e cidade**, os capítulos de **Ho-Oh e os três cães**, **Heatran** e **Uxie, Mesprit e Azelf**, e os eventos originais de **Latias/Latios, Deoxys, Mew e Mewtwo**. Registrar para cada proposta se deve implementar, ajustar, adiar ou arquivar. Para as aprovadas, estimar cenas, variantes de rival, captura anterior, bolsa cheia, entrega única de Eon Ticket, AuroraTicket ou Old Sea Map quando aplicável e SAVE/Continue. Porygon e Arceus já têm aprovação, implementação e distribuição. [Roteiros e matriz dos rivais](roteiros-gen1-4/README.md) · [Eventos e condições de captura](roteiros-gen1-4/eventos-originais.md)

O #162 também menciona Gen 1–9 e TESTE. A entrega destas seis IAs cobre **Gen 1–4 Normal e Hard**. A coordenação geral recebe as pendências das outras três edições para o projeto correspondente. [Escopo do recorte](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/pull/162)

### Esboço de capturas e exploração

As propostas de auditoria das câmaras, do trecho ao norte de Lavender Port e da entrega inicial da Good Rod estão no [esboço de capturas e itens](ESBOCO-CAPTURAS-GEN1-4.md).

O complemento também registra prioridades de implementação. A IA 4 fecha o design dos ginásios e das cavernas. A IA 5 implementa os itens e a loja de treino de EVs e IVs, com validação nas duas edições.

### Estimativa com o escopo ampliado

O balanço do #163 registrou 19 resultados comprovados de 24. Ao acrescentar as seis entregas do esboço, o acompanhamento passa a **19 de 30 entregas comprovadas (63,3%)**, com **11 pendentes (36,7%)**. Para comunicação geral, a estimativa é **cerca de 63% concluído e 37% pendente**. Os cinco resultados em aberto do balanço original já incluem o fechamento visual dos ginásios extras e a revisão das lacunas existentes. A contagem dá o mesmo peso a cada entrega e serve para acompanhar o escopo, sem estimar horas. [Balanço original](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/pull/163) · [Seis entregas e critérios](ESBOCO-CAPTURAS-GEN1-4.md#seis-entregas-adicionais)

As instruções de design e detecção dos treinadores detalham a revisão já prevista dos ginásios. O design das câmaras detalha as entregas de Lavender e da redistribuição de capturas. A revisão dos corredores de Surf duplicados e largos é a sexta entrega. [Prompts de execução](ESBOCO-CAPTURAS-GEN1-4.md#prompts-de-execução)

### Ritmo da campanha e encontros dos rivais

A IA 6 detalha os três encontros dos rivais normais após as 19ª, 20ª e 21ª insígnias e confere os intervalos 8–10 e 16–17 com apoio da IA 2. [Locais fixos, equipes e testes](roteiros-gen1-4/README.md#rivais-após-a-19ª-20ª-e-21ª-insígnias)

A IA 6 também planeja o [capítulo do terceiro rival entre regiões](roteiros-gen1-4/README.md#capítulo-do-terceiro-rival-entre-regiões), com quatro duelos obrigatórios em pontos fixos e travas de ginásio testadas nas duas ordens de abertura.
