# Plano de trabalho das seis IAs para Gen 1–4 Normal e Hard

As seis IAs podem começar juntas. Cada uma recebe a mesma revisão de partida, um ambiente próprio e uma entrega identificável. A integração das mudanças de jogo e a publicação das duas edições têm uma única responsável, a IA 1. A IA 5 responde pela obtenção de Phione, ecologia e Pokédex. A IA 1 mantém o [registro de integração das duas edições](IA1-INTEGRACAO-GEN1-4.md). Os roteiros estão em [revisão pelo autor](roteiros-gen1-4/README.md).

A preparação das entradas, a montagem comum e a homologação das duas edições têm [responsáveis e entregas em três partes iguais](IA1-INTEGRACAO-GEN1-4.md#integração-em-três-partes-iguais).

A IA 5 entregou Phione no PR #130 e as seis pistas da Pokédex no #137. A entrega seguinte aplica essas pistas à base Phione + Frontier do #141 e repete as provas nas duas ROMs, incluindo a Rota 1 no início e no pós-jogo. A IA 1 recebe os patches próprios dessa base para a composição e publicação finais. [Relatório, hashes e provas nas duas edições](IA5-POKEDEX-E-FRONTIER.md)

A base examinada foi `88334274cf5000518f2810e9e354386d29af96ae` (PR #124). Se a equipe iniciar em um commit posterior, a IA 1 registra o novo SHA para todas e confere as diferenças antes de reaproveitar este inventário. Cada IA registra também os hashes das ROMs efetivamente testadas. Gen 1–9 Normal e Hard pertencem a outro projeto. A edição TESTE fica fora desta entrega.

## O que entregar a cada IA no primeiro dia

| IA | Primeira atividade que pode começar sozinha | Entrega principal e responsável pela escrita | Horas atuais | Total com os novos capítulos aprovados |
| --- | --- | --- | ---: | ---: |
| 1 | Reproduzir a montagem do player em diretório privado e investigar o artefato ausente do Pages. | Integração, registros compartilhados, publicação e verificação pública de Normal e Hard. Preparar a proposta de abertura sem repetição. | 108 | 162 |
| 2 | Começar a campanha Hard em Hoenn com um save novo. Registrar times reais e primeiros confrontos. | Balanceamento de PWT, Eren e Luffy nas duas dificuldades e diário da Hard. A IA 6 fornece os saves correspondentes da Normal. | 138 | 174 |
| 3 | Triar o lote IA 3 da [fila de mapas](mapas-seis-ias-gen1-4.tsv) e medir a duração de rotas com e sem divisa. | Costa, Surf, treinadores, pedras, portos, mergulho, rotas do Atlas e as entradas vistas do mar. | 160 | 216 |
| 4 | Triar o lote IA 4 da mesma fila e cronometrar cavernas, interiores e caminhos terrestres. | Câmaras, sprites no cenário, saídas, cavernas, ginásios extras e estojo de 24 insígnias. | 168 | 226 |
| **5** | Localizar as origens de Phione e cruzar espécies, famílias, habitats e Pokédex da Gen 1–4. | Ecologia, encontros e reprodução. Entregar a prova de ovo de Phione em Normal e Hard. | 116 | 188 |
| 6 | Começar a campanha Normal em Kanto e revisar as falas e os pré-requisitos da jornada com o autor. | Diário da Normal, ritmo por insígnia, roteiro comum, tabela de rivais e decisões do autor. Coordena a leitura conjunta dos dois diários. | 150 | 234 |
| **Total** | | | **840** | **1.200** |

**Previsão de seis semanas**, com as seis IAs em paralelo e até 30 horas produtivas por IA por semana. As 840 h são a soma de esforço de todas as frentes. Incluem 300 h geográficas e 158 h de campanhas integradas. A execução depende da fonte e de ambientes de build/mGBA utilizáveis. No fim da primeira semana, recalcular pela amostra de mapas, pelo acesso à fonte e pelo progresso dos dois saves. Se os novos roteiros forem aprovados, a extensão soma **3 semanas e 360 h**, chegando a **9 semanas e 1.200 h**. Nas 360 h, prever 180 h para os quatro capítulos, 100 h para eventos originais e seus antecedentes, 32 h para abertura e protagonistas e 48 h para integração e retestes.

## Divisão dos seis períodos

| Semana | Entrega que as IAs precisam combinar |
| --- | --- |
| 1 | IA 1 registra a base. IAs 2 e 6 iniciam as jornadas. IAs 3 e 4 filtram por acesso nas edições Gen 1–4 e medem um lote piloto. IA 5 lista fontes de Phione e registra a diferença entre guia e regra atual. |
| 2 | IA 1 verifica a entrega pública atual das duas edições quando o Pages estiver corrigido. IA 5 testa Day Care e eclosão. IA 2 compara copas com equipes normais. IAs 3 e 4 trocam as primeiras provas de ida e volta. |
| 3 | Confrontar os percursos com o Atlas, conferir as câmaras e testar o acesso real aos habitats. Os diários da Normal e da Hard registram quando cada encontro de Eren e Luffy foi liberado e quando foi jogado. |
| 4 | Rever identidade visual dos oito ginásios extras, famílias e locais da Pokédex. Testar uma abertura em Sevii além das duas jornadas em curso. Conferir os roteiros nas quatro escolhas de protagonista. |
| 5 | Concluir a fila de mapas aplicáveis, verificar Sootopolis, Titan Cave, Frontier e Galactic, cruzar o ritmo das missões por insígnia e repetir os percursos atingidos pelas correções. |
| 6 | Chegar às Ligas e ao pós-jogo nas duas partidas, interromper e retomar missões após SAVE e Continue, testar os ajustes na versão integrada e conferir as duas ROMs no site. |

## Onde uma frente afeta a outra

| Recurso compartilhado | Quem escreve e quem confere | Condição para juntar o trabalho |
| --- | --- | --- |
| Divisas, entradas secas/molhadas, retornos e câmaras | IA 3 responde pelo mapa marítimo e IA 4 pelo mapa de seu lote. A que identifica uma falha no mapa da outra entrega mapa, coordenadas e estado. | Formar um único par de entradas/saídas para conferência. Ver o vizinho antes da travessia, atravessar e voltar pelos dois lados, na maré ou no estado de missão aplicável. |
| Layouts, bancos de tiles, grupos de mapas, constantes de IDs e scripts globais | IA 1 integra a mudança compartilhada uma vez. IA 3 e IA 4 fornecem as edições locais e a lista dos consumidores. | Um caso real é `LAYOUT_HOUSE3_FRLG`, usado por pousadas portuárias e interiores dos dois lotes. Validar os consumidores de ambos antes do aceite. |
| Terreno, espécie local, gatilho de encontro e AREA da Pokédex | IAs 3/4 controlam terreno e colisões. IA 5 controla as tabelas, regra de ovo e localização indicada. Se a mesma alteração exigir escrever num único arquivo, o responsável pelo mapa aplica o trecho combinado. | IA 5 prova em jogo que se chega ao habitat. Para Phione, verificar exclusivamente o ovo de Manaphy + Ditto, nas duas ordens, sua eclosão, SAVE/Continue e que Phione + Ditto não gera Phione. Remover captura/presente e corrigir a indicação na Pokédex. Preservar Manaphy na história e no seu encontro. |
| Seleção de personagem, identidade dos três rivais, flags de missão, itens únicos e saves antigos | IA 6 mantém a [tabela narrativa](roteiros-gen1-4/README.md). IA 1 coordena a alocação dos IDs/flags após confrontá-los com a fonte. Cada autora de capítulo altera seu script local. | Conferir os quatro protagonistas, os três rivais distintos, retorno à missão, ordem dos capítulos, bolsa cheia e captura anterior. Um save antigo deve manter progresso e protagonista. |
| Equipes, gatilhos dos viajantes e dificuldade | IA 2 altera equipes/regras de batalha. IA 6 registra problema narrativo ou de pré-requisito. IA 1 integra eventuais alterações à progressão compartilhada. | IA 2 e IA 6 repetem o confronto nas duas dificuldades com o mesmo marco de insígnias e equipes plausíveis, e anotam o efeito na jornada seguinte. |
| ROMs, manifestos, diretório de staging e GitHub Pages | IA 1 é a única a montar a candidata comum e publicar. As demais produzem builds e provas em seus ambientes. | Verificar os hashes de Normal e Hard, o conjunto publicado e a preservação das versões externas ao projeto. Um resultado do emulador de uma branch identifica aquela ROM; para o aceite, repetir os trechos afetados na candidata. |

A fonte confirma os acoplamentos. A camada Titan lê as células do cenário e verifica se há um ator ou uma saída na coordenada usada pela história. Um mapa e um roteiro podem se integrar sem conflito textual e ainda pôr um NPC no lugar errado. O empacotador escreve em `roms/` e nos manifestos quando recebe o destino canônico. O Pages usa uma pasta de staging comum e a rotina existente verifica cinco edições. [Camada Titan](../tools/hoenn/prepare_titan_story.py) · [Empacotador](../tools/hoenn/package_versions.py) · [Montagem do site](../tools/hoenn/stage_pages.py) · [Workflow de publicação](../.github/workflows/pages.yml)

## Inventário e isolamento

O [inventário original](../docs/design/revisao-integral-2026-11-26/inventario-mapas.json.gz) contém 1.383 mapas alterados e 232 afetados por recurso compartilhado. A fila TSV atribui cada `map_id` uma vez. IA 3 recebe as categorias `marine_route`, `port` e `underwater` (944 entradas). IA 4 recebe as demais (671 entradas). A comparação dos conjuntos deu 1.615 IDs distintos, sem duplicados ou lacunas. Esses números são de triagem. Em cada lote registrar o que é alcançável na Gen 1–4 ou afeta seus recursos e excluir da execução o que for exclusivo de outras edições.

Os dois lotes compartilham um ID de layout, quatro bancos gráficos primários e vinte secundários. Para um consumidor novo ou uma borda entre lotes, usar o mesmo critério por ID e avisar a IA 1. Na [fila](mapas-seis-ias-gen1-4.tsv), cada linha indica mapa, categoria, efeito direto ou indireto, layout e responsável. Cada IA guarda os resultados no relatório do seu lote. A IA 1 consolida a cobertura. [Guia de câmera e divisas](SKILL-DIVISAS-E-CAMERAS.md)

Cada IA usa uma branch de trabalho própria, saída de compilação, fonte de trabalho, diretório temporário, saves e relatórios próprios. Uma cópia original congelada pode ser compartilhada somente para leitura. Em uma mesma máquina, inclusive com worktrees diferentes, separar também saídas com caminho absoluto e caches graváveis. Se uma ferramenta usar um caminho fixo que não permita isolamento, executar as chamadas àquela ferramenta em sequência. O diretório canônico de distribuição e o ambiente Pages ficam com a IA 1.

Para entregar um lote à IA 1, registrar SHA de origem e da mudança, caminhos alterados, ROM e SHA-256 por edição testada, mapa/flag/item compartilhado, resultados e reteste necessário. A IA 1 compara os diffs e os recursos lógicos entre lotes, integra um de cada vez a uma branch comum, recompila e encaminha os retestes às respectivas responsáveis. Coordenadas, flags e saves compartilhados entram nessa comparação mesmo quando os arquivos Git são distintos. Um defeito comum pode ser diagnosticado por qualquer IA; a correção fica com uma só.

## Aceleração da execução no emulador

A IA 5 e as outras frentes podem usar fast-forward para deslocamentos, trechos repetidos, passos com um ovo e animações. Usar a opção **TEXT SPEED → FAST** no próprio jogo e fazer uma cópia do save antes de repetir um caso. Para confirmar a câmera numa divisa, um sprite, uma fala ou o instante da eclosão, voltar à velocidade normal ou examinar quadro a quadro. Anotar edição, hash da ROM, estado inicial, velocidade e qualquer preparação do save.

O teste de temporização em Titan Cave foi realizado nas duas edições. Os [resultados e o método de reprodução](IA5-VELOCIDADE-E-TEXTO.md) distinguem tempo de relógio, quadros de diálogo e espera eliminada. Para Phione, pode-se usar um save preparado com Manaphy e Ditto disponíveis e acelerar os passos. O teste de obtenção vai da entrega dos pais no Day Care à geração e eclosão do ovo pela ROM. Se um código conceder um ovo ou editar um contador para diagnóstico, registrar essa execução à parte da prova de obtenção.

## Limite entre revisão e implementação

A revisão literária dos capítulos e dos arcos Gen 1–4 guardados cabe no prazo de seis semanas. Abertura e novos episódios entram na ROM depois da aprovação do autor. Na extensão, IA 1 cuida da abertura e integração, IA 2 dos combates, IA 3 de Ho-Oh e do evento Eon, IA 4 de Heatran e do trio dos lagos, IA 5 de Mew, Mewtwo e Deoxys e IA 6 de Arceus e da continuidade dos diálogos. A correção da forma de obtenção de Phione pertence à entrega atual. [Plano editável](https://chatgpt.com/space/page_1991152e6dd08191a7990443da4bba9a)
