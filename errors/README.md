# Registro de erros

**[Fallarbor · Divisas do museu e do ginásio](../docs/design/mata-fallarbor/README.md)** · Gen 1–4 Normal `54a9fd36` e Hard `e328f4ff`. A mata aparecia cortada em (1,26) e (19,22) porque o miolo repetido ficava exposto ao chão e à rocha. Ao atravessar para a 113, o beiral usava um bloco vazio e o solo mudava de cor. O Continue ainda restaurava a grade antiga. A montagem completa os contornos, alinha os fundos, corrige a definição do telhado e converte os blocos antigos da janela salva. Regressão em `mata_fallarbor` e em `campo_decisoes.py`.

Histórico do #410 · **[Surf entre as Rotas 85 e 94](../docs/design/mar-85-94/README.md)** · Gen 1–4 Normal `4eee2fbf` e Hard `e6b0cb85`. A passagem a leste de Ever Grande tem seis casas de largura e aparece nos dois zooms do Big Map. Aplicar `gen1-4-mar-85-94` após a ponte de Vermilion do #409, incluindo Fuchsia e Seafoam do #408. [Pedido do autor](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/403#issuecomment-8306691449).

Histórico do #409 · **[Vermilion · ponte e limite de Surf](../docs/design/ponte-vermilion/README.md)** · Gen 1–4 Normal `a370905f` e Hard `2301972d`. [Pedido do autor](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/403#issuecomment-8306393918) · O Surf termina ao lado dos faróis. A ponte segue até a borda sul, com acesso a pé ao navio. Preservar a Rota 6 e os acessos de Celadon e da Rota 11. Aplicar `gen1-4-ponte-vermilion` após `gen1-4-fuchsia-seafoam`. A prova antiga de 82 passos sob o cais vale apenas para o histórico.

Histórico do #408 · **[Fuchsia e Seafoam](../docs/design/fuchsia-seafoam/README.md)** · Gen 1–4 Normal `35d9b1ef` e Hard `909c1832`. A fileira de pedras em 91.12 e a borda sem vizinho em 91.53 impediam subir pelo canal. A projeção antiga colocava o jogador em (71,58) perto do barco. O GPS agora indica (68,58) e as duas junções têm retorno confirmado no mGBA.

**[Fallarbor e Cinnabar](../docs/design/costa-36/README.md)** · Gen 1–4 Normal `992af719` e Hard `8ede61c4`. Aplicar `gen1-4-costa-36` após o #406. A 114 chega à linha horizontal da 36 por 96.7 ↔ 92.2. Manter o recife em 95.67 e a saída sul para a 115. Em Cinnabar, a passarela é de pedestres e as bordas dos tapetes continuam sob os vasos e a cabeceira.

Histórico do #406 · **[Big Map da 114 e da 36](../docs/design/big-map-114/README.md)** · Gen 1–4 Normal `3c74e122` e Hard `04d7b4e9`. Após o #405, aplicar `gen1-4-big-map-114`. O marcador permanece na curva ao sair da 114 para oeste. As duas saídas de Fallarbor e o projeto do Porymap permanecem iguais.

**[IA A · Canal único e decisões vigentes](../docs/design/canal-unico/README.md)** · Gen 1–4 Normal `35e942b4` e Hard `988971df`. O #404 reabriu uma conexão retirada pelo #357 ao aplicar o aviso geral #403. Os dois testes passavam porque cada um reconstruía sua própria versão. O [teste da entrega](../tools/stability/decisoes.py) reprova o #404 pelo atalho e o #402 pela entrada bloqueada de Vermilion. Conferir a ida e a volta, o GPS e os saves na ROM final.

**[Base do #401 · Fallarbor e Cinnabar](../docs/design/passagem-fallarbor/README.md)** · Gen 1–4 Normal `a8a34ef0` e Hard `b970971a`. A câmera duplicava pedras na 105 e repetia um bloco inteiro na 115. As quinas da 104 e da foz tinham falhas. Confira as fileiras nas duas câmeras com [as provas de Surf](../Aqui/passagem-fallarbor/README.md).

**[Histórico do #404 · IA B · Surf em Vermilion e na Rota 129](../docs/design/surf-403/README.md)** · Gen 1–4 Normal `c8fa3911` e Hard `345a6f70`. Portos com as duas entradas abertas ainda podiam bloquear a travessia sob o terminal. O Continue também aplicava colisões antigas. Compare a janela inteira antes e depois da retomada e refaça o percurso de volta. Em Hoenn, as entradas de 94.62 usavam colunas distintas. [Testes dos dois sentidos](../Aqui/estabilidade-b/surf-403/README.md).

**[Apoio A · Residência de Blaine](../docs/design/mansao/README.md)** · Gen 1–4 Normal `2b77dc73` e Hard `3acb4bf0`. Aplicar [gen1-4-mansao](../mods/hoenn/gen1-4-mansao/README.md) após o #400. Manter a família em (14,4), a residência em (19,11) e o Mart em (19,16). Preservar o retorno dos saves, as escadas de 96.112–115 e o corredor do Bill em x22. Preservar a balsa integrada pelo #401. Conferir sempre o fundo dos cantos transparentes contra o piso local. Em J489 o Mart usa 0x2F2 e 0x2F3 sobre areia.

**[Apoio A · Pesca e evoluções fixas](../docs/design/mordida/README.md)** · Gen 1–4 Normal `5fb94685` e Hard `95235909`. Sorteios independentes permitiam três falhas seguidas e o tutor armazenava uma preferência regional. As três varas têm piso de 34% e garantem uma mordida após duas falhas válidas, inclusive ao trocar de vara. Os laboratórios mantêm Dragon Ascent e ignoram a preferência regional de saves antigos. [Reprodução no mGBA e limites](../Aqui/mordida/README.md).

**[IA B · Cinnabar e AREA](../docs/design/inicio-cinnabar/README.md)** · Gen 1–4 Normal `2a49eca6` e Hard `9b38145c`. O menu de Kanto parava na décima opção e as tabelas terminavam na origem 32. A nova linha oferece Cinnabar e Back. O índice local é convertido só para Kanto. A casa habitual da ilha já tinha a revanche de Blaine. A sala de família conserva o script de visita e o de preparação da revanche. [Provas](../Aqui/estabilidade-b/inicio-cinnabar/README.md) da saída, Continue e barco. Em AREA, conferir o método, a espécie e o piso antes de mostrar um ponto. Um canal estreito ou submerso pode dar encontros válidos mesmo quando a busca de um par de células internas falha.

**[Fósseis de Hisui · #398](../docs/design/fosseis-hisui/README.md)** · Gen 1–4 Normal `6a3b4e91` e Hard `fc73ff5f`. Growlithe, Voltorb, Qwilfish e Sneasel de Hisui e suas evoluções saíram dos encontros selvagens. O museu de Pewter aceita os quatro novos fósseis. Os locais de entrega ainda serão escolhidos.

**[Camada anterior · Famílias · #398](../docs/design/familias-385/README.md)** · Gen 1–4 Normal `a79ab90d` e Hard `ed970ecb`. O filtro geral bloqueava evoluções posteriores e duas formas regionais no Surf. A assinatura do Surf foi atualizada no monitor e a etapa de deslocamento de habitats passou a inicializar a sequência aleatória para reproduzir a passagem da Lost Cave. [Provas](../Aqui/familias-a-385/README.md).

**[Histórico · Eevee e Feebas · #396](../docs/design/locais-385/README.md)** · Gen 1–4 Normal `c6689a93` e Hard `27c441ce`. Leafeon só com Leaf Stone, Glaceon só com Ice Stone. Espeon de dia e Umbreon à noite a partir de 160 de amizade ao subir de nível. Feebas evolui ao subir para o nível 30 ou superior segurando Prism Scale. A beleza não interfere. [Regressão, compras e saves](../Aqui/evolucoes-a-385/README.md).

**[IA A · Verificações do #394](../docs/design/estabilidade-394/README.md)** · Gen 1–4 Normal `a8d264d8` e Hard `df8927e0` do #387. Sem PYTHONPATH, Hoenn perdia o módulo de habitats e sea-routes falhava por dependência. Na batalha 1884, faltando PP de Rock Smash, o teste usava Surf contra Water Absorb. Localizar a pasta de estabilidade pelo arquivo de teste e escolher Ice Beam antes de Surf. [Reprodução e capturas](../docs/design/estabilidade-394/README.md).

**[IA C · Evoluções após combate](../docs/design/experiencia-385/README.md)** · Gen 1–4 Normal `a8d264d8` e Hard `df8927e0`, sem alterações nas ROMs. O guia agrupava Kadabra com as demais evoluções do nível 36 ao orientar o uso da Everstone. Com o item equipado, suba do 35 ao 36 por combate ou Rare Candy. A rotina de evolução exclui a espécie 64 do bloqueio. Atualizei o guia e conferi que B cancela a evolução e que Haunter permanece bloqueado pelo item. [Provas nas duas edições](../Aqui/experiencia-c-385/README.md).

**[IA C · Duplas da Galactic](../docs/design/duplas-galactic/README.md)** · Gen 1–4 Normal `a8d264d8` e Hard `df8927e0`. `VAR_RESULT` podia manter um sucesso anterior. Perder com Eren iniciava a luta de Luffy e perder com Luffy iniciava Cyrus. Consultar `GetBattleOutcome` e filtrar os comandantes da sala 83.21 ao carregar os objetos. [Reprodução e provas](../Aqui/estabilidade-c/duplas/README.md).

**[IA A · Entradas de Surf](../docs/design/vistas-376/README.md)** · Gen 1–4 Normal `4fcd2d34` e Hard `ce377ee3`. Ao descer de Sea472, a câmera esperava a troca para exibir a ilha. Em Sea040 e Sea495, a câmera de chegada desenhava o porto sobre o canal. A [correção](../mods/hoenn/gen1-4-vistas-376/README.md) antecipa a encosta e separa os portos da passagem. Ao ampliar uma costa, conferir também a tabela física do Atlas. Sem esse ajuste, o recife pode bloquear a ida apesar de a volta funcionar. A regressão compara as capturas antigas e novas e testa os dois sentidos em ambas as edições.

**[Continue em Coast23 e Coast01](../docs/design/apoio-a-retornos-376/README.md)** · O teste verifica se o jogador salvo acompanha a nova posição e se o slot antigo sobrevive ao novo SAVE. Em (7,0), a entrada passa para (15,0). A casa (0,1) do canal continua no lugar. O teste rejeita a troca inadvertida de bateria e o desvio da chamada de migração, mesmo com a rotina preservada no destino. [Reprodução](../Aqui/apoio-a-retornos-376/README.md).

**[Torre Miragem no contato sul 112 ↔ 111](../docs/design/apoio-a-fechamento-376/README.md)** · Conferir a tarefa e o bloco de 200 bytes antes de atribuir a variação de 216 bytes a um vazamento. Se a placa da rota ainda estiver ativa, o bloco liberado pode ficar separado. Exigir a restauração em repouso e manter a reprovação de uma alocação retida na 112. O teste do #384 continua guardando o alerta inicial da Hard.

**[Quando a aproximação para no patamar](../Aqui/apoio-a-percursos-385/README.md)** · Na torre, andar até a escada deixa o jogador no mesmo mapa. Dê o comando lateral e confirme o grupo de destino. Em Dewford, use a passagem de Surf (79,8) da Rota 106. Para a Rota 118, comece em (57,0) e entre na 119 pelos controles, pois preparar diretamente a linha 139 leva ao centro. No Palácio, confirme o diálogo após Continue e teste o movimento. A [regressão do #385](../tools/hoenn/test_gen1_4_percursos_385.py) confere os destinos e a Flash nas duas edições do #387. Nenhum reparo de ROM indicado nestes casos.

**[Código da mochila em banco gráfico](../mods/hoenn/gen1-4-reserva-mochila/README.md)** · O Porymap regenerado a partir do #379 aceitava uma mudança indevida em tiles.png. Comparar o banco de 16 KiB em 0x1FD8000 com o #378. A reserva da IA A em 0x10D680 recebe os 544 bytes. O Game Stability rejeita a sobreposição anterior e compara as cinco bolsas nas provas novas.

**[IA B · Memória e Habitats #385](../Aqui/estabilidade-b/fechamento-385/README.md)** · No contato sul 112 ↔ 111, comparar a memória em cada fase da torre. Os 216 bytes só são explicados com tarefa, ponteiro e bloco correspondentes e liberação na volta. A bateria pode mudar a ordem de alocação. O teste fixa a semente antes da travessia. Nas indicações de AREA, verificar cabeçalho, método, terreno e volta. Na Seafloor Cavern o encontro ocorre após a porta norte da entrada.

**[IA B · Celadon e Habitats no #381](../Aqui/estabilidade-b/expansao/README.md)** · O teste de Celadon comparava três nadadores com as coordenadas anteriores ao #380. Agora confere os oito eventos nas ROMs e no Porymap. A regressão de Habitats com `python3 -BS` falhava ao importar Pillow pelo exportador. Carregar o exportador apenas em `build()` preserva a leitura isolada. O Game Stability inclui ambos os casos e mede 20 divisas. Regra de merge pendente por HTTP 403.

**[Treinador que olha para fora do canal](../docs/design/visao-surf/README.md)** · Na Rota 30, em 90.41, vá de (30,19) para (31,19). O treinador 1922 ficava em (24,24) voltado ao sul. Agora olha para o norte em (31,24) e inicia o encontro. O gerador das ilhotas trocava os códigos de norte e sul. Em outros trechos, mudaram as saídas e os eventos permaneciam afastados do trajeto. Usar [a malha de Surf e os registros de campo](../Aqui/visao-surf/README.md) para verificar futuras edições.

**[Mochila e recompensas](../docs/design/mochila/README.md)** · No #378, a milésima poção abre outra pilha. Para TMs e frutas a consulta indica espaço e a aquisição falha. Um bolso cheio de repetições interrompe a entrega de Cyrus. A [correção](../mods/hoenn/gen1-4-mochila/README.md) soma as pilhas e só reúne duplicatas antigas quando falta posição para outro tipo. [Provas nos cinco bolsos](../Aqui/mochila/README.md) em Normal `27543ad4` e Hard `c6976d7a`.

**[Cais que aparece de repente](../docs/design/apoio-a-cameras-376/README.md)** · Siga para o sul de Lavender Beach (8,55) até Sea000 (1,5) e Coast07 (0,0). A vista diagonal de J503 faltava no fundo da praia e do canal. A projeção cobre apenas o fundo vazio. Em Sea040 e Sea495 há água acessível na posição da outra vista. Preservar a passagem lateral. [Reprodução e saves](../Aqui/apoio-a-cameras-376/README.md).

**[Memória esgotada na quinta travessia](../docs/design/passagem-segura/README.md)** · Em #374, alterne sul e norte a partir de Sea472 (22,13), ou leste e oeste de Sea120 (2,6). Comandos em sequência acumulavam os cinco buffers da tela de carga em uma troca contínua. Após a [correção](../mods/hoenn/gen1-4-passagem-segura/README.md), os oito trechos passaram 30 vezes com contador zero em Normal e Hard. Conferir mapa, posição e Surf além da indicação de controle livre. [Baterias e roteiro](../Aqui/passagem-segura/README.md).

**[Desembarque no mar e pedra pela metade](../docs/design/apoio-surf-b/README.md)** · De Sea412 (1,0), siga ao norte para Coast04. Em Ever Grande, suba de (38,71). O desenho de água ocultava altura 0 ou 3. Na borda de Mossdeep, a rocha usava a continuação da 127 até quando a câmera via outro mapa. Restauramos a altura 1 na água, fechamos as faces em J7 e J43 e completamos as vistas laterais. Verificar Surf, Continue, silhueta e movimento nas duas edições. [Comparações e saves](../Aqui/apoio-surf-b/LEITURA.md).

**[Vaga do quarto golpe](../Aqui/ia5-camaras-e-treino/golpes/quarto/README.md)** · O número de golpes pode mudar conforme o nível do adversário. Compare a equipe inicial, o nível anterior à liberação e o nível exato. Para Magnemite de Aidan, a vaga inicial recebe Supersonic no nível 4 e o quarto golpe passa a ser Sonic Boom no 17.

**[Níveis dos adversários](../Aqui/ia5-camaras-e-treino/golpes/legado/README.md)** · A consulta de repertório direto não reconhece todos os golpes históricos, herdados e copiados. Para revisar as 345 ocorrências mantidas por edição, use a tabela de decisões. O seletor novo substitui 39 golpes antecipados na amostra original e continua a chamar a regra de Nicolas.

**[IA C · Regresso ao navio e Continue](../Aqui/estabilidade-c/README.md)** · #376, base #375. Ao investigar perda de progresso, confira a bateria anterior e a nova, a posição e a resposta a START e B após o combate. A derrota e a saída com um recruta pendente preservaram a missão nas duas edições. A regressão rejeita uma gravação danificada em qualquer slot ou a remoção da décima vitória. Não houve alteração de ROM neste lote.

**[IA C · Itens da Gen 1–4](../mods/hoenn/gen1-4-itens-galactic/README.md)** · Normal `e2cee69a` e Hard `aeeb1c31`. Após o #369, aplicar `gen1-4-itens-galactic`. Mantidos o ZIP do Porymap e os avanços da Rota 14, de Birth Island e de Navel Rock. [Provas nas duas edições](../docs/design/itens-galactic/README.md). No fim da missão Galactic, os diálogos e a mochila usavam os três itens modernos. A correção troca os identificadores e as falas para os Orbs clássicos sem renomear itens existentes. No porto, os bilhetes já usavam a grafia sem espaço. A mochila agora coincide com o diálogo. O teste recompõe o par anterior para excluir alterações fora desses trechos.

**[IA A · Rota 14, Birth Island e Navel Rock](../docs/design/orla14/README.md)** · Gen 1–4 Normal `202bae59` e Hard `56ff24d4`. Após o #366, aplicar [gen1-4-orla14](../mods/hoenn/gen1-4-orla14/README.md). J505 e suas vistas laterais usam o mesmo contorno. Os dois cais compartilham J717, com fundos distintos para as saídas leste e norte.

**[Rival de Pallet · IA C](../Aqui/revisao-ia-c/README.md)** · Gen 1–4 Normal `1c3cf676` e Hard `266ce0bc`. Após o #362, aplicar [gen1-4-reencontro-unico](../mods/hoenn/gen1-4-reencontro-unico/README.md). Com 21 insígnias e vitória em Pallet, o rival local passa para a Rota 19. Os mapas e a Rota 107 foram preservados. Para reproduzir na base, visite as duas passarelas com 21 insígnias e `0x407F = 0x6D63`. O teste de presença ignorava a vitória em Pallet e carregava o rival nas duas. [Antes e depois](../docs/design/revisao-ia-c/README.md).

**[IA B · Ginásios e retornos](../Aqui/revisao-b/README.md) · casos 11 e 14** · O #345 substituiu a planta do #247 e o #290 nivelou os desníveis depois da triagem do #280. Antes de mexer no piso, compare a ROM em uso com os desenhos e repita a volta no mesmo estado de campanha. Em 24.31 o treinador abordou o jogador em (4,8). A passagem leste entre (5,3) e (13,14) permite voltar sem remover o NPC. Os [42 pares](../Aqui/revisao-b/pares.tsv) e as [46 posições](../Aqui/revisao-b/posicoes.tsv) passaram na Normal e na Hard do #364.

**[Capítulos lendários](../docs/design/lendas/README.md)** · Gen 1–4 Normal `80f1b6e1` e Hard `c1da4317`. Após o #361, aplicar [`gen1-4-lendas`](../mods/hoenn/gen1-4-lendas/README.md). Preservar as variáveis 0x4076 a 0x407A, os eventos dos 13 mapas e os bilhetes compartilhados. Os capítulos são opcionais. As aparições de Sevii e Lilycove ficam nas praias.

**[Mata do lago](../docs/design/mata-lago/README.md)** · Gen 1–4 Normal `4ba3e84c` e Hard `5c2e29b3`. Após o #360, aplicar [`gen1-4-mata-lago`](../mods/hoenn/gen1-4-mata-lago/README.md). Pedido “Eu tinha pedido mais fileiras de árvore pequena, não aquela ali. Po vacilo. Ajeita isso aí, é uma área que nem dá pra entrar. Só não quero nada distorcido, apenas coisa natural”. A fileira grande escondia parte da mata e o canto oeste terminava duas células antes do fim da água. Segunda revisão do #361 a pedido do jogador. A sombra da água acabava antes da curva e a encosta começava com meia parede sob a árvore grande. O teste anterior comparava a mata a partir do pixel 104, deixando a quina de fora. Conferir a partir do pixel 88 nas duas câmeras, na volta e no Continue. Usar também a vista de Surf em (36,99) para deixar a quina à vista.

**[Costas e florestas](../docs/design/limites-costa/README.md)** · Gen 1–4 Normal `07eac43f` e Hard `38e82ca4`. Após o #359, aplicar [`gen1-4-limites-costa`](../mods/hoenn/gen1-4-limites-costa/README.md). O fundo de mar cortava a mata e as encostas. Em alguns canais, a mata encobria a continuação da água. Os ajustes de câmera e de cinco grades incluem a passagem de Surf até Lilycove e o recife de Kanto.

**[Mata de Dewford](../docs/design/mata-dewford/README.md)** · Gen 1–4 Normal `24ae6799` e Hard `8b219531`. Após o #358, aplicar [`gen1-4-mata-dewford`](../mods/hoenn/gen1-4-mata-dewford/README.md). Ao caminhar ao sul de Granite Cave e cruzar para Dewford, o fundo marítimo cortava a mata e havia um bloco de água em (59, 19). A câmera prolonga a encosta e a mata. A célula agora usa uma copa sólida. O mGBA confirmou ida, volta e Continue nas duas edições.

**[Praia de Dewford](../docs/design/dewford-praia/README.md)** · Gen 1–4 Normal `e958f883` e Hard `26425e7e`. Após o #357, aplicar [`gen1-4-dewford-praia`](../mods/hoenn/gen1-4-dewford-praia/README.md). A espuma tinha colisão de chão, as copas aceitavam passos e a câmera da cidade omitia o casal. A água voltou ao nível 1, as copas têm colisão e a câmera conserva os objetos originais. O mGBA confirmou Surf, pesca e retorno de save nas duas edições.

**L1 · [Rota 90 e Artisan Cave](../docs/design/rota90/README.md)** · Gen 1–4 Normal `f9cae2ff` e Hard `ca681f42`. Após o #356, aplicar [`gen1-4-rota90`](../mods/hoenn/gen1-4-rota90/README.md).

> Não tô conseguindo entender esse caminho aqui, e ali próximo às duas caves a esquerda, só consegui achar uma. Onde está a outra? E sobre esse caminho onde está o cursor vermelho, tá muito confuso, quero condizente. Com o mapa mundi

A 90 terminava em recife onde o Atlas mostrava a continuação sul. A 91 obrigava a contornar uma parede. A grade física do Atlas ainda deixava seis casas vazias depois de J1546 mesmo após abrir a borda no editor. A correção alinha a grade global, os deslocamentos, a câmera e o GPS. O PR inicialmente traçou no Atlas o atalho superior da 129. A revisão mantém apenas a passagem pela 90 e 91. Os dois lados do atalho recebem recifes e os saves nessas bordas voltam uma casa para a água. Conferir as seis faixas nos dois sentidos e as baterias anteriores antes de publicar outra edição deste trecho.

**L1 · [Surf no sul de Hoenn](../docs/design/sul-hoenn/README.md)** · Gen 1–4 Normal `3b04876d` e Hard `c92da857`. Após o #355, aplicar [`gen1-4-sul-hoenn`](../mods/hoenn/gen1-4-sul-hoenn/README.md).

Na 90, use Surf para a direita a partir de 94.27 (27,16). A câmera convertia os recifes de Hoenn em flores e repetia partes de outros tiles nos vazios. Corrigimos as quatro projeções e a água acima e abaixo de J1573. Conferir no mGBA entrando dos dois lados.

O primeiro recorte do PR #356 deixava dois intervalos no Atlas. A correção abre seis posições de Surf entre a 126 e a 89 a leste de Sootopolis e aproveita só a curva final sob Mirage Island para conectar a 130 à 91. O GPS acompanha os dois trechos em 1× e 2×. A saída da 131 (29,36) para a antiga 42 e o ramal horizontal da 128 para Ever Grande continuam fechados. Os dois nadadores seguem nas rotas de cima.

Na base #355, carregar 94.49 (0,11) e alternar esquerda e direita travava o jogo na sétima troca de mapa. A cópia dos gráficos primários deixava memória ocupada. Em J1580 ↔ J1570, o jogo agora libera o espaço após cada transferência e projeta os sete recifes da 130 na câmera da 91. O roteiro de mGBA em `mods/hoenn/gen1-4-sul-hoenn/provar.py` verifica 30 travessias consecutivas e 11 saves de menu por edição. As provas ficam em `provas/` junto à montagem. A checagem dos trajetos distantes usa as grades. Ao integrar, conferir as duas ROMs e os hashes do menu sobre a main vigente.

**IA 1 · [Pesca com um toque](../docs/design/pesca/README.md)** · Gen 1–4 Normal `6924ac68` e Hard `a10adbca`. Após o #354, aplicar [`gen1-4-pesca`](../mods/hoenn/gen1-4-pesca/README.md). Manter 120 quadros para responder e uma única fisgada nas três varas.

**IA 1 · [Menu da Gen 1–4](../docs/design/menu-roms/README.md)** · [aviso #353](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/353). Ao atrasar a resposta de `versions.json`, o link inicial permitia baixar a Alpha antes de escolher a edição. Agora o link só recebe um destino depois da validação. Em sites com catálogo, dois erros 404 também exibem a opção de tentar novamente. O teste do navegador cobre o carregamento, o erro, a recuperação e a versão do arquivo escolhido.

**B2 · [Eventos obrigatórios nos 24 ginásios](../mods/hoenn/gen1-4-eventos-obrigatorios/README.md)** · Gen 1–4 Normal `6884ff30` e Hard `2cd9b0f8`. Aplicar `gen1-4-eventos-obrigatorios` após o #348. Toda pendência no marco atingido fecha as entradas de todas as regiões, inclusive extras e escada do Oak. Preservar as quatro etapas do rival em Circuit Town, Fallarbor, Rune Isle e Lavender Town e as vitórias das baterias antigas. [Provas e limites](../Aqui/eventos-obrigatorios/README.md).

Ao reabrir uma bateria do #348 diante do ginásio extra de Lavender com uma insígnia e Eren pendente, a primeira montagem bloqueava a porta com o guia invisível. Continue restaurava os NPCs ativos da versão antiga. A nova montagem recupera os modelos do guia e do rival e solicita a criação dos objetos no retorno ao campo. A Silph já tem sua própria rotina. Nas duas edições o guia reapareceu sem dar um passo e a vitória no primeiro duelo sobreviveu como `0x6D41`.

**IA 1 · [Ginásios extras](../mods/hoenn/gen1-4-ginasios/README.md)** · Gen 1–4 Normal `950047e2` e Hard `9d94fc79`. Havia trajetos paralelos nas salas de treino. Cada sala agora tem só uma rota até o líder. Ao mudar a planta, verificar o Continue no piso antigo e na nova trilha. [Provas e comparações](../docs/design/ginasios-unicos/README.md).

**IA 6 · [Início em Circuit Town e ilhotas](../docs/design/circuit-inicio/README.md)** · Gen 1–4 Normal `1d8832fd` e Hard `b3988a79` após o #343. As pontas da grama eram escolhidas por uma única direção. Cada canto agora considera os dois lados e a diagonal, mantendo a espuma e os blocos de encontro.

**[Circuit Town · Passagem ao carregar](../docs/design/circuit-servicos/README.md)** · O save anterior da praça contém a cerca na janela de terreno. Ao continuar em 37.44 perto da abertura, recarregar a janela para recuperar a calçada. O teste parte de (56,6) na base #341, salva pelo menu e atravessa com a nova ROM. A exportação do Porymap também passou a ler os endereços das tabelas de retorno a partir do jogo para reconhecer o destino 43 nas duas edições.

**[Circuit Town · Localização](../docs/design/circuit-town-b2/README.md)** · O SAVE mostrava ROUTE 25 no lado da vila porque lia a seção inteira. Em 37.44, consultar também x. Conferir os dois lados após Continue, além de 62.0 e 76.48. Manter o nome de Sea Cottage e a placa da B1.

**[Circuit Town · Limite do lago leste](../docs/design/circuit-town/README.md)** · Na primeira montagem local, alargar o acesso ao porto sobre x=59 cobria a margem do lago em y=9 a 11 e uma luminária ocupava (58,11). A passagem agora usa x=60 e a montagem rejeita qualquer edição sobre água. As portas funcionam com comportamentos diferentes, 0x69 na casa e 0x60 no porto. [Regressão](../tools/hoenn/test_gen1_4_circuit_town.py).

**IA 6 · [Ilhotas e nadadores](../docs/design/ilhotas-surf/README.md)** · Após o #335, Gen 1–4 Normal `bfa9a194` e Hard `3d656876`.

Em 96.9 e 96.12, a origem 0.93 não oferecia encontros. As ilhas agora usam 76.3 e 76.4. Ao falar com o novo nadador em (23,44) na Rota 26, o limite antigo de IDs também interrompia a música da batalha. As leituras diretas e o seletor aceitam agora os IDs 1903–1966. A [prova](../Aqui/ia6-kanto/ilhotas-surf/README.md) acompanha a vitória, o retorno ao Surf e o Continue em Normal e Hard.

**21/12 · L2 · [Curva de Cinnabar](../mods/hoenn/gen1-4-curva-cinnabar/README.md)** · Após o #334, Normal `b7f3af2b` e Hard `de14c088`. Duas pedras a menos acima do ginásio. Manter a diagonal e o Continue em 0x154BC00.

**[Ever Grande · prédio de Steven](../docs/design/ever-grande-steven/README.md)** · Gen 1–4 Normal `3e2fafbf` e Hard `f8151adc`. O teste `test_all_maps_and_aliases` ainda esperava 2.112 mapas após o #332 adicionar o Mart (2.113). Com o 3º e o 4º andar, a contagem passou a 2.115 mapas e 1.743 plantas. Os dois primeiros andares usam mapas existentes. O [teste de regressão](../tools/porymap/test_campanha.py) confere também portas e escadas. Os 34 testes com `PORYMAP_CTRL_S=1` passaram. A reexportação confirmou 11.663 arquivos contra ambas as ROMs. O player web já carregava um módulo chamado `plantas` durante a montagem de uma etapa anterior. O módulo do prédio passou a se chamar `plantas_ever_grande` para evitar a colisão de nomes. A segunda montagem da L1 reproduziu as duas ROMs e o ZIP do Porymap byte por byte. [Reprodução e provas](../mods/hoenn/gen1-4-cobertura/README.md).

**[Cerulean Port](../docs/design/cerulean-cais/README.md)** · Gen 1–4 Normal `28686e3f` e Hard `5b9bcbd2`. Na ponta do cais de 37.44, a câmera repetia a montanha fora da grade e o mar mudava de cor. A [montagem](../mods/hoenn/gen1-4-cerulean-cais/README.md) fecha a lateral em (71,7), usa água na borda e atualiza a câmera e o navio no Continue. A pedra comum encobria a margem em (41,17). Os blocos 2EA e 2EB preservam a rocha da margem e as ondas, e a fileira fecha junto ao casco. Na revisão seguinte, as margens atrás do telhado e junto à cerca ainda misturavam as paletas 4 e 6. Os [novos contornos](../docs/design/cerulean-cais/margens.png) usam o fundo animado de 12B. Conferir (60,5), (68,10) e (60,12) no mGBA.

**21/12 · L2 · [Dewford e Cinnabar](../mods/hoenn/gen1-4-praia-dewford/README.md)** · Gen 1–4 Normal `2865acfd` e Hard `3f151d32`. Corrigidos o corte da praia junto à banca e o bloqueio a leste do ginásio. O teste de Pallet passa a rejeitar a colisão antiga nas copas já abertas no #329.

**21/12 · L2 · [Passagens atrás de telhados, copas e toldo](../mods/hoenn/gen1-4-telhados/README.md)** · Gen 1–4 Normal `2456aac5` e Hard `9a51778a`. A montagem bloqueava a primeira fileira junto com a parede ou o tronco. O teste cobre 258 casas e rejeita mudanças na forma dos prédios. [Passagens no mGBA](../Aqui/provas-ia2-gen1-4/telhados/README.md) · [Inventário e 44 revanches](../Aqui/l2-moradias/README.md).

**[Entradas das moradias e mercado de Pallet](../mods/hoenn/gen1-4-moradias/README.md)** · Em Saffron, entrar em uma planta de saída única levava ao centro da sala em (5,4). A porta central só se aplica a plantas com três saídas. Depois do #315, o mercado de Pallet já ocupava 96.13. As casas começam em 96.14 e a tabela de regiões inclui o mercado. O teste confere a ida e volta nas 47 entradas, os eventos de Pallet e o Continue de seis saves antigos por edição.

**[Paleta na divisa da Ilha 5](../docs/design/detector-portos/README.md)** · Na base do #322, ler só 37.16 ocultava a mudança de cor em (0, 16) a (0, 19). Use `conferir 37.16 --area 0 16 4 19 --camera 93.0 --via 92.90 --saida revisao-agua`. O detector aponta as quatro casas no #322 e nenhuma no #323.

**[Six Island e Water Path](../docs/design/water-path-original/README.md)** · Gen 1–4 Normal `41fb9713` e Hard `2c00bbce`. A ligação de Surf com a Rota 72 já aparece no Big Map em 1× e 2×. O cais, a trilha e as encostas voltaram à forma anterior ao #317.

**[Portos e rival por insígnias](../docs/design/acabamento-portos/README.md)** · Gen 1–4 Normal `490ac6d5` e Hard `2fb787fb`. O fundo de grama aparecia na margem de 13 fachadas. Em Seven, o relevo ocupava a água, o evento 1 ficava no mar e uma abertura no recife permitia contornar o barco. No caso 16, o código do #243 ainda criava atendentes. O novo teste rejeita o convite e confere a passagem livre nos pontos inativos. [Montagem](../mods/hoenn/gen1-4-acabamento-portos/README.md) · [Provas](../Aqui/ia6-kanto/acabamento-portos/README.md)

**[Idioma das falas da Gen 1–4](../Aqui/ia5-camaras-e-treino/dialogos-ingles/README.md)** · No #316, fale com os pais antes da escolha do parceiro ou com o vendedor em Mauville ou Cerulean. Algumas etapas anteriores gravavam falas em português nas duas ROMs. A [nova montagem](../mods/hoenn/gen1-4-dialogos-ingles/README.md) substitui 63 registros, incluindo os destinos dos viajantes, as dicas da Pokédex e as mensagens da Rota 26. O [teste](../tools/hoenn/test_gen1_4_dialogos_ingles.py) verifica a ausência das mensagens antigas, as novas linhas e a integridade dos demais bytes.

**[Two Island · Encosta na Rota 54](../Aqui/ia5-camaras-e-treino/saidas-surf/README.md)** · A conexão sul ocupou as linhas 20–23, onde a borda de J633 completava a península. As quatro linhas agora fazem parte da grade. As duas metades da Rota 54 carregam os mesmos bancos da ilha. O teste compara os patamares com a borda original e cruza a divisa abaixo da rocha nas duas versões.

**[Four Island · Rota 66 e outras divisas de Surf](../Aqui/ia5-camaras-e-treino/saidas-surf/README.md)** · Na base #311, seguir para o sul ao lado do iate terminava em água bloqueada. J635 só se conectava a oeste e a entrada de J1345 estava fechada. As duas faixas agora coincidem. A linha de pedra fecha os vãos sob o iate e junto ao gelo. A regressão lê a grade ativa do vizinho e cruza os dois limites da ilha no mGBA. [Correção e hashes](../mods/hoenn/gen1-4-saidas-surf/README.md)

**[Rota 97 · Margens do canal](../docs/design/margens-naturais/README.md)** · As copas sobre o mar do #308 perderam o chão. A câmera salva na divisa também mantinha água no canto. Na quinta travessia o jogo reiniciava por acumular cópias dos gráficos. J1837 tem 90 mudanças em terreno bloqueado e três de contorno na água. As colisões e o comportamento de Surf foram preservados. A câmera do Continue inclui a diagonal nordeste da Rota 18. A travessia reaproveita os gráficos primários comuns e mantém a troca das paletas e do banco secundário. O mGBA abriu baterias do #307 e do #308 dos dois lados, confirmou dez bloqueios, 16 travessias seguidas com zero buffers pendentes por edição e o retorno pelo menu em Surf. [Montagem](../mods/hoenn/gen1-4-margens-naturais/README.md)

**20/12 · IA 3 · [Boca de Surf e faróis](../mods/hoenn/gen1-4-saida-104/README.md)** · O braço da Rota 38 tinha dois recifes de ponta sem conexão nativa. Na Rota 97 a interpolação deixava degraus sem pedra, uma sobra de grama e a mata terminava em linha reta. Em Vermilion o limite ficava seis linhas abaixo das bases dos faróis. Na volta da Rota 38, a 16ª coluna da câmera sobrescrevia a água ainda visível à esquerda. Preservar a coluna que está saindo apenas nesse passo para leste. Nos testes, limpar a janela do SAVE após mover o nadador ainda produziu uma tela incorreta e permitiu descer. A versão final recompõe a janela da grade J486 no destino e evita o barco. [Antes e depois, colisões e reinícios](../Aqui/provas-gen1-4/ia3/recifes-vermilion/README.md).

**IA 2 · [Rota 97, família e ciclistas](../Aqui/provas-ia2-gen1-4/ciclismo/README.md)** · Sobre o #306, aplicar [gen1-4-ciclismo](../mods/hoenn/gen1-4-ciclismo/README.md). Normal `e04c432f` e Hard `9144a794`. Preservar 96.12, as duas saídas ao norte da Rota 18, o acesso ao balcão de Cerulean, as variáveis `0x409D` e `0x40A1` e a entrega em casa. Reexportar o ZIP e as duas ROMs juntas.

**[Traço ausente na Rota 122 e passagem a leste de Six Island](../docs/design/surf-122-sevii/README.md)** · O cursor reconhecia a Rota 122 sem um traço entre as margens. Em Water Path faltavam a conexão leste e uma abertura no recife. Verificar os dois níveis do Atlas e comparar as mesmas 77 casas dos dois lados da divisa. A Rota 130 usa a ilha permanente, inclusive após Continue.

**[Identificação das rotas de Surf](../Aqui/ia5-camaras-e-treino/rotas-surf/README.md)** · A janela de entrada e o Atlas usam os mesmos números. Uma divisa entre mapas da mesma rota não repete o aviso.

**[Corte na montanha de Two Island](../Aqui/ia5-camaras-e-treino/encosta/README.md)** · O filtro de mar aberto cobria a montanha abaixo da linha 19. A borda de J633 agora desenha os três patamares até a água.

**[Ilhotas do Atlas](../Aqui/ia6-kanto/ilhotas/README.md)** · Em 93.20 (11,11), o canto externo 0x1AC desenhava água dentro da areia. Usar 0x1AD quando só a diagonal toca a água. Em 90.64, pintar todo o miolo disponível deixava uma faixa de três casas. A ilha agora comporta uma moita com praia em volta. O mGBA confirmou o desembarque e a retomada nas duas ROMs.

**19/12 · IA 1 · [Nadador de Sea 31](../mods/hoenn/gen1-4-nadador/README.md)** · Após o #300, Normal `beb939fb` e Hard `7ea78ebd`. Em 90.66, preservar o evento 1 em (5,9), o acesso pela direita em x=6, y=10–16 e a migração de saves em `0x478080`. O Continue mantém o jogador na posição salva.

**19/12 · IA 1 · [Saída sul de Three Isle Port](../mods/hoenn/gen1-4-sea31/README.md)** · Após o #299, Normal `27807410` e Hard `f9b66197`. Manter as conexões recíprocas 37.49 ↔ 90.66, as grades J643 e J1182, a faixa navegável no Atlas e o código em `[0x477F00, 0x478080)`. A travessia reutiliza os gráficos primários para evitar o acúmulo de 20 KiB por passagem.

**19/12 · IA 1 · [Contorno de Surf](../mods/hoenn/gen1-4-mar-aberto/README.md)** · Após Lavender e a Rota 12 do #298, Normal `4328ef3b` e Hard `e787bce8`. O Porymap e o mGBA conferiram 11.503 blocos em 437 mapas, incluindo o estaleiro. Preservar o canal de Petalburg, a borda da câmera em `0x477C00` e a tabela de Continue em `0x50C400`.

**[Lavender e Rota 12](../Aqui/ia6-kanto/costa-lavender/README.md)** · Em 76.17 (61,19), a segunda coluna do recife e a repetição da borda enchiam a tela de pedras. Em 37.30 (23,60), a última linha de Coast 23 aparecia sobre a entrada navegável do estaleiro. A montagem corrige a grade e a câmera. Ao revisar, atravesse também em (23,59) e confira o bloqueio ao sul dentro do canal.

**[19/12 · Pacifidlog e Petalburg Coast](../Aqui/ia5-camaras-e-treino/atlas-petalburg/README.md)** · Na versão do #295 faltava o pixel (92,98) na linha de Surf a oeste de Pacifidlog. O editor desenhava bordas apenas nos blocos grandes. As duas escalas agora preservam o contorno dos 34 blocos, inclusive junto aos arcos de caverna. Dois trechos de recife fechavam a entrada norte de Petalburg Coast. O novo canal permite ida e volta e mantém a posição após Continue.

**[19/12 · Fallarbor](../Aqui/ia5-camaras-e-treino/wally/README.md)** · Quatro metatiles de encosta cobriam o telhado. A mata terminava no meio das árvores. A correção fecha os contornos nas próprias grades e mantém a passagem até os dois prédios.

**19/12 · IA 1 · [Fire Emerald e entrega em casa](../mods/hoenn/gen1-4-fire-emerald/README.md).** Após o #293, Normal `8b368c49` e Hard `20790b3a`. O pai entrega a Good Rod em 30 casas, inclusive Pallet. Em Littleroot, a mãe entrega. Preservar os scripts de origem a partir de `0x472600` e o título em `0x472800`. SELECT sozinho mantém a tela de abertura.

**19/12 · IA 1 · [Repelentes](../mods/hoenn/gen1-4-repel/README.md).** Após os encontros do #291, aplicar a etapa de lojas e renovação. Normal `ed7311ca` e Hard `1654d7eb` usam a variável `0x40DF` e a área de ROM de `0x472000` até antes de `0x472600`. Manter as compras sem insígnias e o Continue com Super Repel ativo.

**18/12 · IA 1 · [Praias e cais de Cerulean](../Aqui/alerta-visual-234/ia1/praias/README.md).** Corrigidos cantos retos sobre a água, apoio incompleto da casa e posição isolada junto ao casco. Os [encontros de superfície](../mods/hoenn/gen1-4-encontros/README.md) agora usam várias famílias por método em vez de repetir uma única família na água.

**[18/12 · Tela azul ao ampliar o Atlas](../Aqui/ia5-camaras-e-treino/sem-bases/README.md).** Com um limite de 12.288 bytes por bloco livre, R reproduziu o erro da linha 181 de `journey_world_map.c`. O zoom tentava reservar 12.576 bytes. A montagem passou a usar duas áreas fixas de EWRAM. Nas ROMs finais o mesmo ensaio abriu o zoom, fechou o mapa e devolveu o controle do jogador.

**[18/12 · Água sobre o boné e Surf na grama em Pallet](../Aqui/ia6-kanto/pallet-lago/README.md).** A antiga ponte permitia Surf sob a entrada. O piso e o gramado agora ficam no nível 3. Ao retomar um save antigo na faixa seca, conferir se a montaria desaparece e se a posição se mantém.

**18/12 · [Menu do caminhão e Good Rod](../Aqui/alerta-visual-234/ia1/abertura/README.md).** A lista passou a respeitar a resposta ao professor. A entrega automática introduzida nessa etapa foi corrigida na atualização Fire Emerald. Ao testar os laboratórios, reler os endereços e a chave da mochila depois da troca de mapa.

**[IA 5 · Água cortando a mata de Celadon](../Aqui/ia5-camaras-e-treino/mata-celadon/README.md).** Após a conexão do porto, a consulta de vizinhos retornava água em 413 posições externas. Reproduzir em (25, 37), (4, 37), (4, 31) e (4, 2). A câmera agora usa a borda nativa de J487 nas células sem terreno. Para detectar regressões, conferir a câmera junto ao limite, inclusive após Continue. Uma renderização só da grade não mostra a falha.

**[IA 5 · Linha verde e bloqueios invisíveis em Celadon](../Aqui/ia5-camaras-e-treino/patio-celadon/README.md).** Em (44, 33), cinco bordas superiores na linha 32 atravessavam o piso. A junção passou a usar duas bordas inferiores, os dois cantos internos e o centro. Em (8, 13) e (29, 12) do porto, a areia já bloqueava o jogador. As pedras agora identificam as duas barreiras, preservando os limites da grama e da água. O teste cobre as duas fileiras e a volta pelo Continue.

**[18/12 · Frestas na água e passagens em terra](../Aqui/ia6-kanto/margens/README.md).** Ao cruzar de 0.30 para 0.3 em x=5, o chão com desenho de água permitia andar no mar. A altura de água e os recifes corrigem a divisa. Conferir também o retorno com uma bateria anterior, pois a janela salva pode conservar a colisão antiga.

**IA 5 · Integração dos PRs #283 e #284.** Os dois ajustes partiam do #282 e trocavam a mesma chamada em `0x151292`. Manter apenas um deles deixaria saves antigos sem a correção da outra costa. As [margens](../mods/hoenn/gen1-4-margens/README.md) agora chamam o Atlas do oeste em `0x46E030`, que prossegue no porto de Celadon. O [teste](../tools/hoenn/test_gen1_4_margens.py) verifica a sequência nas duas edições.

**18/12 · IA 1 · [Ícones sobre cavernas e posição no Atlas](../Aqui/alerta-visual-234/ia1/atlas-oeste/README.md).** As caixas grandes cobriam entradas e parte das ilhas. A entrada de One Island ainda usava o deslocamento da tabela antiga. A montagem agora protege os pixels das cavernas, limita cada símbolo à área disponível e lê o centro da cidade quando o jogador está em terra. A Rota 104 tem verificação própria de continuidade. No mGBA, espere o fim da rolagem e da placa de rota antes de conferir a posição. No Continue, teste as baterias gravadas nos antigos canais verticais.

**17/12 · IA 2 · [Porymap e ROMs fora de sincronia](../Porymap/README.md)** · Ctrl+S salva os dados do projeto. A ROM continua na versão anterior até a montagem. No teste, salvar uma mudança de colisão em 96.8 faz a comparação com o ZIP anterior falhar em J1835. Depois da montagem a releitura confere nas duas edições. O teste também rejeita IDs de preenchimento entre os bancos gráficos. O par sem a edição experimental conserva Normal `78a573e4` e Hard `0e728a35`.

**17/12 · IA 4 · [Faixa do guia de ginásios](../Aqui/provas-gen1-4/ia4/guia-insignias/README.md).** No primeiro ensaio, a barra do nome da dupla de Mossdeep tocou a linha inferior das insígnias. A legenda final usa “TATE E LIZA”. A captura dos ícones e do contador permanece igual ao percorrer as oito posições de cada região.

**17/12 · IA 2 · [Seletor de edição no Pages](../Aqui/provas-ia2-gen1-4/publicacao-268/README.md).** A câmera e o cartão chegaram aos downloads Normal `b0607e50` e Hard `148f29e7`. O teste de recuperação do player exige que a lista possa ser carregada de novo sem iniciar o jogo padrão. Preservar os hashes das duas ROMs.

17/12 · [IA 3 · Recifes que apareciam no canto sudoeste do canal](../Aqui/provas-gen1-4/ia3/rota114/divisas/README.md). A consulta de dois vizinhos terminava uma coluna antes de alcançar a água real. O teste compara as duas direções, oito fases de animação e os saves antigos nas duas edições.

17/12 · [IA 3 · Continue na primeira tábua de Cinnabar](../Aqui/provas-gen1-4/ia3/cinnabar-268/README.md). Em (5,15) o bloco `0xF3F8` aceita dois níveis. Testar a altura do personagem ao lado da posição para identificar um retorno incorreto.

17/12 · [Caso 10 · Conferência do #264](../Aqui/provas-gen1-4/ia3/rota114/braco/README.md). O Pages publicou Normal `cf732c4d` e Hard `73610dd5`. O #265 verifica as quatro saídas pelo recife 92.69 e guarda o braço de 92.74 como ensaio separado. As duas soluções usam o mapa 96.7 e a entrada do Continue em `0x4F3900`. Não empilhar os patches nem trocar os saves de teste.

16/12/2026 · IA 2 · [Ligação da foz nas duas ROMs](../Aqui/provas-ia2-gen1-4/foz/README.md). A projeção nova segue o azul, o Continue atualiza os recifes e a Rota 115 fica intacta. Os bloqueios descritos abaixo se referem a etapas anteriores.

16/12/2026 · IA 4 · [Insígnias sobre o tempo de jogo](../Aqui/provas-gen1-4/ia4/estojo-alinhado/README.md). O teste antigo aceitava a troca de página com os oito quadros vazios. Os ícones começavam na linha 13 em vez da 15. O novo teste compara os quadros ocupados, as lacunas, o relógio e a contagem nas três páginas da Normal e da Hard.

**17/12 · IA 2 · [Nove pares de patamares nos sete mapas editados](../Aqui/provas-ia2-gen1-4/retornos-258/README.md)** · A comparação do arquivo #258 com a ROM atual falhava por usar a versão errada. Recuperadas as etapas #256 e #257 em memória, há passagem gravada nos dois sentidos em cinco pares. As quatro voltas calculadas ainda exigem prova. Sem nova visita ou alteração de terreno.

**17/12 · IA 2 · [Caso 14, origem dos desníveis](../Aqui/provas-ia2-gen1-4/retornos-258/origem-264/README.md).** Nos 22 mapas sinalizados, os 571 blocos de salto mantêm direção e posição. Os 42 pares já tinham o mesmo sentido único local na base original. A análise de grade não decide a volta por outros andares ou por eventos. Preservar os atalhos até comprovar um bloqueio no trecho editado.

16/12/2026 · IA 2 · [Caso 10 após o #259](../Aqui/provas-ia2-gen1-4/piloto-rio-114/FAIXA.md). A projeção suave esconde um desvio em 162 posições por edição. A margem repete a mesma arte a cada dois tiles. Manter o bloqueio.

16/12/2026 · IA 2 · [Recife antigo, janela bloqueada após Continue e salto do marcador em 95.67](../Aqui/provas-ia2-gen1-4/piloto-rio-114/README.md). Correção demonstrada em cópia de teste. A saída a oeste ainda está fechada no jogo publicado.

16/12/2026 · IA 2 · [Cinnabar com a ponta além da ilha, ondas na mata da 104 e retorno nas Rotas 115 e 123](../Aqui/provas-ia2-gen1-4/recuo/README.md). Repetir os controles de pé e de Surf ao alterar o Continue.

16/12/2026 · IA 4 · [Braço norte de Lavender](../Aqui/provas-gen1-4/ia4/lavender-norte/README.md). Na base #255, andar da travessa para o norte em x=4–6 percorria 28 casas até o limite do mapa. Retirar só as 14 primeiras fileiras deixaria tábuas antigas na janela restaurada por Continue. Conferir a bateria de (4,2) a pé e outra no mesmo ponto em Surf. O bloco central distingue os dois casos. Após a mudança, só a primeira vai para (4,14). Repetido também a partir de 90.2 nas duas edições.

16/12/2026 · IA 4 · [Retorno por desníveis](../Aqui/provas-gen1-4/ia4/desniveis/README.md). Na primeira busca, o percurso de (23,12) a (25,12) em 24.44 bloqueou em (25,9) na altura 4. A busca descartava a altura ao entrar na ponte. Guardar o nível de chegada nos blocos de altura 15, testar a posição e a locomoção após cada comando e incluir os passos em Surf antes do desembarque. Em 24.0 (3,38), aguardar a transição de escada para 98.14 antes de decidir se o salto terminou. Os [seis testes de conferência](../Aqui/provas-gen1-4/ia4/desniveis/test_conferir.py) incluem a troca de bateria e a passagem incorreta sobre o piso quebradiço. Evidências em Normal `a8fa108f` e Hard `5ce7c5d7`.

16/12/2026 · IA 2 · [Fallarbor, casos 01–02](../Aqui/provas-ia2-gen1-4/fallarbor-234/README.md) · Normal `710ca620` e Hard `7078c669` após a costa. A primeira tentativa apenas deslocou a copa de (2,24) para a linha 25. O terreno novo preserva as casas livres e coloca duas fileiras fechadas abaixo delas. Reabrir saves nos três mapas antes de andar. Preservar a grade e a tabela até antes de 0x4F3460. Continuam pendentes a Rota 104, o braço oeste da Rota 114 e a auditoria de ledges.

16/12/2026 · IA 2 · [Rota 114, caso 10 do #234](../Aqui/provas-ia2-gen1-4/fallarbor-234/rota114/README.md) · Diagnóstico do #254, sem alteração de ROM. Normal 318566bf e Hard 79d0515e conferidas em roms/. As quatro colunas da queda permitem subida e descida. Mesmo após SAVE e Continue, a saída oeste segue interrompida nas linhas 16 a 18. Preservar a conexão existente na linha 40. A IA 3 precisa conferir os dois destinos com a IA 2.

**16/12 · IA 2 · [Casos 06–09 e telhado de Cinnabar](../Aqui/provas-ia2-gen1-4/costa-234/README.md).** O #253 desenhava a borda do telhado em cima do Surf em (19,0), as tábuas na frente do personagem e água sem contorno em cinco margens. Alterar só a camada do telhado deixava a montaria em cima do prédio. Recuar o topo, manter o beiral e a porta, completar o apoio e corrigir a janela do Continue também nos seis vizinhos. [Teste das duas ROMs](../tools/hoenn/test_gen1_4_costa_234.py).

**14/12 · IA 1 · [Water Path após o #248](../Aqui/alerta-visual-234/ia1/pos-248/README.md).** Reabrir em 37.56 com o teste de piso do #245 rejeita 14 registros. A nova margem usa altura 3 em (15,9) e (18,20). Use `--margem-248` no par atualizado, confira o modo antes de andar e repita o percurso após salvar e reiniciar. As 36 retomadas e voltas passaram na soma da Normal e da Hard.

**14/12 · IA 5 · [Teste de acesso a partir das divisas](../Aqui/ia5-camaras-e-treino/habitats-234/COSTA-248.md).** A prova curta começava no habitat. Na Rota 115, um treinador pode interromper a virada em (11,18) antes do passo e dois podem desafiar juntos em (13,7). O teste agora termina o duelo, confere a posição e só repete o comando se o jogador ficou parado. O perfil `--costa` usa os 977 registros atuais da AREA e mantém o ensaio de 975 no histórico. As duas edições passaram sem alteração de ROM.

**15/12 · IA 6 · [Caso 16 na Torre e em Four Island](../Aqui/ia6-kanto/torre-four/README.md).** No #248, subir ao segundo andar da Torre expunha o rival em (16,5) antes do duelo. Em Four Island, chegar de Surf a oeste, pelo cais ou pela casa iniciava uma fala com o ator fora de quadro. Ao voltar à praia ele estava em (8,25), pois a remoção fora da câmera deixava a marca de ocultação desligada. A Torre agora cria o ator ao iniciar o evento. A ilha usa a chamada do PokéNav e grava a ocultação. As duas cenas limpam também os atores antigos no Continue. Os [seis testes](../tools/hoenn/test_gen1_4_rival_torre.py) verificam as provas nas duas edições, inclusive derrota e nova tentativa, retorno e passagem livre.

**15/12 · IA 5 · [Slam antecipado em Nicolas](../Aqui/ia5-camaras-e-treino/golpes/nicolas/README.md).** O seletor comparava o repertório direto da espécie no nível sorteado e no 100. Slam vinha de uma pré-evolução, o que deixava passar o golpe até no nível 30. O registro 3358 usa Knock Off quando Victreebel está abaixo do 47. Os controles recusam o defeito original, a troca tardia e alterações de PP, do primeiro integrante e do homônimo 3160.

**14/12 · IA 5 · [Fontes dos golpes de Victreebel](../Aqui/ia5-camaras-e-treino/golpes/manuais/README.md#o-que-falta-após-o-248).** A consulta de origem parava na primeira fonte histórica. O teste do #248 percorre a linhagem até Bellsprout. O registro 3358 de Nicolas usa Slam no nível 37, abaixo do primeiro aprendizado por nível encontrado em Scarlet e Violet. A decisão sobre o gerador está pendente.

**14/12/2026 · [Correção de Pallet, Rota 115 e Water Path](../Aqui/provas-ia2-gen1-4/alerta-234/README.md).** A bateria guarda as peças visíveis e a pose do personagem. Mesmo com o terreno novo, o Continue restaurava a margem antiga ou deixava o jogador no modo errado. A [rotina](../mods/hoenn/gen1-4-pallet-rota115/README.md) compara a posição e o valor de cada peça e, em Water Path, a altura e o gráfico do protagonista. Os 24 saves do #246 voltaram a permitir saída e nova gravação. Conferir também a camada da ponte, o passo ao sul de Pallet e as duas pedras da Rota 115. Restam cinco margens no filtro visual.

**16/12 · [IA 3 · Rota 114 no #253](../Aqui/provas-gen1-4/ia3/rota114/README.md).** O chão de água em (0,16) permite Surf, mas falta a conexão a oeste. As duas viagens pelo mar começam em outra partida. O teste `ligacao.py` rejeitou o percurso desde o rio nas quatro partidas. Comparar a equipe inteira em cada reinício. Entre viagens, a amizade aumenta com os passos.

**Histórico do #246 · Water Path e Rota 115.** Em 37.56, o personagem entra no mar a pé em (16,8) e (19,19) e pode salvar sobre a água. Em 0.30, duas pedras têm só metade do desenho. A [reprodução no #243 e no #233](../Aqui/alerta-visual-234/ia1/v13/README.md) separa o erro de colisão das demais margens. Os [saves de teste](../Aqui/alerta-visual-234/ia1/v13/water-path.zip) começam em terra. No sentido inverso, a montaria permanece na grama após Continue. [Saves e saída em quatro passos](../Aqui/alerta-visual-234/ia1/v13/DESEMBARQUE.md). A IA 2 mantém esses dois exteriores.

**14/12 · Caso 11 do #234 e #235.** Na versão anterior, entrar em Fallarbor, mapa 87.3, e ir a (22,52) revela copas cortadas e fundo turquesa em x 20–21 e 24–25. As provas de acesso não detectavam o defeito visual. [Comparação e reprodução](../Aqui/provas-gen1-4/ia4/plantas-235/README.md) · [Teste da composição, colisões e curvas](../tools/hoenn/test_gen1_4_plantas.py). Para verificar a migração, abra o SAVE antigo de (17,30), agora bloqueado, e confira a chegada em (27,54).

**Gen 1–4 · Saída norte de Lavender.** No #243, as seis colunas terminavam no recife. O ensaio da nova praia revelou também [51 casas de areia desenhadas como água em 1× e cinco em 2×](../docs/design/ia4-transferencia-lunar-gen1-4.md). A [montagem integrada](../mods/hoenn/gen1-4-lavender-lunar/README.md) registra 96.6, atualiza a margem e descarta uma única vez a imagem salva do recife no mapa 90.0 ao migrar da v12. Para repetir, retome os [saves do limite norte](../Aqui/provas-gen1-4/ia3/campanha-lunar/README.md) e atravesse nos dois sentidos. Os demais mapas continuam com sua própria fila de revisão. O conflito do #233 também atingiu o registro da costa. Conservar a chamada opcional do ensaio da IA 1 no caminho de teste e manter a função que monta a costa sem instalar o desenho do piloto.

**Gen 1–4 · #245, Surf e Continue.** A [IA 3](../Aqui/provas-gen1-4/ia3/water-path/README.md) reproduziu 6 retomadas a pé no mar e 8 com Surf em terra, incluindo grama de altura 3. Os 22 controles conservaram o modo correto. [Em Pallet e Cinnabar](../Aqui/provas-gen1-4/ia3/portos-234/README.md), a posição sozinha não distingue os dois níveis legítimos. A tábua de Pallet cobre o jogador em Surf e (13,27) permanece bloqueada. As portas dos três portos permitiram o retorno.

**Ferramentas.** O teste de saves dos portos era pulado desde a integração lunar. Agora recompõe o #243 em pasta temporária e exige os hashes originais antes de conferir as partidas. O leitor da imagem da Pokédex passou a fechar o arquivo após a comparação do Atlas.

**Saffron e Silph · [provas do #236](../Aqui/ia6-kanto/ocupacao-silph/README.md).** Com cinco insígnias de Kanto em (24,16), o #233 mostrava guardas porque a visibilidade dependia da vitória. O par atual consulta a permissão da missão, trata os atores salvos e retira o rival tardio do 7º. A visita com Cartão, derrota, retorno e vitória preservou a aliança. O [#238 nos portos](../Aqui/ia6-kanto/chamada-portos/README.md) continua com a revisão de outras cenas. A [Torre e Four Island](../Aqui/ia6-kanto/torre-four/README.md) receberam uma correção na etapa seguinte da IA 6.

**Correção do caso 13.** A ROM do #230 armazenava o gráfico 0x117 em linhas que misturavam poses diferentes. Os primeiros quadros eram transparentes. O [reparo e os controles](../Aqui/alerta-visual-234/ia1/README.md) reorganizam as 40 faixas, conferem a imagem na memória do emulador e preservam a posição dos NPCs.

**Rota 10 · [controle do caso 13](../Aqui/alerta-visual-234/README.md#controle-negativo-do-caso-13).** O quadro de 16 × 32 dos NPCs 5 e 3 chega à memória de vídeo com apenas dez linhas contendo pixels. A verificação local rejeitou o mesmo quadro nas duas edições. Corrigir o gráfico compartilhado e revisar as 17 referências em 12 mapas.

**Gen 1–4 · [16 casos de referência e 40 capturas no mGBA](../Aqui/alerta-visual-234/README.md).** Um trajeto transitável pode continuar visualmente quebrado. A Rota 115 conserva meia pedra de outra família. Em Pallet a copa bloqueia (13,27), e em Saffron a condição que esconde os guardas também registra a vitória. Com Leaf em Kanto o ator do circuito oferece o mesmo duelo em quatro portos. Reproduzir os casos #234–236 e #238 antes de editar. Manter a base de comparação e acrescentar a solução e as provas do par final em cada correção.
**Gen 1–4 · Comandos na água.** Na [viagem experimental da Hard](../Aqui/integracao-ia1-pos-228/README.md), o personagem permaneceu em (0,6) na ida e em (18,42) na volta após um comando. O teste passou a esperar a mudança de posição e repetir o comando até quatro vezes antes de falhar. As duas viagens passaram sem alterar a ROM pública.

**Gen 1–4 · Como evitar uma pista falsa em Vermilion.** Em 37.5, a seleção de terra admite as famílias de Elekid e Spoink mesmo com zero células de grama de encontro. A AREA do #230 mostra só Wailmer e Wailord. Conferir o gatilho no terreno antes de anunciar uma espécie. A [regressão do #234](../Aqui/ia5-camaras-e-treino/habitats-234/README.md) recusa uma célula de grama nova sem revisão e um ponto de Elekid sem grama. A prova em Surf registrou Wailord nas duas edições.

**Gen 1–4 · Wailmer só com Splash.** Com o jogador no nível 1 e a semente `0xB560 + 2536`, o filtro tirava Water Gun do Wailmer de Lucas e não havia ataque natural para substituí-lo. A correção consulta a permissão de Whirlpool por máquina antes do nível 6. Os [96 sorteios adicionais por ROM](../Aqui/ia5-camaras-e-treino/golpes/manuais/README.md) cobrem os níveis reais de 1 a 12, incluindo a entrada de Astonish no 6 e de Water Gun no 12.

**Gen 1–4 · Golpes antes do nível de aprendizado.** Na equipe 2391 com o jogador no nível 6, Plusle e Minun usavam Spark antes da hora. As listas manuais ignoravam o nível sorteado. A primeira substituição deixou seis casos da amostra só com status. A regra final prefere um ataque disponível ao trocar outro ataque. Os dois passaram a usar Quick Attack. A [regressão no mGBA](../Aqui/ia5-camaras-e-treino/golpes/manuais/README.md) confere 12.369 integrantes por edição, a correção das listas de Dianne e Owen, a ordem e os PP. A [montagem](../mods/hoenn/gen1-4-golpes-manuais/README.md) parte do #232 e preserva as curvas, os rivais e Harden.

**Gen 1–4 · Cantos noroeste e nordeste.** Na Cave00 do #228, observe as diagonais em (6, 12) e (24, 12). O teste anterior conferia a largura de areia e o acesso por terra. A peça lisa `0x3115` passava por ter a mesma colisão, mas interrompia a espuma. As [duas peças de canto](../mods/hoenn/gen1-4-curvas-praia/README.md) corrigem 54 posições em nove mapas. O [teste](../tools/hoenn/test_gen1_4_curvas.py) rejeita cantos lisos e invertidos nas 18 ilhas. As [provas no mGBA](../Aqui/provas-gen1-4/ia4/curvas/README.md) incluem a vista da Moon-Dream em 92.36, que já tinha areia em toda a volta.

**Gen 1–4 · Falso bloqueio em Slateport e na escada de Oak.** A automação esperava o duelo durante a conversa de Scott e verificava a escada antes de tentar descer. Após concluir a cena e dar o segundo comando na escada, [as duas edições passaram](../Aqui/ia6-kanto/portos-228/README.md). Os testes usaram o jogo publicado no #228 sem alterações.

**Gen 1–4 · Harden após o #226.** O BPS avulso do #223 exige a campanha do #221. Para manter a progressão dos rivais, use o [par completo](../roms/README.md) ou o [BPS refeito sobre o #226](../mods/hoenn/gen1-4-golpes-iniciais/rivais/). Nos [testes da IA 1](../Aqui/integracao-ia1-pos-221/README.md), 17 Metapod por edição receberam Harden e os oito saves de batalha e tutor passaram.

**Testes históricos de PWT e Sootopolis após o #226.** [Três verificações do catálogo e uma do resgate](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/actions/runs/49170004926) liam o caminho gravado no manifesto de 172. Hoje esse caminho contém o download da campanha. Os quatro leitores passam pela [mesma função do Atlas](../tools/hoenn/verify_atlas_route_pruning.py) para localizar os arquivos originais. Os testes mantêm os hashes esperados.

**#226 · ROMs antigas na pasta de downloads.** A verificação antiga exigia igualdade com a camada 172, enquanto o player aplicava os patches posteriores. A montagem agora compara o resultado de cada edição Gen 1–4 com a raiz de `roms/`. [Procedimento para todas as IAs](../roms/README.md#entrega-de-cada-pr).

No #215, salvar diante de Lorelei e escolher Continue trocava a estreia pela revanche quando só Hoenn estava vencida. Com apenas o título de Kanto, ocorria o inverso. A correção recompõe a região ao carregar o mapa. [Reprodução com os mesmos saves, causa e BPS](../mods/hoenn/gen1-4-regiao-continue/README.md)

A IA 1 integrou o reparo de Lorelei no #221. Reabra `A/entrada.sav` e `B/entrada.sav` do #215. Os pares do #226 e do #228 mantiveram os treinadores 1164 e 1470, respectivamente para A e B. O comando `conferir_lorelei.py --integrada` tentava conferir os ZIPs do #219 usando o hash do #221. Ele agora delega ao verificador do #221 e impede a gravação sobre o caso anterior. [Provas de campanha](../Aqui/provas-ia2-gen1-4/crise-sootopolis/ilhas-228/README.md).

No #221, crie Metapod diretamente ou gere a equipe de Charlie, registro absoluto 3170, com o jogador no nível 40. Os espaços 1 e 3 da equipe podiam vir sem golpe. O único registro de Metapod era Harden na evolução e o gerador descartava toda entrada de nível zero. A [correção](../mods/hoenn/gen1-4-golpes-iniciais/README.md) aceita essa entrada na criação quando é a única da lista. Nas candidatas Normal 0d89b938 e Hard 9d591e7c, os níveis 1 a 100 iniciaram com 30 PP. Reabra um save antigo sem golpe e ensine Harden com dois Tiny Mushrooms em Two Island. [Provas do tutor, da batalha, dos treinadores e do PWT](../Aqui/ia5-camaras-e-treino/golpes/torneio/README.md).

No #210, ao trocar Earthquake por Muddy Water e levar Swampert a Two Island com dois Tiny Mushrooms, o tutor recusava o Pokémon. O evento consultava uma variável que o seletor não preenchia e decidia a cobrança pela posição na equipe. A candidata lê os resultados da consulta e do ensino. O teste confirmou a troca paga e a desistência sem cobrança nas duas edições. [Causa e reprodução](../mods/hoenn/gen1-4-reaprendizado/README.md)

Na primeira visita a Four Island pela divisa oeste, o passo para a esquerda na despedida do rival devolvia o jogador ao mar. O teste cobre a visita de Surf e a saída de uma casa nas candidatas Normal e Hard, com SAVE e Continue. [Reprodução, capturas e correção](../Aqui/provas-ia2-gen1-4/acessos-dirigidos/README.md)

Nas Gen 1–4, 27 amostras de recife trocavam de desenho na divisa e dois recortes de casco só apareciam ao chegar a Cinnabar ou Five Island. A balsa regular também confundia o título da região de partida com o de Hoenn. A reprodução inclui os estados de bilhete e de Scott e as capturas antes e depois do reparo. [Câmeras, barcos e embarque para a Frontier](../Aqui/provas-gen1-4/ia3/fechamento/README.md)

Na prova de 96.6 do #220, entrar pela ilha 92.36 ainda levava ao vestíbulo 83.5, cuja saída provisória voltava a Lavender. [A transferência de portas](../Aqui/provas-gen1-4/ia4/lavender/transferencia/README.md) exige as quatro portas originais e testa ida e volta após Continue. A antiga escada de Shaymin precisa sair também da visão salva de Cerulean. No Atlas, conferir a margem leste quando o marcador pisca, pois ele cobre as duas posições de areia que apareciam como mar. As duas edições passaram na cópia privada do #221. Repetir após a compilação integrada.

Nos 14 vestíbulos do grupo 83, a saída funcionava mesmo com a textura de piso se repetindo além das pedras. A revisão inclui as bordas da câmera e o controle de 150 blocos antigos na retomada em 83.0. [Imagens e reprodução](../docs/design/ia4-vestibulos-gen1-4.md)

Na campanha do #210, um save em 92.36 ainda exibia a montanha antiga depois de corrigir a praia. A rotina de Continue agora reconstrói a vista nas 18 ilhas. O teste confere os dois cantos, o terreno em memória e o desembarque. [Como reproduzir, imagens e correção](../docs/design/ia4-contorno-cavernas-gen1-4.md)

Na praia de teste da Moon-Dream Cave, a porta funcionava mesmo com as duas quinas superiores da montanha em contato com o mar. O teste novo confere a areia nas diagonais, percorre a ilha a pé e retoma a partida nos dois cantos. Também compara as duas câmeras na divisa marítima em oito fases da água. [Defeito original, correção e provas privadas](../docs/design/ia4-moon-dream-gen1-4.md)

Em Sea000, um Continue da v12 pode restaurar a borda antiga pelo cache de cenário. A [prova da praia ao norte de Lavender](../Aqui/provas-gen1-4/ia3/lua/README.md) registra o bloqueio da v12, a limpeza local na migração e o passo nos dois sentidos após novo Continue, em cada coluna. A validação é da fonte privada. Ao integrar com a revisão de Cave13, conferir que uma migração não consome a versão necessária à outra.

Em saves gravados após a perda do Eon Ticket no #188, a autorização já concedida impedia pedir o item de novo. A candidata posterior ao #190 verifica também a apresentação no porto, o progresso na ilha e a posse na bolsa ou no PC. A prova abre o save com falha e testa a reposição em 17 balcões nas duas edições. [Reprodução e controles](../Aqui/ia5-camaras-e-treino/bilhetes/recuperacao.md)

Nas duas Gen 1–4, o retorno a Norman com 18 insígnias repetia a captura de Ralts. Após o Centro Espacial, Steven falava sem aparecer na casa. A candidata separa o progresso de Petalburg das outras vitórias e restaura o controle de presença de Steven pela missão. [Reprodução das duas falhas, correções e controles](../mods/hoenn/gen1-4-norman/README.md)

No #188, o atendente de Oldale consumia a distribuição do Eon Ticket mesmo quando o bolso de itens-chave estava cheio. A candidata só ativa a autorização após a entrega. O ensaio confere a falha original, o aviso corrigido, a nova tentativa depois de Continue e o embarque em Lilycove. [Provas e limites](../Aqui/ia5-camaras-e-treino/bilhetes/README.md)

Na Gen 1–4 do #202, receber a Old Rod em Dewford e pedir outra em Vermilion deixava duas na bolsa. A Super Rod se repetia entre Mossdeep e a Rota 12. O problema ocorria também na ordem inversa. Os quatro pescadores agora conferem a bolsa e o PC antes de oferecer o item. [Provas e saves da IA 5](../Aqui/ia5-camaras-e-treino/varas/README.md)

Na campanha Gen 1–4 do #200, a tela AREA de Finneon e Lumineon repetia o primeiro ponto após o 32º. A rotina contava 130 registros por espécie, mas o desenho parava no limite de 32 sprites. Na candidata, cima e baixo mudam de página ou percorrem os pontos com zoom. O ponto selecionado também aparece à frente dos vizinhos para evitar que a borda do marcador 28 cubra o centro do 32. [Reprodução, testes nos dois sentidos e integração com a costa](../Aqui/ia5-camaras-e-treino/area/README.md)

Na campanha Gen 1–4 do #183, a AREA de Wailmer e Wailord ainda desenhava oito pontos sobre a água retirada de Lavender. A correção elimina seis registros e desloca dois até a faixa navegável de Scene021. [Antes e depois, encontros por Surf e provas no mGBA](../Aqui/ia5-camaras-e-treino/lavender/README.md)

A [mudança da IA 6 sobre o #221](../mods/hoenn/gen1-4-rivais-golpes/README.md) corrige o repertório de abertura e aplica uma progressão aos rivais. Ao testar no mGBA, inicialize os dois geradores com a mesma semente e restaure a memória antes de cada caso. A execução contínua podia deixar bytes residuais na comparação de equipes. As [provas](../Aqui/ia6-kanto/golpes-rivais/README.md) preservam os 24 saves do #222 e comparam os atributos também na Hard.

Na abertura da Gen 1–4 do #221, o rival pode usar Brave Bird ou Overheat mesmo em níveis baixos. Nos testes do #215 e do #221, Red perdeu as 82 lutas em que pelo menos um adversário alcançou o nível do inicial ou o superou. A seleção competitiva admite golpes de ensino e de ovo. Esse diagnóstico antecede o teste da candidata acima. [Saves, controles e resultados das Rotas 22 e 103](../Aqui/ia6-kanto/iniciais/README.md)

Ao entrar em Pallet pela Rota 1 após vencer na Rota 103, Oak dizia que o jogador precisava de um Pokémon. No laboratório, até os rivais de Hoenn o chamavam de avô. A apresentação corrigida passou com os quatro protagonistas, incluindo o segundo inicial, a batalha e o Continue. [Falas e provas nas duas edições](../Aqui/ia6-kanto/primeiros-rivais/README.md) · [Patches e teste com #212 e #213](../mods/hoenn/gen1-4-pallet-welcome/README.md)

No #200, ao entrar em casa pela rua nas sete ilhas de Sevii e apertar para baixo, o jogador permanecia em (5, 8). A ponta do tapete permite andar. Só o centro em (4, 8) tem o comportamento de saída. A candidata da IA 6 inverte os pontos de chegada 0 e 1 das salas de família. O retorno direto funcionou nas sete ilhas nas duas edições. Quem salvou em (5, 8) pode sair com esquerda e baixo. [Antes, depois e Continue](../Aqui/ia6-kanto/quatro-aberturas/README.md) · [BPS por versão](../mods/hoenn/gen1-4-sevii-homes/README.md)

A ausência de uma porta fixa na lista de mapas não prova que o interior está fora de uso. O caminhão 25.40 recebe o jogador pelo NEW GAME. Já as saídas de 17.0 e 76.30 funcionam após Continue, mas voltar pelas fachadas leva aos portos. [Controles das duas aberturas e verificação das casas](../Aqui/ia6-kanto/interiores/README.md)

Na torre de Lavender, o teste antigo de entrada começava em um bloco inacessível. A volta da oficina deixava o jogador cercado em (21, 9). A escada direita ganhou passagem para o corredor, e o Continue recarrega a visão do primeiro andar para os saves antigos. [Reprodução a partir da rua e baterias antes e depois](../Aqui/ia6-kanto/interiores/README.md) · [Reparo e hashes das duas edições](../mods/hoenn/gen1-4-lavender-workshop/README.md)

A troca de Red por Brendan alterava os rivais a partir do save do navio. O diagnóstico compara os dois slots da bateria, os endereços da preparação do resgate e o comportamento após Continue nas duas Gen 1–4. [Correção e baterias recuperadas](../Aqui/ia5-protagonista/README.md)

A correção candidata da prisão Galactic restaura a paleta e preserva a abertura das três celas após Continue. O mesmo lote restaura o S.S. Tidal nos dois portos Gen 1–4. [Reprodução, saves e colisões](2026-12-02-galactic-celas-e-graficos.txt)

Na campanha Gen 1–4 com as câmaras do #177, a pista de Eren ainda levava a Fiery Path e os títulos das cavernas continuavam trocados. [Pista corrigida, títulos e passagens conferidas no mGBA](../mods/hoenn/gen1-4-wishstar-clue/README.md)

Com 20 insígnias, a Liga de Hoenn exige a vitória na qualificatória da Frontier, mas a primeira viagem indicada pelos portos depende do título da mesma Liga. [Reprodução em Gen 1–4 Normal e Hard](2026-12-02-frontier-qualifier-acesso.txt)

O adversário do PWT andava na linha −1 e desaparecia durante o anúncio. As capturas reproduzem o erro nas cinco edições. O registro documenta a conversão de coordenadas, a remoção pela câmera e a sequência de entrada corrigida. [Arena do PWT](../mods/hoenn/pwt-arena-positions/README.md)

Atual: [gates após merge112 e cavernas pendentes](2026-11-17-post-merge-release-gates.txt).

Atual: [visão desatualizada de mapas vizinhos](2026-11-17-neighbor-camera.txt).

Retomada atual: [barqueiro de Pacifidlog, rochas de Slateport e ligações restantes](2026-11-16-harbor-actors-rocks.txt).
Lote anterior: [Ocaso e diagnóstico de rotas sob glifos](2026-11-16-cave-underlay.txt).

Para o checkpoint de ROMs172 e a cadeia de provas, consulte
[CI, histórico e bloqueio da release final](2026-11-15-candidate-history-ci.txt).

Antes de alterar terreno, água, pontes, encostas ou objetos compostos, consulte
[inventário e reconstrução do atlas](2026-11-14-atlas-reconstruction.txt),
[canal sul, portos e cavernas criadas](2026-11-07-generated-area-review.txt),
[objetos e cantos costeiros](2026-11-06-objetos-e-cantos-costeiros.txt),
[limites e acesso sul de One Island](2026-11-05-limites-e-acesso-one-island.txt),
[campanha e câmeras costeiras](2026-11-04-campanha-e-cameras.txt),
[fotos de chegada e costas](2026-11-02-fotos-chegada-e-costas.txt),
[porta e ponte de Cinnabar](2026-11-02-video-cinnabar.txt),
[floresta de Fuchsia e rotas 14/15](2026-11-02-video-floresta-fuchsia.txt),
[erros dos nove vídeos de 28/10/2026](2026-10-28-videos-surf-tiles.txt) e
[o guia de ajustes GBA](../docs/AJUSTES-GBA.txt).

Registre local, reprodução, causa, solução e prova da ROM final. Diferencie
defeito confirmado, aparência nativa e verificação pendente. Não declare uma
correção validada apenas porque a imagem do mapa parece correta.
