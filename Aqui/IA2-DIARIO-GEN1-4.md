# IA 2 · Primeiras partidas Gen 1–4

**[IA C · Evoluções após combate](../docs/design/experiencia-385/README.md)** · Gen 1–4 Normal `a8d264d8` e Hard `df8927e0`, sem alterações nas ROMs. Em cada edição, o mGBA registrou [19 vitórias selvagens, sete contra o nadador e um controle com doce](experiencia-c-385/README.md). Cyndaquil chegou a Quilava em duas batalhas seguidas sem adiantar a EXP. Equipes preparadas fora da campanha contínua.

**[IA C · Condições de evolução](../docs/design/condicoes-385/README.md)** · Gen 1–4 Normal `a8d264d8` e Hard `df8927e0`, sem alteração das ROMs. Em [73 cópias independentes por edição](estabilidade-c/condicoes/README.md), usei Rare Candy ou Dawn Stone pelo menu. Os 38 casos de evolução e 35 sem mudança de espécie por edição passaram por SAVE e Continue. Equipes preparadas em RAM, fora da campanha contínua.

**[IA C · Evoluções especiais](../docs/design/evolucoes-385/README.md)** · Gen 1–4 Normal `a8d264d8` e Hard `df8927e0`, sem alteração das ROMs. Em cópias de `prisao/dezoito.sav`, preparei equipes e itens para [40 testes independentes](estabilidade-c/evolucoes/README.md) por edição. Cada caso inclui Rare Candy pelo menu, SAVE, reinício e Continue. Esses testes ficam separados da campanha contínua.

**[IA C · Duplas da Galactic](../docs/design/duplas-galactic/README.md)** · Gen 1–4 Normal `a8d264d8` e Hard `df8927e0`. Em cópias do save com os 18 recrutas derrotados, testamos uma derrota com cada parceiro, recuperação na entrada, saída pelo navio e três reinícios por percurso. A revanche retomou a dupla pendente. [Percursos, preparação dos PS e provas](estabilidade-c/duplas/README.md).

**[Circuit Town · B2](b2-circuit-town/README.md)** · Em ambas as edições, conferimos a ida e a volta em x=42/43, os dois interiores, a seleção no Atlas 1× e 2×, a balsa via Pallet e o SAVE com reinício. O Continue da B1 manteve a posição e abriu o Atlas em Circuit Town.

**21/12 · L2 · [Curva de Cinnabar](../mods/hoenn/gen1-4-curva-cinnabar/README.md)** · Após o #334, Normal `b7f3af2b` e Hard `de14c088`. Duas pedras a menos acima do ginásio. Manter a diagonal e o Continue em 0x154BC00.

**21/12 · L2 · [Dewford e Cinnabar](../mods/hoenn/gen1-4-praia-dewford/README.md)** · Gen 1–4 Normal `2865acfd` e Hard `3f151d32`. Revistos a banca da ponte grande e o caminho acima da casa e do ginásio. [Provas](l2-praia/README.md) de ida, volta, bloqueios e Continue em terra e Surf.

**21/12 · L2 · [Passagens atrás de telhados, copas e toldo](../mods/hoenn/gen1-4-telhados/README.md)** · Gen 1–4 Normal `2456aac5` e Hard `9a51778a`. Ajustei a colisão de oito ginásios, 17 portos, um toldo e 45 árvores. O ginásio de Cinnabar manteve tamanho, posição e cobertura. O chão visível sob o telhado agora acompanha a margem da ilha. [Passagens no mGBA](../Aqui/provas-ia2-gen1-4/telhados/README.md) · [Inventário e 44 revanches](../Aqui/l2-moradias/README.md).

**20/12 · IA 2 · [Poké Mart de Pallet](provas-ia2-gen1-4/mart-pallet/README.md)** · Gen 1–4 Normal `d7a7ff23` e Hard `02f14c70`. A rua das casas permanece livre. O Mart ocupa quatro árvores inteiras à esquerda do porto. Nas duas edições Red carregou o save anterior, comprou uma Potion, salvou na loja e voltou à rua.

**20/12 · [Rota 97 · Encostas e mata menor](../docs/design/encostas-mata/README.md)** · Normal `d6485cb9` e Hard `be657b92`. A prévia do #310 passou para as duas ROMs com os ajustes solicitados e a migração das baterias dos dois lados. [Provas no mGBA](provas-ia2-gen1-4/encostas-mata/README.md)

**17/12 · IA 2 · [Migração para o Porymap](../Porymap/README.md)** · A partir de `806c4fa`, 2.050 mapas e 10.614 eventos no mesmo projeto. As ROMs remontadas sem edição coincidem byte a byte com Normal `78a573e4` e Hard `0e728a35`. Testei Ctrl+S em uma cópia de 96.8, sem mudar a distribuição. O aviso #278 vale para as seis IAs.

**17/12 · IA 2 · [Seletor de edição no Pages](provas-ia2-gen1-4/publicacao-268/README.md).** A câmera e o cartão chegaram aos downloads Normal `b0607e50` e Hard `148f29e7`. O teste de recuperação do player exige que a lista possa ser carregada de novo sem iniciar o jogo padrão. Preservar os hashes das duas ROMs.

17/12 · [Caso 10 · Conferência do #264](provas-gen1-4/ia3/rota114/braco/README.md). O Pages publicou Normal `cf732c4d` e Hard `73610dd5`. O #265 verifica as quatro saídas pelo recife 92.69 e guarda o braço de 92.74 como ensaio separado. As duas soluções usam o mapa 96.7 e a entrada do Continue em `0x4F3900`. Não empilhar os patches nem trocar os saves de teste.

## 16/12/2026 · [Ligação da Rota 114 ao recife existente](provas-ia2-gen1-4/foz/README.md)

Após o #263, integrei Normal `cf732c4d` e Hard `73610dd5`. As quatro partidas nas duas edições somaram 1.092 passos, 48 ciclos de SAVE e Continue e 96 telas do Atlas. As 11 passagens foram atravessadas nos dois sentidos em cada edição. Aproveitei a análise da IA 3 e mudei o ponto de saída para preservar o Atlas e a Rota 115. O player foi reconstruído localmente e coincidiu com as ROMs. A publicação ainda depende do merge e do Pages.

17/12 · Antecipei a revisão da IA 5 na [foz e no canal](provas-ia2-gen1-4/foz/README.md#surf-pesca-e-pokédex). As 16 capturas com Surf e as três varas permaneceram após reiniciar. As provas incluem os sorteios em três fases e os pinos de Chinchou e Lanturn na AREA. A conferência usou os mesmos arquivos do #264.

**17/12 · IA 2 · [Nove pares de patamares nos sete mapas editados](provas-ia2-gen1-4/retornos-258/README.md)** · A comparação do arquivo #258 com a ROM atual falhava por usar a versão errada. Recuperadas as etapas #256 e #257 em memória, há passagem gravada nos dois sentidos em cinco pares. As quatro voltas calculadas ainda exigem prova. Sem nova visita ou alteração de terreno.

**17/12 · IA 2 · [Caso 14, origem dos desníveis](provas-ia2-gen1-4/retornos-258/origem-264/README.md).** Nos 22 mapas sinalizados, os 571 blocos de salto mantêm direção e posição. Os 42 pares já tinham o mesmo sentido único local na base original. A análise de grade não decide a volta por outros andares ou por eventos. Preservar os atalhos até comprovar um bloqueio no trecho editado.

## 16/12/2026 · [Revisão restrita da faixa de Surf](provas-ia2-gen1-4/piloto-rio-114/FAIXA.md)

Parti dos saves em x=7 e parei em x=70 nas três fileiras editadas de 95.67. A repetição de rochas e vegetação aparece a cada dois tiles. Em cada edição, o centro do marcador saiu do azul em 162 das 192 casas nos dois zooms. As viagens do #259 ficam arquivadas. Nenhuma mudança nos downloads.

## 16/12/2026 · [Caminho de Surf sob a cachoeira](provas-ia2-gen1-4/piloto-rio-114/README.md)

Após os merges #257 e #258 conferi os dois downloads do Pages e o Atlas. No ensaio de ligação, parti da água inferior para os dois destinos com e sem Waterfall e voltei à origem. Reabri os saves do lado do mar e corrigi os bloqueios das colunas 7 e 8 no piloto. Testei as três fileiras nos dois zooms. Faltam a composição da costa, a malha do Atlas, a reserva de memória e a ecologia antes da publicação. O [cruzamento de 22 mapas](provas-ia2-gen1-4/retornos-258/README.md) separa saltos com volta observada de pares de entradas que ainda precisam de prova.

## 16/12/2026 · [Terminal de Cinnabar e Rotas 104, 115 e 123](provas-ia2-gen1-4/recuo/README.md)

O autor pediu para recuar um tile da esquerda do terminal que ultrapassava o contorno da ilha. Ajustei juntos o telhado, a fachada, a janela e o apoio. O mesmo SAVE em (4,15) exige duas soluções conforme o modo de locomoção. Também corrigi o limite de mata da Rota 104 e abri a volta em cinco pontos das Rotas 115 e 123. Cada edição passou por 15 saves anteriores, 32 retomadas novas e 482 passos de controle. Repeti a costa da IA 3, Lavender Norte da IA 4 e a montagem da IA 1 sobre o #256. A revisão dos outros 22 mapas sinalizados e a ligação da Rota 114 continuam abertas.

## 16/12/2026 · [Casos 01 e 02 em Fallarbor](provas-ia2-gen1-4/fallarbor-234/README.md)

O caminho do MART ao ginásio tem duas casas de largura. A fileira sul fica livre até a mata, com as copas inteiras além da passagem. A curva do barranco fica na Rota 114. A primeira solução deixava a copa na posição seguinte. Acrescentei duas linhas de mata após a última casa onde era possível salvar. Testei todas as 20 casas da linha 25, as duas divisas e a porta do ginásio após reiniciar em cada edição. O braço oeste do rio continua fechado. Normal `710ca620` e Hard `7078c669`.

## 16/12/2026 · A oeste de Fallarbor

[Diagnóstico da Rota 114 no #254](provas-ia2-gen1-4/fallarbor-234/rota114/README.md). Na Normal e na Hard, testei as quatro colunas da queda com Waterfall. As três tentativas para oeste depois de Continue chegaram a (0,16), (1,17) e (1,18). A IA 3 pode retomar os seis saves ao conferir a ligação do caso 10. Este diagnóstico mantém os hashes do #254.

## 16/12/2026 · Cinnabar, Lavender Port e Tanoby Ruins

[Casos 06–09, cinco margens e seis divisas](provas-ia2-gen1-4/costa-234/README.md). O caminho da Rota 21 revelou que o topo do ginásio cobria quem surfava em (19,0). A água agora passa entre a rota e o prédio. Guardei a posição da porta e da fachada. Em (8,15), o jogador continua visível a pé e em Surf. As três ilhas da Rota 12 e a saída de Sevault Canyon têm contorno na água. Normal `318566bf` e Hard `79d0515e` partem do #253.

Próxima frente da IA 2 no [#234](alerta-visual-234/README.md) · conferir a mata e o barranco de Fallarbor (01–02), a emenda da Rota 104 (04) e a saída oeste da Rota 114 com a IA 3 (10). Na auditoria 14, só retirar ledges que impeçam o retorno no mapa inteiro.

## 14/12/2026 · Pallet, Rota 115 e Water Path

[Galeria e testes nas duas edições](provas-ia2-gen1-4/alerta-234/README.md). Sobre o par do #247, 44 células mudaram. A resolução do #248 mantém as oito plantas e a migração de saves dos ginásios. A ponte de Pallet conserva dois níveis e usa outra camada de desenho. O Continue recupera a janela salva nos três mapas e na Rota 21 Norte. A segunda rodada incorporou os 24 saves de Water Path publicados no #246. Também passaram os oito cenários por edição com os quatro protagonistas, os caminhos de volta e as três capturas de controle. O gráfico de NPC do #240 passou nos dois atores da Rota 10, sem reaplicar o ensaio antigo.

Naquela revisão, ficaram pendentes as cinco margens, os portos e a ligação oeste de Fallarbor. Para o caso 14, testar ida e volta e retirar apenas ledges que deixam um sentido sem passagem alternativa. As cenas do rival da IA 6 (#238) continuam em revisão própria.

**Histórico anterior ao #240 · Rota 10 · [controle do caso 13](alerta-visual-234/README.md#controle-negativo-do-caso-13).** O quadro de 16 × 32 dos NPCs 5 e 3 chega à memória de vídeo com apenas dez linhas contendo pixels. A verificação local rejeitou o mesmo quadro nas duas edições. Corrigir o gráfico compartilhado e revisar as 17 referências em 12 mapas.

## 14/12 · Correções prioritárias dos exteriores

[Reprodução no mGBA e fila #234](alerta-visual-234/README.md). Confirmados no par do #230 o passo bloqueado em Pallet, a meia pedra da Rota 115, a saída fechada da Rota 114, as três margens na Rota 12, o NPC 5 da Rota 10 parcialmente oculto e a presença precoce dos Rockets. A IA 2 escreve nos exteriores, inclusive da Rota 12. Tratar 01–10 e 12–13 com as respectivas frentes. Em 14, remover somente os saltos que tornam o trajeto de mão única. Em 15, sincronizar a rua com a IA 6. Em 16, ajudei a reproduzir o primeiro convite de Brendan nos quatro portos com Leaf em Kanto. Conferir os exteriores com a IA 6 (#238). A preparação das cenas não comprova acesso normal nem correção.

## 13/12/2026 · IA 2 · Campanha e duelos nos pares do #226 e do #228

Pedido literal — “Tem um novo alerta, continue”. O alerta #225 vale para cada PR. Conferir a última main, os dois jogos em roms/ e os documentos afetados. Se o jogo mudar, entregar no mesmo PR ambos os GBAs na raiz de roms/, o SHA256SUMS, a montagem e as provas. Este lote só acrescenta testes e documentação. A Normal 51239ba9 e a Hard 65899419 do #226 coincidiram com o Pages. Após o #227 e a integração de Harden no #228, repeti o teste na main 6b8a9bc9. Os novos downloads também coincidiram byte a byte com a pasta, Normal 37d8fa0f e Hard 1c5db7d2.

A IA 1 integrou o #219 no #221. Nas duas versões testadas, os quatro saves antigos abriram a estreia ou a revanche correta de Lorelei. Depois de Porygon o distribuidor de Oldale ficou ausente e Lilycove só ofereceu Slateport e sair. Em cópias separadas preparei a distribuição do Eon Ticket e, após a primeira viagem, o Old Sea Map e sua autorização. Os quatro retornos finais preservaram Latios em A ou Latias em B e Mew no PC. Cada versão tem 32 SAVs e 172 telas.

No #228, o controle venceu 8/24 na Normal e 4/24 na Hard. Dos 12 duelos adicionais com Surf, um mudou de resultado. O teste usou equipes geradas em memória. A suíte local passou com 1.246 testes e 50 pulados. Os 16 testes de controle das provas também passaram. Corrigi conferir_lorelei.py --integrada para ler os registros do #221 e impedir que a opção de empacotar substitua as provas do #219.

[Viagens no #228](provas-ia2-gen1-4/crise-sootopolis/ilhas-228/README.md) · [Histórico do #226](provas-ia2-gen1-4/crise-sootopolis/ilhas-226/README.md) · [Duelos, limites e reprodução](provas-ia2-gen1-4/crise-sootopolis/niveis-228/README.md) · [Planilha 28ea00f9](provas-ia2-gen1-4/crise-sootopolis/niveis-228/duelos.tsv)

Próximos testes — repetir as rotas 106 e 112 e o convés com outro inicial, trocas e cura. Para validar a obtenção dos dois itens de viagem, usar os saves de balcao quando os roteiros do cartógrafo e da marinheira estiverem aprovados e implementados.

## 13/12/2026 · Dois títulos nas quatro campanhas

Na entrada de Lorelei, a primeira fala parecia a mesma. A terceira espécie revelava a diferença. Após reiniciar na sala, a edição publicada consultava o título de Hoenn para decidir a revanche de Kanto. A [correção para a IA 1](../mods/hoenn/gen1-4-regiao-continue/README.md) recupera a região do mapa. Repeti as lutas nas duas edições com os mesmos saves e reabri 234 baterias de campanhas antigas.

Nas candidatas sobre o #215, A concluiu Kanto e B concluiu Hoenn. A mãe entregou o S.S. Ticket uma vez, após o título de Hoenn. Escolhi vermelho em A e azul em B. Joguei Porygon antes das quatro capturas em A e depois delas em B. Castform e os quatro lendários permaneceram no PC. Em cópias separadas fiz a ida e volta de Birth Island com o AuroraTicket de Mossdeep, resolvi o triângulo e capturei Deoxys com uma Master Ball de teste por cópia. Foram 104 novas gravações e 604 telas. Red usou os atalhos de deslocamento, texto FAST e quatro Master Balls extras em cada cópia de captura.

[Continuar antes ou depois da Creation Cave](provas-ia2-gen1-4/crise-sootopolis/DUAS-LIGAS.md) · [Normal com dois títulos](provas-ia2-gen1-4/crise-sootopolis/segundo-hall/Normal.zip) · [Hard com dois títulos](provas-ia2-gen1-4/crise-sootopolis/segundo-hall/Hard.zip)

Para retomar, usar as baterias de dois títulos nas duas ordens. Conferir Faraway Island e o vínculo entre a cor da TV e o encontro de Southern Island. A avaliação de dificuldade ainda precisa de equipes com níveis próximos.

## 12/12/2026 · Da 23ª insígnia ao Hall da Fama

Na Normal e na Hard, a ordem A conquistou Hoenn e a B conquistou Kanto. As quatro partidas de Red reabriram na v12 em casa, com as 24 insígnias, a seletiva vencida e os itens da Galactic. Entre as retomadas testadas estão a escolta em Surf, a recusa de um selo, a derrota na Elite e a gravação automática do Hall.

Na seletiva, o nível máximo de cada adversário ficou em 17. Swampert estava no 37 ou 38 e os cinco reservas, entre 4 e 12. Ainda precisamos medir a dificuldade com uma equipe de níveis próximos. Em Hoenn, a primeira derrota arquivada ocorreu em Phoebe depois de várias tentativas de usar Surf contra Cacnea na sala de Sidney. A revanche usou Ice Beam e chegou ao título.

[Relatório com 154 saves, 796 telas e reprodução](provas-ia2-gen1-4/crise-sootopolis/README.md) · [Normal](provas-ia2-gen1-4/crise-sootopolis/retorno/Normal.zip) · [Hard](provas-ia2-gen1-4/crise-sootopolis/retorno/Hard.zip)

Próximo trecho — continuar de `A/pos-jogo.sav` para Kanto ou de `B/pos-jogo.sav` para Hoenn, conferindo falas, missões e os dois títulos na mesma bateria.

## 12/12/2026 · De Fiery Path à crise climática

Retomei a mesma partida de cinco insígnias em duas ordens por edição. Os trechos antes separados agora usam a gravação anterior até a 23ª insígnia. As quatro partidas passaram pelos portos, pelos seis encontros restantes de Eren e Luffy e pelos reencontros com 19, 20 e 21 insígnias. A Hard B registrou quatro derrotas contra Bugsy logo no início. No total houve 336 vitórias e 12 derrotas. O avanço rápido, o texto FAST e o posicionamento assistido reduziram o tempo por trecho. O nível do inicial e os atalhos herdados limitam as conclusões sobre dificuldade.

Duas falhas apareceram ao seguir a campanha. As vitórias em Hoenn faziam Norman repetir a demonstração de Wally. Depois de vencer com Steven no Centro Espacial, o jogador conversava com a sala vazia. Repeti os dois casos com a correção e conferi a volta à casa antes e depois da aliança com Giovanni. A variante que inclui a oficina e Lavaridge passou por Flannery, Norman e a conversa de Steven em ambas as edições.

[360 saves da campanha, 48 de controle e capturas](provas-ia2-gen1-4/campanha-v11/README.md) · [Correções e integração](../mods/hoenn/gen1-4-norman/README.md)

Próximo trecho em cada ZIP — partir de `A/clima/clima.sav` e `B/clima/clima.sav`. O guia de Mossdeep indica a crise climática. Preservar os quatro percursos ao avançar até Rayquaza, resgate, capítulos seguintes, última insígnia e Ligas. Repetir os encontros com uma equipe de níveis próximos em uma série separada.

## 12/12/2026 · Duas ordens, quatro portos e reencontros

A candidata de campanha do #183 passou pelas quatro travas antes das insígnias 7, 11, 15 e 18 nas duas ordens, na Normal e na Hard. Foram 136 batalhas e 138 saves reabertos no mGBA com avanço rápido e texto FAST. Bugsy e Oak concentraram as 14 derrotas de ginásio. A retomada preservou os portos e as insígnias em todas elas. No pós-jogo, a segunda etapa de Porygon conservou as quatro vitórias.

O teste isolado em Pallet começou com Swampert 37 e 129 PS. Com cinco reservas nos níveis 8 a 10, May abriu com Mudkip 8. Na cópia com Swampert sozinho, May abriu com Swampert 37. O controle passou de três vitórias para três derrotas em cada edição. Com a equipe de Blastoise e o protagonista Red recuperado, a última Leaf da Rota 19 venceu na Hard e perdeu na Normal. As partidas partiram de marcos antigos com atalhos, em trechos independentes. [Percursos e limitações](provas-ia2-gen1-4/campanha-portos/README.md) · [Tabela dos combates](provas-ia2-gen1-4/campanha-portos/batalhas.tsv)

## 11/12/2026 · Concursos, arenas e Hall da Fama

Fechamos os 12 IDs restantes da fila nas duas edições. Dez tiveram entrada e saída pelo evento. ContestHall é a base das cinco categorias e a Rota 104 protótipo tem uma única casa sem acesso identificado. São 142 percursos na candidata corrigida e 141 na pública por edição. As 32 baterias incluem os retornos aos saguões e o título de Hoenn depois do Continue. [Matriz, capturas e reprodução](provas-ia2-gen1-4/salas-de-evento/README.md)

## 11/12/2026 · Acessos dirigidos e correção em Four Island

Confirmamos a primeira chegada pela costa e pela casa em Four Island, o SAVE e o Continue nas duas candidatas corrigidas. A despedida do rival agora permite ficar na ilha ao entrar pela coluna zero. O controle da Rota 4 partiu do save de Kanto após Eren. Os percursos da recepção da Frontier e do atendente do PWT também passaram. A matriz desta rodada reúne os testes dos 144 IDs, as pendências e as provas de compatibilidade com a loja de Dewford e o circuito do terceiro rival. [Matriz, capturas e saves](provas-ia2-gen1-4/acessos-dirigidos/README.md)

## 10/12/2026 · Matriz de rotas e cidades após o PR #168

Nas duas ROMs Gen 1–4 públicas, confirmamos uma ida e volta seguida de SAVE e Continue em 111 dos 144 mapas atribuídos à IA 2. Seis mapas por edição passaram de novo com a primeira insígnia da outra região. Os 234 saves estão disponíveis para retomar as viagens, e os 33 IDs pendentes têm uma indicação de acesso na matriz. O posicionamento inicial perto de cada passagem deixa a jornada desde a abertura e a comparação entre ordens de ginásio para as etapas de campanha. [Matriz, saves e método](provas-ia2-gen1-4/rodada-144/README.md)

30/11/2026. Branch `work/ia2-gen1-4-hoenn`, base `4037467729fa85b9c874db672a09b169393efe98`. As duas partidas começaram pelo menu NEW GAME, com Red em Littleroot e Mudkip como inicial. Usei mGBA 0.10.5 com entradas por quadro, fast-forward durante os trechos repetitivos e a opção de texto FAST do próprio jogo. Os confrontos foram jogados com controles. O atalho de cura usado na viagem antes de Eren está registrado junto ao teste.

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

## 1/12/2026 · A primeira insígnia da Hard

Continuei da bateria da Rota 103. Birch entregou a Pokédex, May deu cinco Poké Balls e a mãe entregou os Running Shoes. Capturei um Paras nível 3 na Rota 101. Depois da demonstração com Wally, Norman confirmou que já podia ser desafiado. Em uma tentativa a partir de um checkpoint no ginásio, o Spinda nível 7 derrubou Mudkip nível 7, com 20/24 PS, com Double-Edge no primeiro turno. Retomei antes do duelo com Norman e segui para Rustboro. [Double-Edge de Spinda](provas-ia2-gen1-4/hard-norman-first-turn-1.png)

Em Petalburg Woods, o recruta Aqua apareceu com zero insígnias. Mudkip derrotou o Poochyena nível 5. Em Rustboro, Tommy usou dois Geodude. Na primeira tentativa contra Roxanne, Geodude nível 10 respondeu ao Water Gun com Earthquake e derrubou Mudkip nível 11 de 33/33 PS. [Earthquake na primeira tentativa](provas-ia2-gen1-4/hard-geodude-reaction1.png)

Na revanche, Roxanne levou **Geodude nível 8 e Nosepass nível 12**. Mudkip entrou no nível 11, com Paras nível 4 na equipe. Dois X Defense e quatro Potions comprados no jogo mantiveram Mudkip em campo. Usei Growl para reduzir o dano de Head Smash e Water Gun para acabar com Nosepass e, depois, Geodude. Nosepass também usou Earthquake, Steel Beam e recuperou PS. Mudkip terminou no nível 12 com **19/35 PS**. [X Defense aplicado](provas-ia2-gen1-4/hard-nosepass-xdef-turna.png) · [Vitória](provas-ia2-gen1-4/hard-roxanne-defeated.png)

Recebi a **Stone Badge**, salvei pelo menu e reabri em outro núcleo mGBA. A bateria volta ao interior do ginásio, com **1 insígnia no Trainer Card**, 2 Pokémon na Pokédex e 0:53 no relógio do jogo. A tela inicial de Continue exibe 2 no campo BADGES, como registrado abaixo. Os arquivos da ROM foram mantidos nos hashes do primeiro lote. [Entrega da insígnia](provas-ia2-gen1-4/hard-badge-award.png) · [Trainer Card](provas-ia2-gen1-4/hard-stone-card.png) · [Save Rustboro Hard](provas-ia2-gen1-4/Rustboro-Stone-Hard.sav)

### May na Normal e variação dos níveis

A partida Normal de comparação chegou ao duelo da Rota 103 com Mudkip nível 5 e 20/20 PS. Treecko nível 6 usou Bullet Seed antes de Mudkip agir. Os dois acertos encerraram a batalha. Na Hard anterior, o Treecko nível 1 tirou 10 PS em três acertos e Mudkip venceu. Os confrontos usam partidas e sorteios distintos. [Confronto Normal](provas-ia2-gen1-4/normal-may-matchup.png) · [Dois acertos](provas-ia2-gen1-4/normal-may-loss.png)

Em um ensaio separado, restaurei a mesma conversa com May 12 vezes em cada edição. O atraso antes do início da batalha variou de 0 a 112 quadros. Treecko apareceu entre os níveis **1–7 na Hard e 1–6 na Normal** nessa amostra. Os níveis variaram mantendo a mesma equipe e o mesmo ponto de partida de cada edição. A bateria da campanha Hard foi preservada. [Sorteios Hard](provas-ia2-gen1-4/may-samples-hard.png) · [Sorteios Normal](provas-ia2-gen1-4/may-samples-normal.png) · [Dados](provas-ia2-gen1-4/may-niveis.json)

A IA 6 tem sua própria campanha Normal em Kanto na branch `ia6/campanha-normal-kanto`. No commit `36737fa`, o save mais avançado estava na Rota 1, com zero insígnias. A comparação da Rota 103 acima pertence à cópia de Hoenn da IA 2. [Diário da IA 6](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/blob/36737fa/Aqui/ia6-kanto/README.md)

### Primeiro duelo com Leaf em Kanto

Carreguei cópias da mesma bateria de teste da IA 6 (`a61178c771b12dd385b5090187e9ba5040fe3136d7adfbab44c98e9ae486c0a2`) nas duas ROMs e avancei pelos diálogos com os controles. Squirtle entrou no nível 5 com 20/20 PS e Tackle selecionado. [Bateria de partida da IA 6](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/blob/36737fa/Aqui/ia6-kanto/saves/normal-antes-de-leaf.sav)

| Edição | Adversário | Primeiro turno |
| --- | --- | --- |
| Hard | Bulbasaur fêmea, nível 6 | Bulbasaur agiu primeiro. Leaf Storm derrubou Squirtle com um golpe. [Equipes](provas-ia2-gen1-4/ia6-leaf-hard-matchup.png) · [Golpe](provas-ia2-gen1-4/ia6-leaf-hard-leafstorm.png) · [Resultado](provas-ia2-gen1-4/ia6-leaf-hard-turn1c.png) |
| Normal | Bulbasaur macho, nível 5 | Squirtle usou Tackle primeiro. Bulbasaur respondeu com Leaf Storm e derrubou Squirtle com um golpe. [Equipes](provas-ia2-gen1-4/ia6-leaf-normal-matchup.png) · [Tackle](provas-ia2-gen1-4/ia6-leaf-normal-turn1a.png) · [Golpe](provas-ia2-gen1-4/ia6-leaf-normal-turn1c.png) · [Resultado](provas-ia2-gen1-4/ia6-leaf-normal-zero.png) |

A bateria igual controla a equipe do jogador. Os sorteios trouxeram níveis diferentes para Bulbasaur. A IA 6 também observou outros níveis e golpes na Normal. Leaf Storm encerrou os dois duelos deste ensaio e merece ser incluído nas próximas repetições com iniciais diferentes. [Observações da IA 6](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/blob/36737fa/Aqui/ia6-kanto/README.md)

### Primeiro Eren na Hard

Depois de conquistar a Stone Badge, fui ao porto de Petalburg Coast e recebi o World Ticket gratuito. Peguei a balsa para o porto de Cerulean, saí pela Rota 25 e usei Surf para chegar à cidade. Ao entrar na Rota 4 pelo leste, o primeiro diálogo de Eren apareceu com **uma insígnia total, de Hoenn, e zero de Kanto**. [Bilhete](provas-ia2-gen1-4/hard-ticket2.png) · [Chegada de Eren](provas-ia2-gen1-4/hard-eren1-announcement.png)

Depois de Picnicker Kelsey na Rota 25, usei o atalho autorizado de limpar o veneno e restaurar Mudkip de 8/39 para 39/39 PS em uma cópia de trabalho. Level, atributos, golpes, posição e insígnias foram preservados. A bateria da Stone Badge é anterior ao atalho. Do ponto da cura até Eren, avancei com os controles, e Mudkip aprendeu Surf pelo menu. [Registro da preparação](provas-ia2-gen1-4/rota25-preparacao-hard.json)

Eren trouxe **Larvitar e Gible, ambos no nível 6**. Mudkip nível 14 entrou com 33/39 PS, derrubou Larvitar com um Surf e Gible com dois. Gible tirou 12 PS entre os golpes. Mudkip terminou com **21/39 PS**, Paras nível 4 ficou na reserva e a vitória rendeu 3.000. [Larvitar](provas-ia2-gen1-4/hard-eren1-larvitar.png) · [Gible](provas-ia2-gen1-4/hard-eren1-gible.png) · [Vitória](provas-ia2-gen1-4/hard-eren1-win.png) · [Prêmio](provas-ia2-gen1-4/hard-eren1-prize.png)

Gravei pelo menu e reabri a bateria em outro núcleo mGBA. Cruzei de novo o ponto da Rota 4 nos dois sentidos e Eren não reapareceu. O menu SAVE em Kanto mostrava zero insígnias. Após Continue, o Trainer Card confirmou Hoenn 1/8, Kanto 0/8 e total 1/24. A bateria descende da cópia preparada na Rota 25 e tem SHA-256 `e3cb841ba0059d5c95f6df752483965cd48e15f10af74cb66b0ac5a0f9a484f4`. [Menu SAVE](provas-ia2-gen1-4/hard-eren1-save-confirm.png) · [Reteste na Rota 4](provas-ia2-gen1-4/hard-eren1-continued-no-repeat.png) · [Insígnias Hoenn](provas-ia2-gen1-4/hard-eren-card-page1.png) · [Insígnias Kanto](provas-ia2-gen1-4/hard-eren-card-page2.png) · [Save após Eren](provas-ia2-gen1-4/Route4-Eren1-Hard-atalho.sav)

### Comparação de Eren com o mesmo save

Gravei antes da abordagem em Cerulean, após Mudkip aprender Surf. Carreguei a mesma bateria em núcleos novos para as duas ROMs e entrei na Rota 4 pelo leste. O save vem da Hard e inclui a cura da Rota 25. Ele tem uma insígnia total, Mudkip nível 14 com 33/39 PS e Paras nível 4 com 18/18 PS. A campanha Normal da IA 6 tem sua própria bateria. [Save anterior a Eren](provas-ia2-gen1-4/Route4-before-Eren-shared.sav)

Variei a pausa após a entrada na Rota 4 em 12 tentativas por edição e li os níveis e atributos dos dois adversários já carregados. Cada edição gerou níveis entre 4 e 11 para pelo menos um dos dois Pokémon. Na pausa de zero quadros, Larvitar veio no nível 5 nas duas. O Gible da Normal, nível 4, caiu com um Surf e Mudkip terminou com 33/39 PS. O Gible da Hard, nível 11, resistiu a Surf e derrubou Mudkip e Paras. [Gible Hard](provas-ia2-gen1-4/hard-eren-shared-gible.png) · [Derrota Hard](provas-ia2-gen1-4/hard-eren-shared-loss-cash.png) · [Vitória Normal](provas-ia2-gen1-4/normal-eren-shared-win.png)

| Níveis de Larvitar e Gible | Hard | Normal |
| --- | --- | --- |
| 7 e 5 | Um Surf por adversário, vitória com 33/39 PS. [Gible nível 5](provas-ia2-gen1-4/hard-eren-equal-gible.png) · [Após Surf](provas-ia2-gen1-4/hard-eren-equal-gible-turn1.png) | Um Surf por adversário, vitória com 33/39 PS. [Gible nível 5](provas-ia2-gen1-4/normal-eren-equal-gible.png) · [Após Surf](provas-ia2-gen1-4/normal-eren-equal-gible-turn1.png) |
| 9 e 6 | Larvitar caiu com um Surf. Gible resistiu ao primeiro Surf, tirou 10 PS com Earthquake e caiu no segundo. Vitória com 25/41 PS após subir ao nível 15. [Earthquake](provas-ia2-gen1-4/hard-eren-equal9-detail298.png) · [Vitória](provas-ia2-gen1-4/hard-eren-equal9-after.png) | Um Surf por adversário. Vitória com 35/41 PS após subir ao nível 15. [Gible nível 6](provas-ia2-gen1-4/normal-eren-equal9-gible.png) · [Vitória](provas-ia2-gen1-4/normal-eren-equal9-after.png) |

No par de níveis 9 e 6, Gible da Hard tinha 24 PS máximos e 9 de Defesa Especial. Na Normal tinha 23 PS e 8 de Defesa Especial. Os pares igualam os níveis e a equipe do jogador. Os sorteios de batalha foram independentes. A bateria Normal gravada após a vitória no par 9 e 6 também passou em Continue e na travessia do ponto nos dois sentidos. [Amostra e atributos](provas-ia2-gen1-4/comparacao-eren-rota4.json) · [Save após Eren na Normal](provas-ia2-gen1-4/Route4-Eren1-Normal-comparacao.sav) · [Reteste](provas-ia2-gen1-4/eren-normal-no-repeat.png)

### Cobertura existente do PWT

O relatório de arena que já está na base tem os mesmos SHA-256 das duas ROMs usadas neste diário. A equipe preparada com atributos normais e o jogador automático fizeram 4 vitórias e 2 derrotas na Copa da Geração 1 da Normal e 3 vitórias e 2 derrotas na Copa da Geração 4 da Hard. Os dois retornaram ao saguão com zero BP e recuperaram a equipe inicial. As copas têm adversários diferentes. Fica pendente repetir a mesma copa e fazer a inscrição e as lutas com equipes das campanhas. [Relatório de arena](../mods/hoenn/pwt-arena-positions/README.md) · [Manifesto de hashes](../mods/hoenn/pwt-arena-positions/validation.json)

### Rota 116 e pré-requisito de Dewford

Em um percurso separado, anterior ao atalho da Rota 25, peguei a balsa de Petalburg Coast para Dewford via West Coast. O porto desembarcou na Rota 107. Atravessei para a cidade usando Surf e o guarda do ginásio informou que o líder estava ocupado com a Team Aqua. De volta ao percurso de Rustboro, o funcionário da Devon indicou o túnel. A sequência da história exige recuperar os Devon Goods em Rusturf após a primeira insígnia. [Porta do ginásio](provas-ia2-gen1-4/hard-dewford-gym.png) · [Fala do funcionário da Devon](provas-ia2-gen1-4/hard-rusturf-quest-end.png) · [Ordem das missões](../docs/historia-e-missoes.md#hoenn)

Venci o primeiro Machop da Rota 116, ensinei Surf a Mudkip e gravei antes das próximas batalhas da rota. O Continue reabriu na Rota 116 e o Trainer Card confirmou uma insígnia. O save saiu de Rustboro antes da viagem a Kanto e tem SHA-256 `5222e88cfc740605938a89ed3db7e49b9b503db6eccec0471c4435a5e5742dbb`. [Save na Rota 116](provas-ia2-gen1-4/Route116-Rusturf-Hard.sav) · [Posição após Continue](provas-ia2-gen1-4/hard-116-continue-field.png) · [Trainer Card](provas-ia2-gen1-4/hard-116-card.png)

### Contagem de insígnias na tela inicial

Ao reiniciar no mGBA, a tela de Continue mostra **BADGES 2** no save de Rustboro e nos dois saves pós-Eren. Em Rustboro, o menu SAVE mostra **BADGES 1**. Na Rota 4, o menu SAVE da Hard mostra **BADGES 0**. Dentro do jogo, os Trainer Cards de Rustboro e da Rota 4 mostram **Hoenn 1/8, total 1/24**. Em Kanto, o cartão confirma **0/8** nas duas edições. O save da Rota 116 reproduz a mesma divergência entre Continue e Trainer Card. As evidências confirmam a divergência de exibição e a conservação da Stone Badge. A causa da contagem no menu inicial ainda precisa ser isolada. [Rustboro Continue](provas-ia2-gen1-4/hard-one-badge-continue-menu.png) · [Rustboro SAVE](provas-ia2-gen1-4/hard-one-badge-save-confirm.png) · [Rota 4 Continue Hard](provas-ia2-gen1-4/hard-eren1-continue-menu.png) · [Rota 4 Continue Normal](provas-ia2-gen1-4/eren-normal-continue-menu.png) · [Normal Trainer Card Hoenn](provas-ia2-gen1-4/eren-normal-card-hoenn.png) · [Normal Trainer Card Kanto](provas-ia2-gen1-4/eren-normal-card-kanto.png) · [Rota 116 Continue](provas-ia2-gen1-4/hard-116-continue-menu.png)

### Segunda insígnia em Kanto

Após a pergunta do autor sobre a ordem dos ginásios, testei Petalburg e uma alternativa em Kanto. Norman estava disponível com zero insígnias, antes de Roxanne. Depois da Stone Badge, o guarda de Petalburg barrou a entrada e citou a Team Aqua, como em Dewford. A partir da mesma campanha Hard, em um percurso anterior à cura da Rota 25, peguei a balsa de Petalburg Coast para Cinnabar. O ginásio abriu com a Stone Badge como única insígnia total. Respondi aos seis quizzes para chegar a Blaine. [Petalburg bloqueado](provas-ia2-gen1-4/norman-gym-entry.png) · [Entrada no ginásio de Cinnabar](provas-ia2-gen1-4/hard-blaine-gym.png)

Na primeira tentativa, Ponyta nível 10 atacou primeiro com Wild Charge e derrubou Mudkip nível 12 de 35/35 PS. Retomei antes do desafio e acrescentei quatro Rare Candies em um espaço vazio da bolsa da cópia de trabalho, para acelerar a evolução. Usei os itens, evoluí Mudkip para Marshtomp no nível 16 e ensinei Mud Shot pelos menus do jogo. [Wild Charge](provas-ia2-gen1-4/blaine-wild-charge.png) · [Nocaute](provas-ia2-gen1-4/blaine-mudkip-first-loss.png) · [Itens e preparação](provas-ia2-gen1-4/cinnabar-preparacao-hard.json) · [Evolução](provas-ia2-gen1-4/blaine-evo-move-prompt.png)

Na revanche, Ponyta nível 10 usou Flare Blitz e tirou 10 PS. Growlithe nível 15 usou Intimidate e tirou 27 PS com Outrage. Marshtomp venceu cada um com um Surf e terminou com **13/50 PS**. Blaine entregou a Volcano Badge e TM38 Fire Blast. O SAVE foi reaberto em outro núcleo mGBA e o Trainer Card confirmou **Hoenn 1/8, Kanto 1/8, total 2/24**. O save inclui o atalho de treinamento e tem SHA-256 `35e226c76352696ec324bc6decf2a863090b83d1b1a07b54c195ca95bc284def`. [Flare Blitz](provas-ia2-gen1-4/blaine-ponyta-flare-blitz.png) · [Outrage](provas-ia2-gen1-4/blaine-growlithe-outrage.png) · [Vitória](provas-ia2-gen1-4/blaine-victory.png) · [Cartão de Hoenn](provas-ia2-gen1-4/blaine-card-hoenn.png) · [Cartão de Kanto](provas-ia2-gen1-4/blaine-card-kanto.png) · [Save de Cinnabar](provas-ia2-gen1-4/Cinnabar-Volcano-Hard-atalho.sav)

### Primeiro Luffy na Rota 106 com insígnias de Hoenn e Kanto

Voltei de Cinnabar pela balsa, curei a equipe no Centro Pokémon antes de sair e desembarquei na Rota 107. De Dewford, saí pelo norte em `(14,0)` e entrei na Rota 106 em `(74,19)`. Verifiquei a mesma divisa em duas baterias, carregadas a frio em cada ROM. Na bateria com a Stone Badge de Hoenn, aguardei 480 quadros e Luffy não apareceu. Com a Stone Badge e a Volcano Badge de Kanto, Luffy abordou na chegada. O ginásio de Dewford ficou fora desse percurso. [Divisa Hard com uma](provas-ia2-gen1-4/hard-luffy-one-no-trigger.png) · [Divisa Normal com uma](provas-ia2-gen1-4/normal-luffy-one-no-trigger.png) · [Abordagem Hard](provas-ia2-gen1-4/hard-luffy-two-badge-trigger.png) · [Abordagem Normal](provas-ia2-gen1-4/normal-luffy-two-badge-trigger.png)

No ensaio com duas insígnias, usei cópias do mesmo save Hard, que descende do atalho de treinamento em Cinnabar. Marshtomp nível 16 entrou com 50/50 PS e Paras nível 4 ficou na reserva. Nas duas edições, Luffy trouxe **Solrock nível 7 e Lotad nível 8**. Surf derrubou Solrock. O primeiro Rock Smash reduziu a Defesa de Lotad, que respondeu com Energy Ball. O segundo Rock Smash encerrou o duelo e rendeu 3.000. Os atributos e o dano são de uma execução por edição. [Equipe inicial Hard](provas-ia2-gen1-4/hard-luffy-first-foe.png) · [Equipe inicial Normal](provas-ia2-gen1-4/normal-luffy-first-foe.png) · [Atributos e sequência](provas-ia2-gen1-4/comparacao-luffy-rota106.json)

| Edição | Energy Ball | PS de Marshtomp após a vitória |
| --- | ---: | ---: |
| Hard | 36 de dano | 14/50. [Golpe](provas-ia2-gen1-4/hard-luffy-energy-ball.png) · [Vitória](provas-ia2-gen1-4/hard-luffy-battle-win.png) |
| Normal | 28 de dano | 22/50. [Golpe](provas-ia2-gen1-4/normal-luffy-energy-ball.png) · [Vitória](provas-ia2-gen1-4/normal-luffy-battle-win.png) |

Gravei as duas vitórias pelo menu. Após Continue em núcleos novos, voltei a Dewford e cruzei a divisa outra vez. Luffy não reapareceu. A bateria Normal é do ensaio com a equipe Hard, e a comparação com a bateria da campanha da IA 6 permanece pendente. [Save Hard](provas-ia2-gen1-4/Route106-Luffy1-Hard-atalho.sav) · [Save Normal](provas-ia2-gen1-4/Route106-Luffy1-Normal-atalho.sav) · [Reteste Hard](provas-ia2-gen1-4/hard-luffy-cold-no-repeat.png) · [Reteste Normal](provas-ia2-gen1-4/normal-luffy-cold-no-repeat.png) · [Controle com uma insígnia](provas-ia2-gen1-4/Dewford-antes-Luffy-1.sav) · [Save antes de Luffy com duas](provas-ia2-gen1-4/Dewford-antes-Luffy-2-atalho.sav)

### Rusturf, segunda insígnia e primeiro Luffy

Este percurso de Hoenn retoma a bateria pós-Eren da Hard. O percurso de Cinnabar com a Volcano Badge tem uma bateria própria. Em Rusturf, o recruta Aqua enfrentou Mudkip nível 14 com Poochyena nível 10. Venci com Surf e o jogo colocou os Devon Parts no bolso de itens-chave. Voltei à Devon e entreguei a carta a Steven na Granite Cave. Usei teletransporte para encurtar as viagens e os percursos internos dos ginásios. Entrei nos ginásios pela porta da cidade e acionei os treinadores por controles. [Devon Parts](provas-ia2-gen1-4/luffy-rota106/red-rusturf-devon.png) · [Steven](provas-ia2-gen1-4/luffy-rota106/red-steven-tm.png)

Brawly venceu a equipe de Mudkip e Paras em Dewford. Em Lavaridge, Flannery também venceu. Os combates com os treinadores do ginásio renderam experiência para a evolução de Mudkip no nível 16. Marshtomp aprendeu Mud Shot. Na revanche, o Torkoal de Flannery sobreviveu e a equipe voltou ao Centro Pokémon. Em Mauville, venci Wally e entrei no ginásio. Wattson levou Magnemite nível 13, Voltorb nível 10 e Electrike nível 15. Marshtomp venceu com Mud Shot e terminou com 12/50 PS. Paras estava no nível 4. A Dynamo Badge foi a segunda. O Trainer Card mostrou Hoenn 2/8 e total 2/24. [Evolução](provas-ia2-gen1-4/luffy-rota106/red-marshtomp.png) · [Vitória](provas-ia2-gen1-4/luffy-rota106/red-wattson-vitoria.png) · [Insígnia](provas-ia2-gen1-4/luffy-rota106/red-wattson-insignia.png) · [Trainer Card](provas-ia2-gen1-4/luffy-rota106/red-cartao-dois.png) · [Bateria Hard](provas-ia2-gen1-4/luffy-rota106/Mauville-Dynamo-Hard.sav)

Depois da cura, salvei a um passo da saída da Granite Cave. Reabri cópias da mesma bateria nas duas ROMs. A saída para a Rota 106 acionou Luffy com duas insígnias e Eren já vencido. Marshtomp começou no nível 16 com 50/50 PS e Paras no nível 4 com 18/18 PS. O confronto usou apenas controles. A Normal é uma reprodução do marco da Hard e mantém o time de Hoenn. [Bateria comum](provas-ia2-gen1-4/luffy-rota106/Granite-Cave-antes-Luffy.sav) · [Condições e hashes](provas-ia2-gen1-4/luffy-rota106/comparacao.json)

| Primeira tentativa | Gen 1–4 Normal | Gen 1–4 Hard |
| --- | --- | --- |
| Equipe de Luffy | Solrock nível 12, 51 PS. Lotad nível 11, 36 PS. | Solrock nível 12, 54 PS. Lotad nível 11, 40 PS. |
| Primeiro turno | Double-Edge deixou Marshtomp com 30/50 PS. | Double-Edge deixou Marshtomp com 28/50 PS. |
| Surf contra Solrock | Nocaute. Marshtomp subiu ao nível 17 e ficou com 32/52 PS. | Nocaute. Marshtomp ficou com 30/52 PS no nível 17. |
| Rock Smash contra Lotad | Lotad ficou com 17/36 PS. Marshtomp caiu. | Lotad ficou com 25/40 PS. Marshtomp caiu. |
| Desfecho | Paras também caiu. Derrota. | Paras também caiu. Derrota. |

O par iguala os níveis dos oponentes e a equipe inicial. O dano de Rock Smash variou em uma amostra de uma luta por edição. A derrota nas duas mostra a limitação dessa equipe contra Lotad. [Hard, antes de Surf](provas-ia2-gen1-4/luffy-rota106/luffyhard-escolha.png) · [Normal, antes de Surf](provas-ia2-gen1-4/luffy-rota106/luffynormal-escolha.png) · [Resultado Hard](provas-ia2-gen1-4/luffy-rota106/luffyhard-fim.png) · [Resultado Normal](provas-ia2-gen1-4/luffy-rota106/luffynormal-paras.png)

Os dois percursos confirmam a abordagem com duas insígnias. O resultado da luta variou com os níveis dos adversários. Com Solrock 7 e Lotad 8, a mesma dupla venceu nas duas edições. Com Solrock 12 e Lotad 11, a dupla perdeu nas duas. As duas baterias partem de percursos distintos e os resultados de dano de cada confronto valem para sua própria execução.

### Primeira viagem à Battle Frontier

Após a vitória sobre Luffy em cada edição, voltei ao porto de Dewford pela Rota 107 e selecionei Hoenn → Battle Frontier. Nas duas ROMs, o atendente orientou a fazer a primeira viagem no S.S. Tidal local e pediu o título de campeão de Hoenn e o S.S. Ticket. O jogador permaneceu no porto, com duas insígnias totais. A recepção do PWT e a inscrição ficam para o ensaio com acesso à Frontier. [Primeira viagem Hard](provas-ia2-gen1-4/hard-frontier-primeira-viagem.png) · [Requisitos Hard](provas-ia2-gen1-4/hard-frontier-campeao-ticket.png) · [Primeira viagem Normal](provas-ia2-gen1-4/normal-frontier-primeira-viagem.png) · [Requisitos Normal](provas-ia2-gen1-4/normal-frontier-campeao-ticket.png)

### Copa da Geração 1 do PWT

Parti de uma cópia do save Hard após Luffy. Mantive Marshtomp e Paras, acrescentei quatro Master Balls à bolsa e capturei Gulpin e Venonat na Rota 104, Ekans em Petalburg Woods e Drifloon na Rota 101, pelos controles. O save inclui o uso anterior de Rare Candies antes de Blaine. Usei teletransporte no Continue para encurtar as idas às rotas e preparei uma única bateria de entrada no Battle Dome. A viagem natural à Frontier segue pendente. [Equipe na Rota 101](provas-ia2-gen1-4/PWT-equipe-campanha.sav) · [Bateria de teste no Dome](provas-ia2-gen1-4/PWT-Dome-equipe-campanha.sav) · [Dados da preparação](provas-ia2-gen1-4/pwt-copa-geracao1.json)

Abri cópias dessa bateria nas duas ROMs, interagi com o guia do Battle Dome e fiz a inscrição no balcão do PWT. Escolhi **Generation 1** e inscrevi Marshtomp, Paras, Gulpin, Venonat, Ekans e Drifloon na mesma ordem. A ROM ajustou os seis para o nível 50. A tabela exibe o texto fixo “PWT / WORLD CUP” mesmo quando a edição selecionada é Generation 1. [Guia do Dome](provas-ia2-gen1-4/pwt-dome-offer.png) · [Seleção de Generation 1](provas-ia2-gen1-4/pwt-gen1-selected.png) · [Inscrição](provas-ia2-gen1-4/pwt-registration-ordered.png) · [Equipe no nível 50](provas-ia2-gen1-4/pwt-erika-team50.png) · [Cabeçalho da tabela](../tools/hoenn/pwt_board.c)

Erika foi a primeira adversária nas duas edições. Os atributos iniciais dos seis Pokémon de Erika e dos seis do jogador coincidiram. Drifloon entrou sobre Giga Drain de Vileplume e ficou com 152/197 PS nas duas. Gulpin derrubou Vileplume com Sludge e Exeggutor terminou o combate. Em uma das rodadas, Psyshock deixou Marshtomp com 11/177 PS nas duas. A primeira partida terminou com **um nocaute do jogador, seis de Erika e zero pontos** em Normal e Hard. O resultado é de uma luta por edição. [Anúncio Hard](provas-ia2-gen1-4/hard-pwt-first-round-announcement.png) · [Anúncio Normal](provas-ia2-gen1-4/normal-pwt-first-round-announcement.png) · [Giga Drain](provas-ia2-gen1-4/pwt-vileplume-first-move.png) · [Tabela Hard](provas-ia2-gen1-4/hard-pwt-erika-result.png) · [Tabela Normal](provas-ia2-gen1-4/normal-pwt-erika-result.png)

O jogo ofereceu Bruno na segunda partida. Em um teste a partir desse ponto, Hitmontop abriu nas duas edições e a equipe do jogador voltou com todos os PS ao nível 50. No percurso salvo, retirei a inscrição no convite para a segunda rodada. A equipe da campanha foi restaurada byte a byte e permaneceu igual após SAVE e Continue na recepção. As baterias finais das duas edições têm o mesmo SHA-256, `58e1dfe870c21b0873601dcbfa8dc8af43236c11d03402ac90a9a442068ee627`. [Bruno Hard](provas-ia2-gen1-4/hard-pwt-bruno-first-mon.png) · [Bruno Normal](provas-ia2-gen1-4/normal-pwt-bruno-first-mon.png) · [Bateria após a retirada](provas-ia2-gen1-4/PWT-recepcao-pos-Erika.sav) · [Continue Hard](provas-ia2-gen1-4/hard-pwt-reopen-after-erika.png) · [Continue Normal](provas-ia2-gen1-4/normal-pwt-reopen-after-erika.png)

#### Fase de grupos completa

Retomei a partida contra Bruno nas duas ROMs a partir do menu do primeiro turno. Nas três lutas restantes, um controle automatizado selecionou Surf, Scratch, Sludge, Tackle, Poison Sting ou Gust conforme o Pokémon em campo. Após um nocaute, escolheu a primeira reserva com PS. O fluxo gerou a mesma sequência de comandos nas duas edições. [Registro de controles a partir de Bruno](provas-ia2-gen1-4/pwt-geracao1-controles-grupos.json.gz)

| Adversário | Resultado em Normal e Hard | Nocautes a favor | Nocautes sofridos |
| --- | --- | ---: | ---: |
| Erika | Derrota | 1 | 6 |
| Bruno | Derrota | 0 | 6 |
| Red | Derrota | 1 | 6 |
| Sabrina | Derrota | 0 | 6 |

As duas equipes terminaram com **zero pontos e eliminação no grupo**. Os PS restantes de cada adversário após Bruno, Red e Sabrina coincidiram. A comparação cobre uma inscrição por edição, com a mesma equipe e as mesmas decisões. [Tabela após Bruno Hard](provas-ia2-gen1-4/hard-pwt-full-board-1.png) · [Tabela após Red Normal](provas-ia2-gen1-4/normal-pwt-full-board-2.png) · [Eliminação Hard](provas-ia2-gen1-4/hard-pwt-eliminated.png) · [Eliminação Normal](provas-ia2-gen1-4/normal-pwt-eliminated.png) · [Placar, PS e hashes](provas-ia2-gen1-4/pwt-geracao1-fase-grupos.json)

A equipe voltou com os mesmos 600 bytes dos Pokémon, inclusive níveis, PS e PP anteriores à inscrição. A conferência passou após a eliminação e após SAVE e Continue na recepção. Cada bateria pós-eliminação tem seu próprio SHA-256. [Save Hard](provas-ia2-gen1-4/PWT-recepcao-pos-eliminacao-hard.sav) · [Save Normal](provas-ia2-gen1-4/PWT-recepcao-pos-eliminacao-normal.sav)

### Segundo Eren e segundo Luffy nas duas edições

Reabri a mesma bateria de cada cenário na Gen 1–4 Normal e Hard. Usei as edições publicadas no player, com a camada de posições da arena do PWT. Acelerei a execução no mGBA com os quadros sem limite de velocidade e mantive o texto em FAST. Preparei cópias com teletransporte de Continue e adicionei as insígnias para testar os limites. Os marcos anteriores vieram de vitórias gravadas pelo jogo. Em cada controle sem vitória prévia, limpei apenas o bit correspondente, mantendo a quantidade de insígnias do caso que dispara a abordagem. As vitórias deste lote, o SAVE e a reabertura foram feitos pelos controles. [Dados de Eren](provas-ia2-gen1-4/eren-rota112/comparacao.json) · [Dados de Luffy](provas-ia2-gen1-4/luffy-rota13/comparacao.json)

| Encontro | Controle abaixo do limite | Controle sem a vitória anterior | Abordagem nas duas edições |
| --- | --- | --- | --- |
| Eren, Rota 112, `(34,48)` | Nenhuma com 4 insígnias e vitória na Rota 4 | Nenhuma com 5 insígnias | 5 no total, 2 de Hoenn e 3 de Kanto, com a vitória na Rota 4. [Hard](provas-ia2-gen1-4/eren-rota112/hard-g5-dialogo.png) · [Normal](provas-ia2-gen1-4/eren-rota112/normal-g5-dialogo.png) |
| Luffy, Rota 13 de Kanto, `(57,7)` | Nenhuma com 6 insígnias e vitória na Rota 106 | Nenhuma com 7 insígnias | 7 no total, 4 de Hoenn e 3 de Kanto, com a vitória na Rota 106. [Hard](provas-ia2-gen1-4/luffy-rota13/hard-7-dialogo.png) · [Normal](provas-ia2-gen1-4/luffy-rota13/normal-7-dialogo.png) |

No teste de Eren, usei a equipe já curada que venceu Wattson e tinha o primeiro Eren registrado. Marshtomp entrou no nível 16 com 50/50 PS e Paras ficou na reserva. Eren abriu com Larvitar nível 7 e trocou para Duskull nível 11 no primeiro turno. Dois Surfs derrubaram Duskull, e um Surf para cada um derrubou Gible nível 6 e Larvitar. Marshtomp terminou no nível 17 com 52/52 PS. Duskull tinha 35 PS na Hard e 32 na Normal. [Bateria de partida](provas-ia2-gen1-4/luffy-rota106/Granite-Cave-antes-Luffy.sav) · [Troca na Hard](provas-ia2-gen1-4/eren-rota112/hard-larvitar-switch-146.png) · [Vitória Hard](provas-ia2-gen1-4/eren-rota112/hard-resultado.png) · [Vitória Normal](provas-ia2-gen1-4/eren-rota112/normal-resultado.png)

No teste de Luffy, usei a equipe capturada para o PWT, com a primeira vitória de Luffy registrada. Curei a equipe no Centro Pokémon de Dewford antes de preparar as cópias. Nas duas edições, Marshtomp nível 17 usou um Surf para cada um contra Solrock nível 4 e Togetic nível 5. Gulpin nível 10 derrotou Lotad nível 6 com um Sludge. Na Hard, Luffy mandou Lotad depois de Solrock. Na Normal, mandou Togetic depois de Solrock. Os dois Pokémon do jogador terminaram com todos os PS em uma luta por edição. [Bateria curada](provas-ia2-gen1-4/luffy-rota13/Dewford-equipe-curada.sav) · [Anúncio de Lotad na Hard](provas-ia2-gen1-4/luffy-rota13/hard-after-solrock.png) · [Anúncio de Togetic na Normal](provas-ia2-gen1-4/luffy-rota13/normal-after-solrock.png)

Nas quatro vitórias, o prêmio foi 3.000. O Continue a frio preservou a posição, as insígnias e os dois bits do viajante correspondente. Saí do ponto da abordagem e voltei, depois esperei 480 quadros. Nenhum dos dois reapareceu. Os ensaios cobrem o gatilho, o combate e a persistência no ponto de chegada preparado. O percurso com cinco e sete insígnias conquistadas pelos líderes está registrado na seção seguinte. [Saves Eren Hard](provas-ia2-gen1-4/eren-rota112/R112-apos-Eren-hard.sav) · [Eren Normal](provas-ia2-gen1-4/eren-rota112/R112-apos-Eren-normal.sav) · [Luffy Hard](provas-ia2-gen1-4/luffy-rota13/R13-apos-Luffy-hard.sav) · [Luffy Normal](provas-ia2-gen1-4/luffy-rota13/R13-apos-Luffy-normal.sav)

### Eren e Luffy com insígnias conquistadas na campanha Hard

Retomei a equipe de seis da Copa da Geração 1 em Hoenn. O save já tinha as insígnias de Roxanne e Blaine e a primeira vitória sobre Luffy. Venci o primeiro Eren, recuperei as peças da Devon e venci Wally e Wattson. A terceira insígnia foi a Dynamo. Steven, Whitney, Morty e Brock entregaram a quarta, quinta, sexta e sétima. Usei fast-forward, texto FAST e teletransporte para abreviar as viagens e chegar aos líderes. Depois de Wattson, usei 16 Rare Candies para levar Marshtomp do nível 17 ao 33. As cinco insígnias novas foram entregues pelos líderes no jogo.

Para comparar cada encontro, carreguei o mesmo save de campanha nas duas ROMs e atravessei a entrada a pé. Na Rota 112, saí pela porta sul de Fiery Path e Eren abordou em (11, 37). Em Kanto, segui da Rota 14 para a Rota 13 e Luffy abordou em (0, 9). Nas duas partidas, Marshtomp começou com 93 PS. As reservas eram Paras 4, Gulpin 10, Venonat 6, Ekans 8 e Drifloon 9.

| Encontro | Equipe adversária e níveis | PS máximos na Normal, em ordem | PS máximos na Hard, em ordem | Resultado |
| --- | --- | --- | --- | --- |
| Eren, 5 insígnias | Larvitar 8, Gible 10, Duskull 7 | 31, 31, 24 | 33, 34, 26 | Vitória nas duas. Marshtomp terminou com 93/93 PS. |
| Luffy, 7 insígnias | Solrock 10, Lotad 6, Togetic 6 | 44, 24, 26 | 47, 26, 28 | Vitória nas duas. Marshtomp terminou com 93/93 PS. |

A Hard deu mais PS aos seis adversários observados. O inicial estava 23 a 27 níveis acima deles, o que limita a avaliação da dificuldade para uma equipe de níveis próximos. A partida da Normal usou cópia da equipe de Hoenn. [Antes de Eren](provas-ia2-gen1-4/campanha-sete/FieryPath-Eren2-5.sav) · [Após Eren na Hard](provas-ia2-gen1-4/campanha-sete/Fiery-R112-hard.sav) · [Após Eren na Normal](provas-ia2-gen1-4/campanha-sete/Fiery-R112-normal.sav) · [Antes de Luffy](provas-ia2-gen1-4/campanha-sete/Rota14-antes-Luffy2.sav) · [Após Luffy na Hard](provas-ia2-gen1-4/campanha-sete/Rota13-Luffy2-hard.sav) · [Após Luffy na Normal](provas-ia2-gen1-4/campanha-sete/Rota13-Luffy2-normal.sav)

### Terceiro Luffy no Navio Abandonado e terceiro Eren na Rota 17

Retomei os saves da própria edição após os segundos encontros. Acrescentei insígnias nas cópias e usei teletransporte de Continue para chegar à Rota 108 e à Rota 17. Mantive as equipes desses saves, o mGBA acelerado e o texto FAST. Em cada controle sem a vitória anterior, limpei apenas o bit do segundo encontro do viajante. As vitórias, a subida ao convés e os SAVE foram feitos pelos controles. [Condições, equipes, saves e hashes](provas-ia2-gen1-4/terceiros-encontros/comparacao.json)

| Encontro | Abordagem em Normal e Hard | Controles sem abordagem |
| --- | --- | --- |
| Luffy, convés do Navio Abandonado | 11 insígnias, 8 de Hoenn e 3 de Kanto, com vitória na Rota 13. [Hard](provas-ia2-gen1-4/terceiros-encontros/hard-luffy-dialogo.png) · [Normal](provas-ia2-gen1-4/terceiros-encontros/normal-luffy-dialogo.png) | 10 insígnias com a vitória anterior. 11 insígnias sem a vitória da Rota 13. |
| Eren, Rota 17 de Kanto | 13 insígnias, 8 de Hoenn e 5 de Kanto, com vitória na Rota 112. [Hard](provas-ia2-gen1-4/terceiros-encontros/hard-eren-dialogo.png) · [Normal](provas-ia2-gen1-4/terceiros-encontros/normal-eren-dialogo.png) | 12 insígnias com a vitória anterior. 13 insígnias sem a vitória da Rota 112. |

Na Rota 108, caminhei de `(28,6)` até `(29,6)` e subi a escada. Ela leva a `(13,15)` no convés. O passo seguinte ao norte, para `(13,14)`, acionou Luffy com os requisitos atendidos. Gulpin nível 10 derrubou Lotad nível 9 com dois Sludges. Marshtomp nível 17 venceu Solrock, Togetic, Machop e Snorlax com Surf. Snorlax saiu no nível 7 na Hard e 10 na Normal. Na tela de vitória, Marshtomp ficou com 31/52 PS na Hard e 27/52 na Normal. A diferença inclui a variação de nível e de ações entre as lutas. [Chegada ao convés](provas-ia2-gen1-4/terceiros-encontros/hard-luffy-chegada-escada.png) · [Vitória Hard](provas-ia2-gen1-4/terceiros-encontros/hard-luffy-vitoria.png) · [Vitória Normal](provas-ia2-gen1-4/terceiros-encontros/normal-luffy-vitoria.png)

Na Rota 17, Eren abriu com Scyther nível 6 e levou também Larvitar 12, Duskull 9, Gible 8 e Aron 7 nas duas edições. Marshtomp nível 17 venceu com Surf, com Paras na reserva. Terminou com 19/52 PS na Hard e 45/52 na Normal, em uma luta por edição. [Abertura](provas-ia2-gen1-4/terceiros-encontros/hard-eren-inicio-combate.png) · [Vitória Hard](provas-ia2-gen1-4/terceiros-encontros/hard-eren-vitoria.png) · [Vitória Normal](provas-ia2-gen1-4/terceiros-encontros/normal-eren-vitoria.png)

O Continue a frio conservou `0x0680` para Luffy e `0x000D` para Eren em ambas as ROMs. Voltei à Rota 108 e subi a escada de novo. Na Rota 17, afastei-me duas casas e retornei ao ponto da abordagem. Em ambos os casos, esperei 480 quadros e o viajante não reapareceu. Os próximos marcos são Luffy no Caminho Aquático da Ilha 6, com 15 insígnias, e Eren a oeste da Rota 123, com 20. [Saves Luffy Hard](provas-ia2-gen1-4/terceiros-encontros/hard-Deck-apos-Luffy.sav) · [Luffy Normal](provas-ia2-gen1-4/terceiros-encontros/normal-Deck-apos-Luffy.sav) · [Eren Hard](provas-ia2-gen1-4/terceiros-encontros/hard-R17-apos-Eren.sav) · [Eren Normal](provas-ia2-gen1-4/terceiros-encontros/normal-R17-apos-Eren.sav)

### Os oito encontros com 20 insígnias de campanha

Na Hard, as insígnias 8 a 11 vieram de Vermilion, Lavaridge, Viridian e Dewford. Koga e Sabrina entregaram a 12ª e a 13ª. Karen e Clair entregaram a 14ª e a 15ª. Erika, Winona, Juan, Candice e Misty completaram as 20. O estojo ficou com seis insígnias de Hoenn, oito de Kanto e seis extras. Usei teletransporte até os ginásios. Depois de Luffy em Water Path, ensinei Earthquake e Ice Beam a Marshtomp por cheat. Cada insígnia desta sequência foi entregue após uma luta com o líder.

Para cada linha abaixo, curei a equipe, salvei em um mapa vizinho e carreguei cópias da mesma bateria na Normal e na Hard. Cheguei ao convés a pé pelo corredor do navio, atravessei a divisa das rotas 18 e 17 e saí pelas portas da casa de Water Path e da casa do Berry Master. Os duelos usaram os golpes do time e os controles do mGBA em fast-forward.

| Marco | Local e equipe adversária na tentativa vitoriosa | PS finais de Marshtomp na Normal | PS finais na Hard |
| --- | --- | --- | --- |
| Luffy 3 · 11 insígnias | Convés do Abandoned Ship. Solrock 6, Lotad 12, Togetic 7, Machop 9 e Snorlax (10 na Normal, 7 na Hard). | 68/96 | 68/96 |
| Eren 3 · 13 insígnias | Rota 17 de Kanto. Scyther 8, Larvitar 13, Duskull 13, Gible 6 e Aron 10. | 89/96 | 88/96 |
| Luffy 4 · 15 insígnias | Water Path, Ilha 6. Poliwag 9, Solrock 6, Lotad 6, Togetic 7, Snorlax 7 e Piplup 13. | 74/97 | 72/97 |
| Eren 4 · 20 insígnias | Rota 123. Onix 10, Larvitar 8, Scyther 14, Duskull 10, Gible 11 e Regigigas 8. | 97/100 | 60/100 |

Na primeira tentativa contra o quarto Luffy, insistir em Surf deixou Poliwag com todos os PS nas duas edições. Na nova partida, usei Take Down contra Poliwag, Lotad e Piplup, Rock Smash contra Snorlax e Surf contra Solrock e Togetic. No quarto Eren, Marshtomp estava no nível 35 e as cinco reservas estavam nos níveis 4 a 10. A diferença de 37 PS no fim dessa luta é de uma execução por edição. Os dois saves finais registram os quatro Eren e os quatro Luffy com a máscara de visitas `0x368d`.

[Antes do terceiro Luffy](provas-ia2-gen1-4/quatro-encontros/Navio-antes-Luffy3.sav) · [Antes do terceiro Eren](provas-ia2-gen1-4/quatro-encontros/Rota18-antes-Eren3.sav) · [Antes do quarto Luffy](provas-ia2-gen1-4/quatro-encontros/WaterPath-antes-Luffy4.sav) · [Antes do quarto Eren](provas-ia2-gen1-4/quatro-encontros/BerryMaster-antes-Eren4.sav) · [Após o quarto Eren na Hard](provas-ia2-gen1-4/quatro-encontros/Rota123-Eren4-hard.sav) · [Após o quarto Eren na Normal](provas-ia2-gen1-4/quatro-encontros/Rota123-Eren4-normal.sav)

### Acesso à qualificatória da Battle Frontier com 20 insígnias

Reabri os dois saves pós-Eren do PR #127. Cada um tinha 6 insígnias de Hoenn, 8 de Kanto, 6 extras e as oito vitórias dos viajantes (`0x368D`). Usei um teletransporte de Continue em cada cópia para chegar aos prédios. As opções dos portos e a abordagem do guarda foram acionadas por controles. O teste usou os builds Gen 1–4 do player, na camada `pwt-arena-positions`. [Saves originais](provas-ia2-gen1-4/quatro-encontros/SHA256SUMS) · [Saves de entrada e capturas](provas-ia2-gen1-4/frontier-campanha/SHA256SUMS)

| Acesso testado | Normal e Hard |
| --- | --- |
| Ever Grande, guarda da Liga de Hoenn | Mesmo com 20 insígnias, exige vitória na Frontier Qualifier e manda encontrar os rivais fora da recepção. [Normal](provas-ia2-gen1-4/frontier-campanha/normal-liga-requisito.png) · [Hard](provas-ia2-gen1-4/frontier-campanha/hard-liga-procura.png) |
| Dewford e Slateport, portos mundiais | **Hoenn → Battle Frontier** devolve o jogador ao menu. A fala direciona ao S.S. Tidal local e exige título de campeão de Hoenn e S.S. Ticket. [Dewford](provas-ia2-gen1-4/frontier-campanha/hard-dewford-primeira.png) · [Slateport](provas-ia2-gen1-4/frontier-campanha/normal-slateport-requisitos.png) |
| Lilycove, serviço local | O marinheiro diz que o serviço da balsa ainda não está disponível. [Normal](provas-ia2-gen1-4/frontier-campanha/normal-lilycove-tidal.png) · [Hard](provas-ia2-gen1-4/frontier-campanha/hard-lilycove-tidal.png) |

Os acessos testados formam um ciclo. A competição que libera a primeira entrada na Liga acontece na Frontier, mas a primeira viagem documentada depende da vitória nessa Liga. A qualificatória da campanha tem regras e premiação próprias. O PWT usa o mesmo estádio, com inscrição separada no Battle Dome. [Registro do bloqueio](../errors/2026-12-02-frontier-qualifier-acesso.txt)

#### Vitória na qualificatória e portas das Ligas

Usei um teletransporte de Continue para chegar à praça da Frontier em cópias separadas dos saves de 20 insígnias. Dei um passo em frente à recepção para disparar a reunião com os cinco rivais. Em Normal e Hard, a equipe de campanha jogou duas partidas no grupo e venceu a final. O emulador acelerado acionou os golpes pelos controles. Mantive os atributos dos Pokémon durante a competição e os golpes que já estavam nos saves de 20 insígnias, incluindo os ensinados anteriormente por cheat. A comemoração terminou na praça, e o SAVE preservou a vitória e a comemoração após Continue a frio. A qualificatória deixou o saldo de BP em zero. [Entrada na qualificatória](provas-ia2-gen1-4/qualificatoria-20/hard-inscricao.png) · [Dados e saves](provas-ia2-gen1-4/qualificatoria-20/comparacao.json)

Testei a entrada nas duas Ligas em cada ROM, com 20 insígnias. Em cópias anteriores à qualificatória, os guardas barraram a passagem. Em cópias dos saves com a vitória gravada, atravessei as portas e cheguei às salas de Sidney em Ever Grande e de Lorelei no Indigo Plateau. A viagem até os prédios usou teletransporte de Continue. A travessia da porta foi pelos controles. [Hoenn Hard](provas-ia2-gen1-4/qualificatoria-20/hard-sidney.png) · [Hoenn Normal](provas-ia2-gen1-4/qualificatoria-20/normal-sidney.png) · [Kanto Hard](provas-ia2-gen1-4/qualificatoria-20/hard-lorelei.png) · [Kanto Normal](provas-ia2-gen1-4/qualificatoria-20/normal-lorelei.png)

#### Título da Copa da Geração 1 em teste de fluxo

Em um teste separado, carreguei o mesmo save Hard de 20 insígnias nas duas ROMs e usei o teletransporte de Continue para chegar ao Battle Dome. Falei com o guia, fui à recepção e inscrevi a equipe pelo balcão. Marshtomp, Paras, Gulpin, Venonat, Ekans e Drifloon entraram no nível 50. Para exercitar a sequência completa, o teste elevou temporariamente para 900 os cinco atributos de combate de Marshtomp na memória da batalha. A ROM resolveu todos os golpes e decidiu os resultados, conforme a sequência registrada. [Inscrição](provas-ia2-gen1-4/pwt-gen1-mata-mata/hard-seis-registrados.png) · [Registro dos controles e do reforço](provas-ia2-gen1-4/pwt-gen1-mata-mata/controles-e-reforco.json.gz)

Foram três vitórias no grupo e três no mata-mata, com Luffy na final. A ROM entregou **10 BP** nas duas edições. Os 600 bytes da equipe original foram restaurados ao voltar à recepção e permaneceram iguais após SAVE e Continue. Os 10 BP e as oito vitórias dos viajantes também persistiram. A vitória da qualificatória da campanha continuou em aberto nesses saves do PWT. Esta execução certifica o fluxo do mata-mata e sua premiação com reforço de teste. A campanha regular até a Frontier e o título do PWT com uma equipe e atributos regulares seguem pendentes. [Título Hard](provas-ia2-gen1-4/pwt-gen1-mata-mata/hard-premio-10-bp.png) · [Título Normal](provas-ia2-gen1-4/pwt-gen1-mata-mata/normal-premio-10-bp.png) · [Comparação, saves e hashes](provas-ia2-gen1-4/pwt-gen1-mata-mata/comparacao.json)

### Títulos das duas Ligas e 22 insígnias

Retomei o save qualificado de cada edição em dois percursos. Na Liga de Hoenn, venci Sidney, Phoebe, Glacia, Drake e Wallace. Em Kanto, venci Lorelei, Bruno, Agatha, Lance e Blue. A chegada aos prédios reaproveitou as cópias preparadas do teste de admissão. Atravessei os corredores e joguei as 20 batalhas pelos controles, com os atributos do time salvo. Na Hard, usei cinco Potions da bolsa antes da vitória sobre Wallace. O Hall of Fame gravou os respectivos títulos, e o Continue a frio carregou cada campeão em casa. Na sequência de Hoenn, a mãe entregou o S.S. Ticket. [Comparação e saves dos títulos](provas-ia2-gen1-4/ligas-gen1-4/comparacao.json) · [Ticket Hard](provas-ia2-gen1-4/ligas-gen1-4/hard-ss-ticket.png) · [Ticket Normal](provas-ia2-gen1-4/ligas-gen1-4/normal-ss-ticket.png)

Partindo dos saves de campeão de Hoenn, venci Bugsy e Oak nas duas edições. Cheguei com teletransporte às posições próximas aos líderes. O Continue preservou as duas insígnias entregues pelo jogo, com 6 de Hoenn, 8 de Kanto e 8 extras. Os oito duelos dos viajantes permaneceram registrados. [Hard, 22 insígnias](provas-ia2-gen1-4/ligas-gen1-4/hard-22-insignias.sav) · [Normal, 22 insígnias](provas-ia2-gen1-4/ligas-gen1-4/normal-22-insignias.sav)

### Copa da Geração 1 com equipe competitiva

Repeti a inscrição com Garchomp, Starmie, Dragonite, Infernape, Scizor e Tyranitar. Preparei o elenco com golpes, EVs, IVs e itens distintos numa cópia do save para a Copa. O jogo fez a normalização para o nível 50. Durante a copa, usei somente os controles e o mGBA acelerado. As duas execuções chegaram ao título e receberam 10 BP. O retorno à recepção e o Continue preservaram os 10 BP e restauraram os 600 bytes da equipe inscrita. [Normal](provas-ia2-gen1-4/pwt-gen1-equipe-regular/normal-10BP.png) · [Hard](provas-ia2-gen1-4/pwt-gen1-equipe-regular/hard-10BP.png) · [Bateria de entrada, resultados e controles](provas-ia2-gen1-4/pwt-gen1-equipe-regular/comparacao.json)

### Resgate em Sootopolis, Wishstar e Caverna dos Titãs

Retomei as campanhas de 22 insígnias e preparei numa cópia o estado anterior da história de Rayquaza e a chegada ao porto. Falei com o capitão e embarquei em Sootopolis. Atravessei o trecho de Surf, encontrei Manaphy e os náufragos e sinalizei para Lugia. A cena mostrou Articuno contendo o spray, Zapdos iluminando o canal e Moltres aquecendo os sobreviventes após Luffy trazê-los a terra. O retorno ao porto gravou a etapa 4 do resgate em Normal e Hard. [Cena do resgate](provas-ia2-gen1-4/resgate-e-titas/hard-resgate-cena-10.png)

Entrei em Wishstar pelo portal de Fiery Path e falei com Eren e Jirachi. Na Caverna dos Titãs, entrei pela porta e percorri os encontros de Maria, Rose e Sina, seguidos de Regigigas e Groudon. SAVE e Continue a frio confirmaram o resgate na etapa 4, os Titãs na etapa 8 e as oito vitórias dos viajantes nas duas edições. Usei o teletransporte de Continue para encurtar as viagens entre capítulos. [Saves, capturas e hashes](provas-ia2-gen1-4/resgate-e-titas/comparacao.json)

### Final da Galactic e retomada no pós-jogo

Em cada edição, venci os 19 recrutas do navio, incluindo o guarda, e entrei no salão pela Room 6. Caminhei pelo salão e enfrentei Mars e Charon ao lado de Eren, Saturn e Jupiter com Luffy, Cyrus e Giratina. Usei os atributos regulares da equipe em todas essas lutas. Abreviei as viagens entre compartimentos com teletransporte de Continue e curei a equipe no Centro Pokémon. As oito etapas do final ocorreram em ordem, e o Continue a frio confirmou a etapa 7, os 19 recrutas derrotados e Adamant Crystal, Lustrous Globe e Griseous Core na bolsa. [Provas e saves finais](provas-ia2-gen1-4/galactic-final/comparacao.json)

O capítulo terminou nas duas edições. Em ambas, a prisão exibiu gráficos corrompidos já na entrada pela Room 6. Depois do desfecho, caminhei até o centro da cela central. Os centros das duas celas laterais continuaram com colisão 3 no mapa ativo após Continue. A cena final indica que Dialga, Palkia e Giratina podem ser encontrados na Creation Cave. [Desfecho](provas-ia2-gen1-4/galactic-final/hard-cavernas.png) · [Registro para a frente de mapas](../errors/2026-12-02-galactic-celas-e-graficos.txt)

Em cópias separadas de campeão de Hoenn, o S.S. Ticket permaneceu nos itens-chave depois de SAVE e Continue. No teste do serviço local de Lilycove, o capitão falou sobre o S.S. Tidal em operação e a atendente remeteu ao capitão. A tentativa terminou no porto sem embarcar. A primeira travessia regular pelo S.S. Tidal segue sem validação neste percurso. [Saves pós-Liga e tentativas](provas-ia2-gen1-4/ligas-gen1-4/comparacao.json)

### Correções da prisão e da travessia do S.S. Tidal

Depois do merge do PR #134, preparei dois BPS de pós-jogo. A prisão voltou a carregar suas cores e as três celas passaram a abrir na entrada e no Continue depois do desfecho. Repeti os confrontos finais, gravei, testei também as baterias antigas e entrei nas três celas pelos controles em Normal e Hard. Saí para a Room 6 e voltei pelo guarda. [Candidatas e provas da prisão](../mods/hoenn/gen1-4-postgame-repairs/README.md#prisão-galactic)

Os atendentes de Lilycove e Slateport voltaram a executar os scripts do S.S. Tidal. Mostrei o bilhete, falei com Scott, desembarquei em Slateport e confirmei o retorno a Lilycove. A opção Battle Frontier apareceu no porto depois da primeira travessia. Fui até a Frontier e retornei a Lilycove, com bilhete e Scott preservados nas duas edições. A viagem da qualificatória por Dewford continuou liberada a partir de 18 insígnias. [Saves, controles e SHA das candidatas](../mods/hoenn/gen1-4-postgame-repairs/README.md)

### Estojo completo de 24 insígnias

Depois do merge do PR #135, retomei os saves da Galactic com 22 insígnias. No ginásio de Petalburg, Wally fez a demonstração de captura e Norman entregou a Balance Badge após o combate. O jogo também entregou o HM de Surf. Em Mossdeep, a tentativa seguinte pediu a carta de Steven. Entreguei a carta na Granite Cave, venci os dois recrutas Aqua do Oceanic Museum e entreguei as peças a Stern. [Baterias de 23 insígnias](provas-ia2-gen1-4/24-insignias/comparacao.json)

Usei cópias com os antecedentes de Mt. Chimney, Magma Hideout, Centro Espacial e Silph preparados para abreviar a retomada. Venci pelos controles os nove Rocket dos dois andares em Mauville, Shelly no Instituto do Clima, Matt no esconderijo Aqua e Tate & Liza no ginásio. Eu já havia vencido Tate & Liza numa cópia separada em que desafiei Mossdeep antes de Norman. No percurso que reuniu as duas insígnias, os 24 registros foram preservados no Continue, com 8 de Hoenn, 8 de Kanto e 8 extras. A fase 7 da Galactic e as oito vitórias dos viajantes também foram preservadas. [Cartão da Hard](provas-ia2-gen1-4/24-insignias/hard-estojo-extras.png) · [Cartão da Normal](provas-ia2-gen1-4/24-insignias/normal-estojo-extras.png) · [Saves e controles](provas-ia2-gen1-4/24-insignias/comparacao.json)


### Creation Cave nas duas Gen 1–4

Usei o mGBA sem limitador de velocidade e o texto FAST. Preparei uma cópia de cada save com a chegada à faixa seca, Dive no Swampert, quatro Master Balls e um Repel inicial na execução com 24 insígnias. A partir da faixa seca, atravessei as divisas de Surf, mergulhei pelo diálogo do jogo e percorri a passagem submersa até a Creation Cave. Com 23 insígnias, o altar de Dialga recusou a batalha porque faltava uma insígnia de Hoenn. O diálogo exigiu as 16 insígnias de Hoenn e Kanto. [Controle na Normal](provas-ia2-gen1-4/creation-cave/normal-dialga-bloqueado-23.png) · [Controle na Hard](provas-ia2-gen1-4/creation-cave/hard-dialga-bloqueado-23.png)

Com 24 insígnias, capturei Dialga, Palkia, Giratina e Arceus nas respectivas salas, usando uma Master Ball por encontro. Retornei ao salão entre capturas e gravei pelo menu do jogo. Um novo processo do mGBA abriu o SAVE e confirmou 8 insígnias de cada região, Galactic na etapa 7, os 19 recrutas derrotados e as oito vitórias dos viajantes. Os quatro lendários foram encontrados nos registros do PC, com a equipe de seis preservada. Voltei à superfície pelos controles a partir do Continue nas duas edições. [Saves, controles e hashes](provas-ia2-gen1-4/creation-cave/comparacao.json)

O PR reúne os resultados da campanha e do pós-jogo nas duas candidatas com os reparos já integrados nos PRs #134 e #135. A IA 1 coordena a repetição dos trechos afetados na candidata consolidada e a publicação no player.

## 3 de dezembro de 2026 · Equipe evoluída nas copas do PWT

Usei o mesmo save de 20 insígnias da campanha Hard nas duas dificuldades. Pelo menu do jogo, distribuí 95 Rare Candies obtidos com cheat. A equipe chegou à recepção com Swampert 36, Parasect 24, Swalot 26, Venomoth 31, Arbok 22 e Drifblim 28. Swampert tinha Earthquake e Ice Beam da preparação anterior. Um atalho levou a equipe ao Dome para a série de copas. A inscrição normalizou os seis para o nível 50. Joguei com texto FAST e fast-forward sem limitador no mGBA. Nas batalhas, escolhi golpes por tipo, poder e PP, e a primeira reserva consciente após um desmaio. [Save na recepção do PWT](provas-ia2-gen1-4/pwt-equipe-evoluida/recepcao.sav)

| Copa | Partidas por edição | KOs a favor × contra na Normal | KOs a favor × contra na Hard |
| --- | ---: | ---: | ---: |
| Gen 1 | 4 | 14 × 24 | 14 × 24 |
| Gen 2 | 5 | 11 × 30 | 12 × 30 |
| Gen 3 | 4 | 10 × 24 | 10 × 24 |
| Gen 4 | 4 | 7 × 24 | 7 × 24 |
| Mundial | 3 | 9 × 18 | 9 × 18 |
| Gen 4 repetida com o relógio do emulador fixo | 4 | 7 × 24 | 7 × 24 |
| **Total** | **24** | **58 × 144** | **59 × 144** |

Foram 48 batalhas na camada `pwt-arena-positions`. A equipe encerrou todas as copas com zero pontos na fase de grupos. Contra os mesmos cinco adversários da Gen 2, derrubou três Pokémon de Luffy na Hard e dois na Normal. O primeiro sorteio da Gen 4 trouxe adversários diferentes. Na repetição com relógio fixo, ambas enfrentaram Crasher Wake, Maylene, Eren e Lucian e conseguiram, respectivamente, 2, 1, 2 e 2 KOs. Os 600 bytes da equipe de campanha retornaram ao valor inicial após cada uma das 12 inscrições. Os placares são os da tabela do torneio. O resultado descreve essa equipe e essas escolhas de golpes. [Placares por adversário, ROMs e hashes](provas-ia2-gen1-4/pwt-equipe-evoluida/comparacao.json) · [Equipes, ações e tabelas por rodada](provas-ia2-gen1-4/pwt-equipe-evoluida/rodadas.json.gz)

No quarto encontro da campanha com Eren, na Rota 123, a mesma equipe evoluída enfrentou Onix 23, Larvitar 25, Scyther 26, Duskull 23, Gabite 25 e Regigigas 29. A Normal derrubou quatro e a Hard derrubou dois. Eren venceu nas duas. Este combate de campanha usa os níveis próprios dos times. [Save anterior ao encontro](provas-ia2-gen1-4/pwt-equipe-evoluida/antes-eren4.sav)

### Do S.S. Tidal à recepção do PWT

Na candidata de pós-jogo das duas edições, parti do balcão de Lilycove, conheci Scott a bordo e cheguei à Frontier pelo serviço do S.S. Tidal. Na caminhada seguinte, após vencer a qualificatória, a praça bloqueava o personagem em (25, 67). Reproduzi o problema também na compilação com Phione integrada. Com o reparo, atravessei a praça e o Battle Dome pelos controles em ambas as edições de cada compilação. O jogo salvou e reabriu na recepção do PWT. Com cinco insígnias a praça ficou livre e com 20 antes da vitória a apresentação da qualificatória começou. [Reparo, percurso e saves](../mods/hoenn/gen1-4-qualifier-return/README.md)

## 3 de dezembro de 2026 · Luffy após Misty e reteste do pós-jogo

Retomei o Wartortle da IA 6 depois de Misty e a dupla Marshtomp e Paras da campanha de Hoenn depois de Wattson. Cada equipe disputou seis pares do primeiro Luffy nas duas candidatas. Wartortle venceu 2/6 na Normal e 0/6 na Hard. A dupla de Hoenn venceu 5/6 na Normal e 4/6 na Hard. Mantive as equipes de Luffy e os requisitos de insígnias. O registro por marco também distingue as vitórias observadas no momento do combate das confirmadas depois por um save. [Comparação das campanhas e decisão](../mods/hoenn/gen1-4-campaign-retest/README.md)

Na mesma dupla de ROMs, atravessei as celas da Galactic, viajei de Lilycove à Frontier pelo S.S. Tidal, cheguei a pé ao PWT e reabri os saves. Joguei mais três partidas da Copa Gen 1 por edição. Erika, Lorelei e Red terminaram com os mesmos placares em Normal e Hard. A equipe de campanha foi restaurada na saída da copa. A IA 1 recebe dois BPS reproduzíveis sobre a base com Phione e Frontier para a integração no player. [BPS, saves e resultados](../mods/hoenn/gen1-4-campaign-retest/)

### Pós-jogo na base costeira

Após “Continue”, portei os três reparos do pós-jogo do #148 para as ROMs costeiras do #147, com a Pokédex do #143. Na Normal e na Hard, validei as três celas, o encontro com Scott na primeira viagem do S.S. Tidal, o Continue em Slateport e o caminho do cais até o PWT. As quatro capturas da Creation Cave foram repetidas em cada edição e confirmadas no PC após Continue. As correções costeiras conservaram todos os 46.931 bytes do #147. A integração das candidatas no player continua com a IA 1. [Saves e patches](../mods/hoenn/gen1-4-campaign-retest/coastal-frontier/README.md)

## 5 de dezembro de 2026 · Porygon antes e depois das capturas

Nas duas candidatas do #156, joguei a captura de Dialga, Palkia, Giratina e Arceus antes e depois do epílogo de Porygon. As quatro partidas conservaram Red, as 24 insígnias, os quatro lendários no PC e o capítulo concluído após Continue. Um trecho de 600 quadros da captura levou 10,046 s a 1× e menos de meio segundo sem limitador em cada edição. [Quatro saves, capturas e verificação](provas-ia2-gen1-4/creation-porygon/README.md)
