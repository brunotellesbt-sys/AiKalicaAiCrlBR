# Esboço de capturas, cavernas e itens na Gen 1–4

Complemento ao [plano do PR #163](PLANO-SEIS-IAS-GEN1-4.md) para Normal e Hard. Este esboço trata dos locais onde o jogador pode capturar, das condições de acesso e dos itens que afetam a exploração.

**Após o #188.** A campanha v11 já reúne a migração e as correções de AREA. O S.S. Ticket chegou pela mãe. A distribuição preparada de Oldale revelou a perda do Eon Ticket com bolsa cheia. A candidata da IA 5 corrige o problema, testa ambas as cores da notícia e confere os saves de Rusturf antes e depois de capturar Deoxys. [Bilhetes e testes de captura](ia5-camaras-e-treino/bilhetes/README.md)

**Atualização da IA 5 na campanha do #183.** A captura em um dos dois locais de Mewtwo, Mew ou Deoxys encerrou o encontro alternativo nas duas ordens. O embarque em Lilycove e o retorno das duas ilhas passaram com os requisitos preparados. A entrega normal dos itens e da autorização de cada evento ainda precisa de prova. [Resultados por espécie, viagens e pontos da AREA](ia5-camaras-e-treino/lavender/README.md)

## O que o inventário mostra

Na matriz histórica das câmaras individuais, há 35 entradas até o número 493 e 35 salas distintas. Uma dessas entradas é a sala antiga de Phione. O inventário Gen 1–4 posterior registra Phione exclusivamente por ovo de Manaphy com Ditto. O mapa que dá acesso à sala pode ser compartilhado por várias espécies. A matriz histórica indica essa ligação, e a tabela AREA indica o destino registrado. A atividade das portas e dos encontros precisa ser conferida nas duas ROMs públicas. [Matriz de câmaras](../docs/design/legendary-chambers-review/compiled-c-v8/rooms.json.gz) · [Inventário Gen 1–4](../mods/hoenn/phione-egg/ecologia/habitats-gen1-4.tsv)

| Caso | O que está registrado | Decisão proposta |
| --- | --- | --- |
| Deoxys | No #188, a versão de Kanto de Birth Island permitiu a segunda captura depois de Rusturf. | O autor escolheu o local do evento. A candidata da IA 4 mantém o enigma em Birth Island com uma captura por partida e conserva a saída da câmara antiga. [Testes das duas ilhas](provas-gen1-4/ia4/deoxys/README.md) |
| Mewtwo e Mew | A Genesis Cave dá acesso a duas salas distintas de espécies relacionadas. Cerulean Cave é o local original de Mewtwo, e Faraway Island é o de Mew. | Conferir quais acessos estão ativos e se a captura em um local encerra o encontro alternativo. Preservar o papel de Cerulean Cave para Mewtwo. |
| Shaymin | A sala de Shaymin aparece ligada ao primeiro andar de Cerulean Cave. Esse é o exemplo mais claro de uma entrada compartilhada com o complexo original de uma espécie sem vínculo direto. | Transferir Shaymin para o endereço da atual Moon-Dream Cave, levando o nome Gratitude Grotto e o interior temático de Shaymin. Conferir o acesso antigo em Cerulean Cave e atualizar a indicação AREA quando a mudança for implementada. |
| Jirachi e Heatran | Jirachi tem sala própria ligada a Fiery Path. Heatran tem sala própria ligada a Victory Road de Hoenn. | Trocar os locais de captura. Heatran vai para Fiery Path e Jirachi para a Victory Road de Hoenn. Conferir a liberação de cada encontro na nova entrada. |
| Grupos ligados | Pássaros, feras, Regis, Eon, trio dos lagos, Cresselia e Darkrai, além do grupo de Creation Cave têm relação temática. | Manter os grupos ligados. Darkrai e Cresselia passam juntos para a futura gruta ao norte de Lavender Port, levando o nome Moon-Dream Cave e os interiores temáticos do par, com salas de captura separadas. Conferir a ordem, o bloqueio e a saída de cada encontro. |

[Guia de grupos](../docs/cavernas-lendarias.md) · [Registro dos locais originais](roteiros-gen1-4/eventos-originais.md)

## Lacunas a verificar

- Fazer uma linha por espécie e por local de captura. Registrar mapa de entrada, sala real, primeira fase em que se chega, condição do encontro, item e fornecedor, retorno e indicação AREA. Separar mapas que compartilham entrada de capturas que compartilham a sala ou repetem a espécie.
- Testar cada caso duvidoso na Normal e na Hard antes e depois do requisito. Quando houver dois locais ativos, testar a captura nas duas ordens em saves separados e conferir o segundo local depois de SAVE e Continue. Registrar também o que acontece ao fugir ou nocautear.
- Cruzar itens com o caminho real. Começar por AuroraTicket, Old Sea Map, bilhetes e varas. Conferir se o fornecedor é alcançável antes do uso, se a entrega funciona com bolsa cheia e se o jogador pode voltar para receber o item.
- Usar a divisão do #163. A IA 5 cruza espécies, câmaras e AREA. A IA 4 confere portas, interiores e saídas. A IA 3 avalia os acessos marítimos. A IA 1 reúne a validação nas duas edições.

## Itens com pendências de obtenção

| Item | Destino ou uso | O que falta |
| --- | --- | --- |
| AuroraTicket | Birth Island, para o encontro de Deoxys | Na candidata da IA 4, o cientista no canto superior esquerdo do térreo do Centro Espacial de Mossdeep entrega o item e autoriza o embarque após a Galactic e os ginásios de Hoenn e Kanto. Levar também o S.S. Ticket a Lilycove. |
| Old Sea Map | Faraway Island, para o encontro de Mew | A viagem passou com os requisitos preparados. Falta a entrega da marinheira no arco proposto de Giovanni. |
| Eon Ticket | Southern Island | Oldale entregou o item com a distribuição preparada. A viagem e as duas cores passaram. O cartógrafo em Lilycove segue em revisão. |
| Good Rod | Pesca inicial da margem | A [entrega pelo pai](../mods/hoenn/gen1-4-good-rod/README.md) já foi testada nas aberturas e em save antigo. Rota 118 e Fuchsia também respeitam a posse da vara. |
| Old Rod e Super Rod | Pesca da margem em Dewford e na Rota 12 | O [#210](../mods/hoenn/gen1-4-varas-sevii/README.md) integrou a correção de duplicações entre regiões nas duas edições. |

A Gracidea já tem fornecedor documentado na oficina e serve para a forma de Shaymin. Upgrade e Dubious Disc têm fornecedores documentados em Mossdeep e Pewter. Adamant Crystal, Lustrous Globe e Griseous Core têm origem na Galactic. Esses casos pedem conferência de acesso e fase nas duas edições, sem uma proposta de criar itens. A gruta de Lavender ainda não tem recompensa opcional escolhida. Definir primeiro a condição das salas de Darkrai e Cresselia e usar um item existente se a praia precisar de recompensa.

Para achar casos sem origem de verdade, cruzar os itens exigidos por portas, viagens, evoluções e formas com as entregas, lojas, itens de chão e receitas da edição. Registrar separadamente item exigido sem obtenção, item obtido sem uso e receita sem ingrediente acessível. A leitura dos guias não confirma nenhum item ainda por criar e não cobre todo o inventário das ROMs.

[Roteiros dos bilhetes](roteiros-gen1-4/eventos-originais.md) · [Estoque e evolução](../docs/itens-e-evolucoes.md) · [Oficina e formas](../docs/encontros-especiais-e-formas.md)

## Treino competitivo e reset de atributos

| Função | Situação e próximo teste |
| --- | --- |
| Aumentar EVs | Auditar as seis vitaminas (HP Up, Protein, Iron, Calcium, Zinc e Carbos) e verificar se Wings ou Mochi também têm fornecedor. Confirmar em cada edição onde comprar ou colher, o ganho por uso e os limites por atributo e no total. |
| Reduzir ou zerar EVs | Conferir as seis berries de redução, de Pomeg a Tamato, e se existe reset integral por Fresh-Start Mochi ou NPC. A pesquisa documental não confirmou um fornecedor de reset integral. Se faltar, avaliar um serviço que mostre os seis EVs e confirme antes de zerar. |
| Aumentar IVs efetivos | Bottle Cap e Gold Bottle Cap constam no mercado externo da Battle Frontier. O treinador de Dewford usa as tampinhas a partir do nível 50 para melhorar um ou seis atributos. O serviço preserva os IVs usados na reprodução. Confirmar o percurso de compra até o uso na Normal e na Hard. |
| Resetar IVs | Conferir separadamente duas operações. Desfazer Hyper Training recuperaria o valor efetivo original. Fixar em zero um IV efetivo de Ataque ou Velocidade atende outras estratégias, como Trick Room. O serviço documentado só aumenta atributos. Se faltar a opção de zero, avaliar uma opção por atributo em Dewford, com prévia e confirmação, preservando os IVs hereditários. |

Testar a persistência após SAVE e Continue e o comportamento quando o atributo já está no valor desejado. [Mercado e Hyper Training](../docs/vendinha-dewford.md)

## Ideias para uma etapa futura

- **Norte de Lavender Port.** Alongar um pouco a rota existente de Surf antes de virar à direita para um pequeno desembarque. A praia pode ter um item opcional e a boca de uma gruta. Reservar a gruta para Darkrai e Cresselia. A chegada à praia depende de Surf. Definir a fase de liberação das salas na auditoria e sinalizar o requisito no porto. Conferir ida, volta e os dois níveis de zoom. [Recorte de Lavender](../mods/hoenn/lavender-coast-cut/README.md)
- **Good Rod com o pai.** Entregar no início, na primeira conversa com o pai após receber o inicial. Conferir a primeira oportunidade em cada abertura, uma margem pescável antes de Surf, os encontros da fase inicial e a retomada de saves já em andamento. A entrega deve poder ser repetida após liberar espaço na bolsa e só ocorrer uma vez.

## Trabalho prioritário de implementação

- **IA 5 · Itens e loja de treino.** Implementar o catálogo para aumentar e resetar EVs e IVs. Usar as vitaminas, berries e tampinhas que já funcionarem nas duas edições. Criar os efeitos e os itens de reset que faltarem, com descrição explícita na Bag. Para EVs, oferecer aumento por atributo, redução por atributo e reset integral. Para IVs, manter Bottle Cap e Gold Bottle Cap para aumento e oferecer reset por atributo. O menu deve distinguir restaurar o IV efetivo original de aplicar IV efetivo zero. Preservar os IVs hereditários. Proposta de acesso: vendedor de treino em Dewford, junto ao Hyper Training, com vitaminas e ajustes de EV acessíveis durante a campanha. Definir preços e fase dos itens de IV em conjunto com o mercado da Battle Frontier. Validar estoque, compra, uso, cancelamento, limites e persistência no Continue em ambas as edições.
- **IA 4 · Design dos ginásios.** O autor reabriu os oito extras por repetição de curvas e formatos. Priorizar o [caso 11 do alerta #234](alerta-visual-234/README.md) e o #235. Conferir os oito na Normal e na Hard e corrigir os problemas de layout que aparecerem, incluindo leitura do caminho, paleta, colisão, posição de guia e treinadores, acesso ao líder, recompensa e saída. No lote de ginásios originais, registrar por mapa quais interiores precisam de revisão. [Design e provas anteriores](../docs/ginasios-extras-e-travessias.md)
- **IA 4 · Design das cavernas e câmaras.** Já existem provas de fachadas revistas e salas individuais. Falta fechar o design e testar as mudanças deste esboço na base atual. Priorizar a troca de nomes e interiores entre Gratitude Grotto e Moon-Dream Cave, depois revisar os interiores afetados pela troca de Heatran e Jirachi. Conferir identidade visual, iluminação, percurso, colisão, captura e saída. A IA 3 cuida da aproximação marítima de Lavender, a IA 5 confere encontros e AREA e a IA 1 integra as duas edições. [Histórico das câmaras](../docs/design/legendary-chambers-review/README.md)

## Seis entregas adicionais

Este complemento acrescenta seis entregas às 24 do #163. Com as duas entregas de rivais do #165, a referência geral é de 19 comprovadas de 32 (59,4%) e 13 pendentes (40,6%). As seis entregas deste esboço seguem pendentes. [Estimativa e método](PLANO-SEIS-IAS-GEN1-4.md#estimativa-com-o-escopo-ampliado)

| Entrega | Frente | Critério de conclusão na Normal e na Hard |
| --- | --- | --- |
| Loja e itens de EV | IA 5 | Obter os itens pelo fornecedor, aumentar e reduzir um EV, zerar todos, validar limites e conferir os valores após Continue. |
| Itens e serviços de IV | IA 5 | Obter e usar as tampinhas, recuperar o valor efetivo original e aplicar zero em um atributo selecionado, com persistência e preservação dos IVs hereditários. |
| Good Rod no início | IA 6, com integração da IA 1 | Receber do pai após o inicial, pescar da margem e confirmar entrega única e recuperação em save antigo elegível. |
| Surf e Moon-Dream Cave em Lavender | IAs 3, 4 e 5 | Percorrer a curva para leste e voltar, conferir os dois zooms, testar a liberação e capturar Darkrai e Cresselia em suas salas próprias. |
| Redistribuição das demais câmaras | IAs 4 e 5 | Conferir Shaymin na Gratitude Grotto no endereço antigo da Moon-Dream Cave, Heatran em Fiery Path e Jirachi na Victory Road. Conferir Deoxys pelo evento de Birth Island, preservar Mewtwo em Cerulean Cave e testar saídas antigas, AREA e saves com capturas anteriores. |
| Revisão dos corredores de Surf existentes | IA 3 | Validar os três pilotos, revisar os demais trechos sinalizados pelo inventário e registrar os cortes e as rotas mantidas. Conferir os dois sentidos, câmera, Atlas e Continue nos trechos alterados. |

Uma sugestão para a integração é guardar **três saves de referência por edição**. Um logo após receber o inicial, outro antes da primeira abertura das câmaras alteradas e um terceiro de uma versão anterior, com captura ou treino já registrado. A IA 1 pode usar essas partidas para verificar a entrega da vara, testar as portas antes e depois do desbloqueio e confirmar que Continue conserva capturas e atributos.

A IA 1 guardou [os três saves de referência e duas partidas da Liga por edição](integracao-ia1-pos-210/README.md) na rodada do #215. As 24 partidas iniciadas do zero também passaram. O teste do norte de Lavender usa uma cópia separada da campanha.

## Prompts de execução

### IA 4 · Ginásios extras e detecção dos treinadores

> Revise os oito ginásios extras da Gen 1–4 Normal e Hard. Compare as oito plantas sem decoração. Redesenhe percursos, curvas e áreas que se repetem. Reutilize apenas peças completas compatíveis com o chão. Use um caminho curto, uma arena fácil de identificar e um elemento que dê identidade à sala. Ideias por ginásio: lamparinas e escadaria para Morty, canteiros em ferradura para Whitney, galerias metálicas para Steven, viveiro em patamares para Bugsy, piso firme junto à neve para Candice, inscrições para Clair, divisórias violetas para Karen e três estações de pesquisa para Oak.
>
> Posicione os treinadores em pontos estratégicos do percurso, como a saída de uma curva, a travessia de um corredor aberto ou a chegada a um patamar. O treinador deve estar visível antes da abordagem e ter espaço para caminhar até o jogador. Varie os ângulos entre as salas. Verifique disparos indevidos na porta, através de decoração e por dois treinadores ao mesmo tempo.
>
> Em ambas as edições, vá da entrada até o líder pelos controles, sem reposicionar o personagem. Confira os quatro treinadores de cada ginásio, o ponto de disparo, o limite do campo de visão e a passagem após a vitória. Teste SAVE e Continue em um ponto intermediário. Entregue uma cópia simples da planta com a rota e os pontos de abordagem e uma captura por interior. Comece por Bugsy em Fallarbor, corrija as copas cortadas e o fundo turquesa das árvores e compare a planta com as outras sete.

### IAs 4 e 5 · Cavernas curtas com identidade

> Faça interiores compactos com entrada reconhecível, caminho claro, sala de captura e volta simples. Reaproveite os recursos visuais existentes. Dê identidade pela forma, luz e terreno da sala. Preserve o caminho principal onde houver uma câmara lateral.
>
> Gratitude Grotto leva o nome e o interior de Shaymin ao endereço antigo da Moon-Dream Cave, com o jardim iluminado visível cedo. Moon-Dream Cave leva o nome e os interiores de Darkrai e Cresselia para Lavender. Use um vestíbulo comum, água clara no caminho de Cresselia e rocha escura na descida de Darkrai. Heatran fica numa galeria termal lateral de Fiery Path. Jirachi fica numa sala curta com vista para o céu na Victory Road de Hoenn.
>
> Registre a condição de abertura antes de definir a porta. Na Normal e na Hard, confira a entrada antes e depois da liberação, a captura, a volta e o Continue. A IA 5 confere AREA e o reconhecimento de uma captura anterior. Entregue uma captura por interior e liste os trechos que ainda precisam de correção.

### IA 3 · Corredores de Surf redundantes e acabamento do Atlas

> Comece com três pilotos. Escolha duas faixas paralelas com as mesmas saídas, um corredor largo demais e um trecho que parece navegável no Atlas, mas termina num recife. Registre os usos antes de fechar uma faixa. Preserve ramais com acesso próprio a porto, item, treinador, mergulho, praia ou caverna. A curva a leste ao norte de Lavender leva à Moon-Dream Cave.
>
> Mantenha o corredor mais legível e deixe espaço para manobrar nas curvas e nos desembarques. Na Normal e na Hard, confira ida e volta, troca de câmera, recifes e os dois níveis de zoom. Se o jogador podia salvar na faixa retirada, reabra um save antigo e confirme a chegada a uma casa navegável com caminho de volta.
>
> Entregue o antes e depois dos pilotos, com a justificativa e a prova em cada edição. Em seguida aplique os critérios ao inventário dos demais trechos e registre quais exigiram corte, ajuste visual ou preservação do ramal.
