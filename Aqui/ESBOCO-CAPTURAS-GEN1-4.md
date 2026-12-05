# Esboço de capturas, cavernas e itens na Gen 1–4

Complemento ao [plano do PR #163](PLANO-SEIS-IAS-GEN1-4.md) para Normal e Hard. Este esboço trata dos locais onde o jogador pode capturar, das condições de acesso e dos itens que afetam a exploração.

## O que o inventário mostra

Na matriz histórica das câmaras individuais, há 35 entradas até o número 493 e 35 salas distintas. Uma dessas entradas é a sala antiga de Phione. O inventário Gen 1–4 posterior registra Phione exclusivamente por ovo de Manaphy com Ditto. O mapa que dá acesso à sala pode ser compartilhado por várias espécies. A matriz histórica indica essa ligação, e a tabela AREA indica o destino registrado. A atividade das portas e dos encontros precisa ser conferida nas duas ROMs públicas. [Matriz de câmaras](../docs/design/legendary-chambers-review/compiled-c-v8/rooms.json.gz) · [Inventário Gen 1–4](../mods/hoenn/phione-egg/ecologia/habitats-gen1-4.tsv)

| Caso | O que está registrado | Decisão proposta |
| --- | --- | --- |
| Deoxys | O evento de captura é em Birth Island. A matriz também registra uma sala individual com entrada em Rusturf Tunnel. O histórico consultado comprova a ligação da sala, mas não explica a escolha do túnel nem confirma duas capturas nas ROMs públicas. | Manter a captura pelo evento de Birth Island. Rusturf Tunnel tem espaço insuficiente para esse acesso. Conferir se a entrada antiga segue ativa e, se estiver, planejar sua desativação com saída segura para eventuais saves na sala. |
| Mewtwo e Mew | A Genesis Cave dá acesso a duas salas distintas de espécies relacionadas. Cerulean Cave é o local original de Mewtwo, e Faraway Island é o de Mew. | Conferir quais acessos estão ativos e se a captura em um local encerra o encontro alternativo. Preservar o papel de Cerulean Cave para Mewtwo. |
| Shaymin | A sala de Shaymin aparece ligada ao primeiro andar de Cerulean Cave. Esse é o exemplo mais claro de uma entrada compartilhada com o complexo original de uma espécie sem vínculo direto. | Transferir Shaymin para a Moon-Dream Cave, usando o espaço liberado por Darkrai e Cresselia. Conferir o acesso antigo em Cerulean Cave e atualizar a indicação AREA quando a mudança for implementada. |
| Jirachi e Heatran | Jirachi tem sala própria ligada a Fiery Path. Heatran tem sala própria ligada a Victory Road de Hoenn. | Trocar os locais de captura. Heatran vai para Fiery Path e Jirachi para a Victory Road de Hoenn. Conferir a liberação de cada encontro na nova entrada. |
| Grupos ligados | Pássaros, feras, Regis, Eon, trio dos lagos, Cresselia e Darkrai, além do grupo de Creation Cave têm relação temática. | Manter os grupos ligados. Darkrai e Cresselia passam juntos para a futura gruta ao norte de Lavender Port, com salas de captura separadas. Conferir a ordem, o bloqueio e a saída de cada encontro. |

[Guia de grupos](../docs/cavernas-lendarias.md) · [Registro dos locais originais](roteiros-gen1-4/eventos-originais.md)

## Lacunas a verificar

- Fazer uma linha por espécie e por local de captura. Registrar mapa de entrada, sala real, primeira fase em que se chega, condição do encontro, item e fornecedor, retorno e indicação AREA. Separar mapas que compartilham entrada de capturas que compartilham a sala ou repetem a espécie.
- Testar cada caso duvidoso na Normal e na Hard antes e depois do requisito. Quando houver dois locais ativos, testar a captura nas duas ordens em saves separados e conferir o segundo local depois de SAVE e Continue. Registrar também o que acontece ao fugir ou nocautear.
- Cruzar itens com o caminho real. Começar por AuroraTicket, Old Sea Map, bilhetes e varas. Conferir se o fornecedor é alcançável antes do uso, se a entrega funciona com bolsa cheia e se o jogador pode voltar para receber o item.
- Usar a divisão do #163. A IA 5 cruza espécies, câmaras e AREA. A IA 4 confere portas, interiores e saídas. A IA 3 avalia os acessos marítimos. A IA 1 reúne a validação nas duas edições.

## Ideias para uma etapa futura

- **Norte de Lavender Port.** Alongar um pouco a rota existente de Surf antes de virar à direita para um pequeno desembarque. A praia pode ter um item opcional e a boca de uma gruta. Reservar a gruta para Darkrai e Cresselia. A chegada à praia depende de Surf. Definir a fase de liberação das salas na auditoria e sinalizar o requisito no porto. Conferir ida, volta e os dois níveis de zoom. [Recorte de Lavender](../mods/hoenn/lavender-coast-cut/README.md)
- **Good Rod com o pai.** Entregar no início, na primeira conversa com o pai após receber o inicial. Conferir a primeira oportunidade em cada abertura, uma margem pescável antes de Surf, os encontros da fase inicial e a retomada de saves já em andamento. A entrega deve poder ser repetida após liberar espaço na bolsa e só ocorrer uma vez.
