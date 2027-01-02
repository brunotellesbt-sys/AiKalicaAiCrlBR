# IA 1 · Integração da Gen 1–4 Normal e Hard

**[Surf entre as Rotas 85 e 94](../docs/design/mar-85-94/README.md)** · Gen 1–4 Normal `4eee2fbf` e Hard `e6b0cb85`. A passagem a leste de Ever Grande tem seis casas de largura e aparece nos dois zooms do Big Map. Aplicar `gen1-4-mar-85-94` após a ponte de Vermilion do #409, incluindo Fuchsia e Seafoam do #408. [Pedido do autor](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/403#issuecomment-8306691449).

Histórico do #409 · **[Vermilion · ponte e limite de Surf](../docs/design/ponte-vermilion/README.md)** · Gen 1–4 Normal `a370905f` e Hard `2301972d`. [Pedido do autor](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/403#issuecomment-8306393918) · O Surf termina ao lado dos faróis. A ponte segue até a borda sul, com acesso a pé ao navio. Preservar a Rota 6 e os acessos de Celadon e da Rota 11. Aplicar `gen1-4-ponte-vermilion` após `gen1-4-fuchsia-seafoam`. A prova antiga de 82 passos sob o cais vale apenas para o histórico.

Histórico do #408 · **[Fuchsia e Seafoam](../docs/design/fuchsia-seafoam/README.md)** · Gen 1–4 Normal `35d9b1ef` e Hard `909c1832`. Após a costa da 36 do #407, aplicar `gen1-4-fuchsia-seafoam`. Manter as ligações da 34 com a 19 e a 20, as rotas laterais e o cais na coluna 68 do Big Map.

**[Fallarbor e Cinnabar](../docs/design/costa-36/README.md)** · Gen 1–4 Normal `992af719` e Hard `8ede61c4`. Aplicar `gen1-4-costa-36` após o #406. A 114 chega à linha horizontal da 36 por 96.7 ↔ 92.2. Manter o recife em 95.67 e a saída sul para a 115. Em Cinnabar, a passarela é de pedestres e as bordas dos tapetes continuam sob os vasos e a cabeceira.

Histórico do #406 · **[Big Map da 114 e da 36](../docs/design/big-map-114/README.md)** · Gen 1–4 Normal `3c74e122` e Hard `04d7b4e9`. Após o #405, aplicar `gen1-4-big-map-114`. O marcador permanece na curva ao sair da 114 para oeste. As duas saídas de Fallarbor e o projeto do Porymap permanecem iguais.

**[IA A · Canal único e decisões vigentes](../docs/design/canal-unico/README.md)** · Gen 1–4 Normal `35e942b4` e Hard `988971df`. Após [passagem-fallarbor](../mods/hoenn/gen1-4-passagem-fallarbor/README.md) do #401, aplicar [canal-unico](../mods/hoenn/gen1-4-canal-unico/README.md). Preservar o trajeto inferior pela 130 e 90–91, a ligação da 129 com a 128 e a 130, Dive, a entrada da Rota 6 e o limite de Surf nos faróis de Vermilion. O [pedido do autor](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/403#issuecomment-8272109445) mantém o atalho superior da 129 fechado no jogo e fora das duas escalas do Big Map. Antes de integrar o #401, preservar as duas saídas de 96.7 e remontar o segundo par sobre o primeiro.

**[Base do #401 · Fallarbor e Cinnabar](../docs/design/passagem-fallarbor/README.md)** · Gen 1–4 Normal `a8a34ef0` e Hard `b970971a`. Aplicar [passagem-fallarbor](../mods/hoenn/gen1-4-passagem-fallarbor/README.md) após o #404. Preservar as duas saídas da 114, a balsa de Cinnabar e uma fileira de pedras nas divisas da 104, 105 e 115. Ao integrar outra camada, remontar ROMs, BPS e Porymap sobre a base comum e repetir as travessias nos dois sentidos.

**[Apoio A · Residência de Blaine](../docs/design/mansao/README.md)** · Gen 1–4 Normal `2b77dc73` e Hard `3acb4bf0`. Aplicar [gen1-4-mansao](../mods/hoenn/gen1-4-mansao/README.md) após o #400. Manter a família em (14,4), a residência em (19,11) e o Mart em (19,16). Preservar o retorno dos saves, as escadas de 96.112–115 e o corredor do Bill em x22. Preservar a balsa integrada pelo #401.

**[Apoio A · Pesca e evoluções fixas](../docs/design/mordida/README.md)** · Gen 1–4 Normal `5fb94685` e Hard `95235909`. Aplicar [gen1-4-mordida](../mods/hoenn/gen1-4-mordida/README.md) após o #399. Preservar as duas falhas seguidas entre varas e no save. O terceiro lançamento válido garante mordida. A variável `0x404E` fica reservada à pesca. Não reintroduzir o seletor de evolução em Oak ou Birch.

**[IA B · Cinnabar e AREA](../docs/design/inicio-cinnabar/README.md)** · Gen 1–4 Normal `2a49eca6` e Hard `9b38145c`. Após o #398, aplicar [area-385](../mods/hoenn/gen1-4-area-385/README.md) e [inicio-cinnabar](../mods/hoenn/gen1-4-inicio-cinnabar/README.md). Preservar a origem 33, a casa de Cinnabar em (14,4), os dois interiores do grupo 96 e a abreviação de Circuit na seleção de Kanto. Manter os 56 ajustes de AREA e a pista da Route 103. [Partida nova, viagem e 119 registros da triagem](estabilidade-b/inicio-cinnabar/README.md). A entrega cobre estas duas frentes do #385. O próximo lote de pesca precisa partir deste par.

**[Fósseis de Hisui · #398](../docs/design/fosseis-hisui/README.md)** · Gen 1–4 Normal `6a3b4e91` e Hard `fc73ff5f`. Aplicar [gen1-4-fosseis-hisui](../mods/hoenn/gen1-4-fosseis-hisui/README.md) após famílias-385. Preservar os itens 686–689, as quatro restaurações e o filtro de encontros. Aguardar a escolha dos pontos de entrega em Kanto (Mane e Husk) e Hoenn (Barb e Talon).

**[Camada anterior · Famílias · #398](../docs/design/familias-385/README.md)** · Gen 1–4 Normal `a79ab90d` e Hard `ed970ecb`. Aplicar [gen1-4-familias-385](../mods/hoenn/gen1-4-familias-385/README.md) após pedras-385. Preservar o seletor de evoluções, os golpes de Stantler e as exceções de Surf.

**[Histórico · Eevee e Feebas · #396](../docs/design/locais-385/README.md)** · Gen 1–4 Normal `c6689a93` e Hard `27c441ce`. Aplicar [gen1-4-pedras-385](../mods/hoenn/gen1-4-pedras-385/README.md) depois de duplas-galactic. O #398 parte deste par e preserva o #397. [66 cenários e uma compra por edição](evolucoes-a-385/README.md).

**[IA A · Verificações do #394](../docs/design/estabilidade-394/README.md)** · Gen 1–4 Normal `a8d264d8` e Hard `df8927e0` do #387. Sobre `96fc20bf`, manter a descoberta dos testes de habitats sem PYTHONPATH e a escolha de Ice Beam após o último PP de Rock Smash. As duas edições passaram pelo Game Stability local.

**[IA C · Evoluções após combate](../docs/design/experiencia-385/README.md)** · Gen 1–4 Normal `a8d264d8` e Hard `df8927e0`, sem alterações nas ROMs. As [provas](experiencia-c-385/README.md) usam a camada `gen1-4-duplas-galactic`. Rodar `python3 -BS tools/hoenn/test_gen1_4_experiencia_c_385.py`. Manter a exceção de Kadabra no guia da Everstone.

**[IA C · Condições de evolução](../docs/design/condicoes-385/README.md)** · Gen 1–4 Normal `a8d264d8` e Hard `df8927e0`, sem alteração das ROMs. A regressão `python3 -BS tools/hoenn/test_gen1_4_condicoes_385.py` confere as tabelas atuais e as [provas](estabilidade-c/condicoes/README.md) na camada `gen1-4-duplas-galactic`. O roteiro compartilha a gravação do #389.

**[IA C · Evoluções especiais](../docs/design/evolucoes-385/README.md)** · Gen 1–4 Normal `a8d264d8` e Hard `df8927e0`, sem alteração das ROMs. A regressão `python3 -BS tools/hoenn/test_gen1_4_evolucoes_385.py` lê as tabelas atuais e confere as [provas arquivadas](estabilidade-c/evolucoes/README.md) na camada `gen1-4-duplas-galactic`.

**[IA C · Duplas da Galactic](../docs/design/duplas-galactic/README.md)** · Gen 1–4 Normal `a8d264d8` e Hard `df8927e0`. Aplicar a [camada reversível](../mods/hoenn/gen1-4-duplas-galactic/README.md) após vistas-376. Preservar a reserva da mochila até `0x10D8A0` exclusivo. O Game Stability inclui o [teste das duplas](../tools/hoenn/test_gen1_4_duplas_galactic.py).

**[IA A · Entradas de Surf](../docs/design/vistas-376/README.md)** · Gen 1–4 Normal `4fcd2d34` e Hard `ce377ee3`. Após o #380, aplicar [gen1-4-vistas-376](../mods/hoenn/gen1-4-vistas-376/README.md). Preservar as câmeras de Seven Island, as grades de Coast23 e Coast01, os três pares de conexões, o índice espacial do Atlas e o Continue. A entrada norte de cada costa agora chega a (8,0).

**[Apoio à IA A · Continue nas costas ampliadas](../Aqui/apoio-a-retornos-376/README.md)** · #376 após o #381. Normal `4fcd2d34` e Hard `ce377ee3` conferidas no Pages. Preservar a chamada em `0x46E036` e o destino `0x4724A0`. Em cada edição, 22 das 100 posições antigas mudam e as 180 atuais permanecem no lugar.

**[Apoio à IA A · Mergulho, Surf e Torre Miragem](../docs/design/apoio-a-fechamento-376/README.md)** · #385 após #384. Os sete pares verticais passaram na Normal `4fcd2d34` e na Hard `ce377ee3`. As nove pontas têm decisão por coordenada. Preservar a antiga Rota 42 desativada. A IA A mantém a matriz dos 671 IDs e a IA B o monitor. Não somar os testes do contato sul ao total de divisas laterais.

**[Apoio à IA A · 73 mapas com SAVE e Continue](../Aqui/apoio-a-percursos-385/README.md)** · [#385](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/385#issuecomment-8253640117) após o #392 (`3595a86`). Gen 1–4 Normal `a8d264d8` e Hard `df8927e0`. Por edição, 57 sequências, 57 baterias e 242 capturas no mGBA. Os 27 casos inconclusivos e 46 sem par direto complementam os 528 percursos do #388. Com os 58 interiores do #392 (`4151b10d`), são 659 IDs distintos com percurso local. ROMs e Porymap preservados.

**[IA A · Acesso e retorno nos 671 mapas](mapas-385/README.md)** · [Aviso #385](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/385) após #387. Gen 1–4 Normal `a8d264d8` e Hard `df8927e0`. A [matriz](mapas-385/mapas.tsv) preserva as referências históricas e separa os resultados por edição. A casa 17.0 aceita a saída de saves antigos pela Rota 104 e a fachada leva ao porto 76.49. Usar `python3 Aqui/mapas-385/test_consolidar.py` para conferir as provas do par de duplas-galactic. As ROMs e os arquivos do editor permanecem iguais.

**[Apoio à IA A · Cais de Lavender](../docs/design/apoio-a-cameras-376/README.md)** · Gen 1–4 Normal `13d56beb` e Hard `e176aed8`. Após o #375, aplicar [gen1-4-cameras-376](../mods/hoenn/gen1-4-cameras-376/README.md). Preservar as 55 câmeras e a sentinela em `0x46EB18`. Coordenar a próxima montagem no [aviso #376](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/376).

**[IA B · Travessias sem travar](../docs/design/passagem-segura/README.md)** · Gen 1–4 Normal `05937239` e Hard `c801a0ba`. Após o #374, aplicar [gen1-4-passagem-segura](../mods/hoenn/gen1-4-passagem-segura/README.md). Preservar o carregador de campo em `0x46F340` e o ponteiro em `0x477FD0`. Nenhuma mudança de terreno.

**[Costas e florestas](../docs/design/limites-costa/README.md)** · Gen 1–4 Normal `07eac43f` e Hard `38e82ca4`. Após o #359, aplicar [`gen1-4-limites-costa`](../mods/hoenn/gen1-4-limites-costa/README.md). A câmera usa os intervalos [0x46E8C0, 0x46F000) e [0x471A60, 0x472000). Ao alterar as divisas, conferir a vista nos dois sentidos no mGBA.

**[Mata de Dewford](../docs/design/mata-dewford/README.md)** · Gen 1–4 Normal `24ae6799` e Hard `8b219531`. Após o #358, aplicar [`gen1-4-mata-dewford`](../mods/hoenn/gen1-4-mata-dewford/README.md). A camada usa J22 e o espaço entre o filtro de mar e a Sea31. As demais consultas de fundo seguem o filtro anterior.

**IA 1 · [Pesca com um toque](../docs/design/pesca/README.md)** · Gen 1–4 Normal `6924ac68` e Hard `a10adbca`. Após o #354, aplicar [`gen1-4-pesca`](../mods/hoenn/gen1-4-pesca/README.md). Manter 120 quadros para responder e uma única fisgada nas três varas.

**IA 1 · [Menu da Gen 1–4](../docs/design/menu-roms/README.md)** · [aviso #353](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/353). Todas as IAs devem incluir no mesmo PR as duas ROMs atualizadas quando o jogo mudar. Após o #352, os downloads Normal `2c7c4f98` e Hard `d78df0ee` reproduzem o #351. A montagem do menu aplica as verificações de batalhas e zoom aos arquivos de `games/`.

**B2 · [Eventos obrigatórios nos 24 ginásios](../mods/hoenn/gen1-4-eventos-obrigatorios/README.md)** · Gen 1–4 Normal `6884ff30` e Hard `2cd9b0f8`. Aplicar `gen1-4-eventos-obrigatorios` após o #348. Toda pendência no marco atingido fecha as entradas de todas as regiões, inclusive extras e escada do Oak. Preservar as quatro etapas do rival em Circuit Town, Fallarbor, Rune Isle e Lavender Town e as vitórias das baterias antigas. [Provas e limites](../Aqui/eventos-obrigatorios/README.md).

**IA 1 · [Ginásios extras](../mods/hoenn/gen1-4-ginasios/README.md)** · Gen 1–4 Normal `950047e2` e Hard `9d94fc79`. Após o #344, o player aplica `gen1-4-ginasios`. Os oito bancos exclusivos ocupam `0x122C000–0x125BFFF`. [Galeria e provas](../docs/design/ginasios-unicos/README.md).

**[Circuit Town · B2](../mods/hoenn/gen1-4-circuit-atlas/README.md)** · Normal `8966ac5b` e Hard `83c2607f`. Depois da B1 do #340, aplicar `gen1-4-circuit-atlas`. O ZIP só muda os três arquivos gráficos do Atlas. Preservar o ponto 1224, a divisão x=42/43 e as reservas em `0x4E5E28` e `0x4EC280`.

**[Circuit Town · B1 da IA 5](../mods/hoenn/gen1-4-circuit-town/README.md)** · Gen 1–4 Normal `7ae505bd` e Hard `5da8130f`. Aplicar `gen1-4-circuit-town` após `gen1-4-nomes-sevii`. Manter J516, o terminal em (45,4), a passagem em x=60 e o banco compartilhado de Cerulean. A B2 mantém a identificação da vila no Atlas e nas viagens.

**21/12 · L2 · [Curva de Cinnabar](../mods/hoenn/gen1-4-curva-cinnabar/README.md)** · Após o #334, Normal `b7f3af2b` e Hard `de14c088`. Duas pedras a menos acima do ginásio. Manter a diagonal e o Continue em 0x154BC00.

**[Ever Grande e Rotas 127 e 128](../docs/design/ever-grande/README.md)** · Gen 1–4 Normal `17742227` e Hard `fb89cd60`. O Poké Mart fica à direita do ginásio, entre a residência e o Centro. A escada interna da residência dá acesso à segunda família. No mar, uma fileira de pedras marca a saída do canal. Use o Continue do jogo ao atualizar.

**21/12 · L2 · [Dewford e Cinnabar](../mods/hoenn/gen1-4-praia-dewford/README.md)** · Gen 1–4 Normal `2865acfd` e Hard `3f151d32`. Depois do #329, aplicar a camada de praia. Reservar 0x154B800 e a tabela em 0x154B900 dentro da faixa de Continue do #329. O atributo de 0x2E6 é compartilhado por três bancos, com uso exclusivo em J511.

**21/12 · L2 · [Passagens atrás de telhados, copas e toldo](../mods/hoenn/gen1-4-telhados/README.md)** · Gen 1–4 Normal `2456aac5` e Hard `9a51778a`. Aplicar após `gen1-4-moradias` (#326). Preservar o ponteiro em 0x51EE28, as duas tabelas de Continue e a reserva 0x154B000–0x154BFFF. [Passagens no mGBA](../Aqui/provas-ia2-gen1-4/telhados/README.md) · [Inventário e 44 revanches](../Aqui/l2-moradias/README.md).

**[IA 5 · Parte 2 do #324](../docs/design/detector-portos/README.md)** · O detector de portos e divisas é uma ferramenta local. Não requer camada de montagem. A base do #325 mantém a Normal `41fb9713`, a Hard `2c00bbce` e o ZIP do Porymap.

**[Six Island e Water Path](../docs/design/water-path-original/README.md)** · Gen 1–4 Normal `41fb9713` e Hard `2c00bbce`. A ligação de Surf com a Rota 72 já aparece no Big Map em 1× e 2×. O cais, a trilha e as encostas voltaram à forma anterior ao #317. Depois do #320, reservar `0x47AA00–0x47ABFF` para o Continue. [Montagem](../mods/hoenn/gen1-4-water-path-original/README.md).

**[Água da Ilha 5 na entrada da Rota 69](../docs/design/agua-ilha5/README.md)** · Gen 1–4 Normal `a678d4f2` e Hard `0a861fca`. A água mantém a mesma cor ao passar pelo barco.

**[Porto da Ilha 5 e Five Isle Meadow](../docs/design/porto-ilha5/README.md)** · Gen 1–4 Normal `f53e6175` e Hard `4d101b5d`. O porto permanece inteiro na divisa e a passagem de Surf ao sul está aberta.

**[Ilha 5 e ponte de Vermilion](../docs/design/ilha5/README.md)** · Gen 1–4 Normal `9ae76951` e Hard `10a5cb3a`. As pedras seguem o contorno em uma fileira e os barcos permanecem visíveis na travessia.

**[Portos e rival por insígnias](../docs/design/acabamento-portos/README.md)** · Gen 1–4 Normal `490ac6d5` e Hard `2fb787fb`. O rival aparece sozinho em Vermilion, Slateport, One Island e Lavender Port com 6, 10, 14 e 17 insígnias, respectivamente. A balsa só transporta o jogador. A entrada de Sevault Canyon recebeu uma encosta contínua, o recife fechado e a treinadora em terra. Foram corrigidas 13 paredes de casas de barco. IA 6 sobre #318. A saída de Six para a Rota 72 em J638 e J654 mantém a barreira oeste do #313. O embarque continua ao lado do piso do cais. [Montagem](../mods/hoenn/gen1-4-acabamento-portos/README.md) · [Provas](ia6-kanto/acabamento-portos/README.md)

**[Gen 1–4 · Diálogos em inglês](../mods/hoenn/gen1-4-dialogos-ingles/README.md)** · Normal `8bc99789` e Hard `4a9bb72d`. Aplicar gen1-4-dialogos-ingles após gen1-4-divisas-mar. Os textos ocupam os endereços anteriores e o projeto Porymap permanece igual.

**20/12 · IA 1 · [Divisas de Surf e Ilha 5](../mods/hoenn/gen1-4-divisas-mar/README.md)** · Após o #315, Normal `be328801` e Hard `bdc8e24e`. Preservar as bordas de J650 e J651 e a leitura em `0x151786` com a tabela em `0x479B00`.

**20/12 · IA 2 · [Poké Mart de Pallet](../mods/hoenn/gen1-4-mart-pallet/README.md)** · Gen 1–4 Normal `d7a7ff23` e Hard `02f14c70`. Sobre o #314. A camada `gen1-4-mart-pallet` acrescenta 96.13, usa a faixa `0x524300–0x5243FF` e amplia a tabela de Continue de `0x520000`. Manter o índice 3 do porto em 37.0.

**20/12 · IA 1 · [Travessia de Celadon e cais de Vermilion](../mods/hoenn/gen1-4-trava-celadon/README.md)** · Após o #313, Normal `31534331` e Hard `6c2a669d`. Preservar o adaptador de J1836 e J487 em `0x51AAA0` e as duas fileiras de acabamento em J486, x=21–25, y=38–39.

**20/12 · IA 1 · [Portos e encostas de Sevii](../mods/hoenn/gen1-4-ilha1/README.md)** · Após o #312, Normal `e13b3d00` e Hard `daa9ed1a`. Manter a projeção de Kindle Road sobre Treasure Beach, a saída para a Rota 66 em x=9–14 e a barreira de Water Path em y=89. Icefall Cave não tem acesso pelo norte.

**[Four Island e mais 15 passagens de Surf](../Aqui/ia5-camaras-e-treino/saidas-surf/README.md)** · Gen 1–4 Normal `f86a3ed4` e Hard `d8f9f4db`. Desça entre o iate e o barco menor para entrar na Rota 66. Após o #311, reservar as faixas de 0x51A400 até antes de 0x51B000, de 0x51E200 até antes de 0x51EB00 e de 0x520000 até antes de 0x522000. [Montagem](../mods/hoenn/gen1-4-saidas-surf/README.md)

**[Rota 97 · Encostas e mata menor](../docs/design/encostas-mata/README.md)** · IA 2 · Aplicar `gen1-4-encostas-mata` depois de `gen1-4-margens-naturais` (#310). Normal `d6485cb9` e Hard `be657b92`. Preservar a arte compartilhada em `[0x153C000,0x153F000)`, os blocos `0x22B–0x23F` e o Continue em `0x51EF00`. [Montagem](../mods/hoenn/gen1-4-encostas-mata/README.md) · [Provas no mGBA](provas-ia2-gen1-4/encostas-mata/README.md)

**[Rota 97 · Margens do canal](../docs/design/margens-naturais/README.md)** · IA 4 · Aplicar após a camada gen1-4-saida-104. Normal `bc8f610f` e Hard `dd165300`. J1837 tem 90 mudanças em terreno bloqueado e três de contorno na água. As colisões e o comportamento de Surf foram preservados. A câmera do Continue inclui a diagonal nordeste da Rota 18. A travessia reaproveita os gráficos primários comuns e mantém a troca das paletas e do banco secundário. [Montagem](../mods/hoenn/gen1-4-margens-naturais/README.md)

**IA 3 · [Rota 104 e Rota 38](provas-gen1-4/ia3/saida-104/README.md) · [Rota 97 e Vermilion](provas-gen1-4/ia3/recifes-vermilion/README.md)** · Sobre o #307, aplicar [gen1-4-saida-104](../mods/hoenn/gen1-4-saida-104/README.md) após `gen1-4-ciclismo`. Normal `dd6fbadf` e Hard `28f81109`. Preservar a ligação J20 ↔ J1514, o contorno de J1837 e o limite de J486 em y=33. O Atlas mantém o traçado existente.

**IA 2 · [Rota 97, família e ciclistas](provas-ia2-gen1-4/ciclismo/README.md)** · Sobre o #306, aplicar [gen1-4-ciclismo](../mods/hoenn/gen1-4-ciclismo/README.md). Normal `e04c432f` e Hard `9144a794`. Preservar 96.12, as duas saídas ao norte da Rota 18, o acesso ao balcão de Cerulean, as variáveis `0x409D` e `0x40A1` e a entrega em casa. Reexportar o ZIP e as duas ROMs juntas.

**IA 4 · [Surf de Six Island e Hoenn](../mods/hoenn/gen1-4-surf-122-sevii/README.md)** · Depois do #305, aplicar `gen1-4-surf-122-sevii`. Normal `800ee7cd` e Hard `9ad47235`. O player lê o novo Atlas da mesma etapa. Incluir o ZIP do Porymap `e2228e13` junto com o par.

**IA 5 · [Rotas 26 a 96](ia5-camaras-e-treino/rotas-surf/README.md)** · Após o #304, aplicar [gen1-4-rotas-surf](../mods/hoenn/gen1-4-rotas-surf/README.md). Normal `e2740758` e Hard `49f3a8df`. Preservar a chamada em `0x1A6FAE`, a faixa de `0x523200` até antes de `0x524400` e os nomes do Atlas em `0x4E24C8`.

**IA 5 · [Encosta de Two Island](ia5-camaras-e-treino/encosta/README.md)** · Após o #303, aplicar [gen1-4-encosta](../mods/hoenn/gen1-4-encosta/README.md). Normal `300f1f72` e Hard `a8ca1376`. Preservar a borda de J633, a curva de J641 e o intervalo de ROM de `0x522000` até antes de `0x523200`.

**IA 6 · [Praias das ilhotas](ia6-kanto/ilhotas/README.md)** · Após o #302, aplicar [gen1-4-praias-ilhotas](../mods/hoenn/gen1-4-praias-ilhotas/README.md). Preservar o Continue em 0x478180 e a tabela em 0x478580 até antes de 0x47B000. Normal `32bb13fd` e Hard `716557e1`.

**[Gen 1–4 · Grama nas ilhotas](../mods/hoenn/gen1-4-ilhotas/README.md)** · Em 13 ilhotas do Atlas, os encontros terrestres passaram da areia para a grama alta. Após o #301, Normal `b0798804` e Hard `c3c48f57`.

**19/12 · IA 1 · [Nadador de Sea 31](../mods/hoenn/gen1-4-nadador/README.md)** · Após o #300, Normal `beb939fb` e Hard `7ea78ebd`. Em 90.66, preservar o evento 1 em (5,9), o acesso pela direita em x=6, y=10–16 e a migração de saves em `0x478080`. O Continue mantém o jogador na posição salva.

**19/12 · IA 1 · [Saída sul de Three Isle Port](../mods/hoenn/gen1-4-sea31/README.md)** · Após o #299, Normal `27807410` e Hard `f9b66197`. Manter as conexões recíprocas 37.49 ↔ 90.66, as grades J643 e J1182, a faixa navegável no Atlas e o código em `[0x477F00, 0x478080)`. A travessia reutiliza os gráficos primários para evitar o acúmulo de 20 KiB por passagem.

**19/12 · IA 1 · [Contorno de Surf](../mods/hoenn/gen1-4-mar-aberto/README.md)** · Após Lavender e a Rota 12 do #298, Normal `4328ef3b` e Hard `e787bce8`. O Porymap e o mGBA conferiram 11.503 blocos em 437 mapas, incluindo o estaleiro. Preservar o canal de Petalburg, a borda da câmera em `0x477C00` e a tabela de Continue em `0x50C400`.

**IA 6 · [Lavender e Rota 12](ia6-kanto/costa-lavender/README.md)** · Após o Atlas de Petalburg, aplicar [gen1-4-costa-lavender](../mods/hoenn/gen1-4-costa-lavender/README.md). Normal `2c428062` e Hard `230042a4`. Preservar a chamada em `0x15178A`, o filtro em `0x1FE37B4` e a área de `0x50C200` até antes de `0x50C400`.

**19/12 · IA 5 · [Atlas e acesso norte a Petalburg Coast](ia5-camaras-e-treino/atlas-petalburg/README.md)** · Depois do #295, aplicar [gen1-4-atlas-petalburg](../mods/hoenn/gen1-4-atlas-petalburg/README.md). Normal `caf547ce` e Hard `9c46c5d1`. Preservar J1514, J1537 e J1549, o código de `0x4EAE00` até antes de `0x4EB000` e as duas escalas do Atlas. O player usa a imagem desta etapa.

**19/12 · IA 5 · [Museu de Fallarbor, Norman e Wally](ia5-camaras-e-treino/wally/README.md)** · Após o #294, aplicar [gen1-4-wally](../mods/hoenn/gen1-4-wally/README.md). Normal `aa9d0658` e Hard `8add2c81`. Preservar 96.11 (J871), a flag 0x1054, as equipes 1768 e 1761 e as seis grades do ZIP.

**19/12 · IA 1 · [Fire Emerald e entrega em casa](../mods/hoenn/gen1-4-fire-emerald/README.md).** Após o #293, Normal `8b368c49` e Hard `20790b3a`. O pai entrega a Good Rod em 30 casas, inclusive Pallet. Em Littleroot, a mãe entrega. Preservar os scripts de origem a partir de `0x472600` e o título em `0x472800`. SELECT sozinho mantém a tela de abertura.

**19/12 · IA 1 · [Repelentes](../mods/hoenn/gen1-4-repel/README.md).** Após os encontros do #291, aplicar a etapa de lojas e renovação. Normal `ed7311ca` e Hard `1654d7eb` usam a variável `0x40DF` e a área de ROM de `0x472000` até antes de `0x472600`. Manter as compras sem insígnias e o Continue com Super Repel ativo.

**18/12 · IA 1 · [Encontros por rota e porcentagens](../mods/hoenn/gen1-4-encontros/README.md).** Após o #290, aplique [praias e cais](../mods/hoenn/gen1-4-praias/README.md) e depois os encontros. Normal `55924f35` e Hard `1e87c087` usam a mesma distribuição. Preserve a retomada do cais e as [provas de Surf e divisas](alerta-visual-234/ia1/praias/README.md).

**18/12 · IA 5 · [Atlas e caminhos](ia5-camaras-e-treino/sem-bases/README.md).** Após o #289, aplicar [gen1-4-sem-bases](../mods/hoenn/gen1-4-sem-bases/README.md) e [gen1-4-sem-ledges](../mods/hoenn/gen1-4-sem-ledges/README.md). Distribuir Normal `f3eb25f7` e Hard `0f80dc79`. Preservar o código em `0x4E6F50…0x4E6FFF` e os buffers em `0x0203BF00…0x0203C717` e `0x0203C800…0x0203F91F`.

**18/12 · Integração de Pallet.** Aplicar [gen1-4-pallet-lago](../mods/hoenn/gen1-4-pallet-lago/README.md) depois de gen1-4-abertura. Entradas e80fa79c e 87bb3403, saídas 43549e60 e bd1c6f7a. A rotina do #284 foi recompilada na mesma reserva, com os registros da J481. [Provas](ia6-kanto/pallet-lago/README.md).

**18/12 · IA 1 · [Abertura da Gen 1–4](alerta-visual-234/ia1/abertura/README.md).** Após o #287, aplicar a [montagem](../mods/hoenn/gen1-4-abertura/README.md) da Normal `e80fa79c` e da Hard `87bb3403`. A resposta ao professor filtra o menu do caminhão. As 24 partidas e os oito testes nos laboratórios cobrem os ajustes do aviso #285. A escolha de cidade e o caso 16 seguem separados.

**IA 5 · [Mata de Celadon](../mods/hoenn/gen1-4-mata-celadon/README.md).** A etapa `gen1-4-mata-celadon` segue o #286. Normal `dbb04e9f`, Hard `097da55f`, ZIP `5de058f4` preservado. A consulta da câmera em `0x15178A` vem logo depois da correção da Rota 114.

**IA 5 · [Celadon após o #284](../mods/hoenn/gen1-4-patio-celadon/README.md).** Aplique `gen1-4-patio-celadon` depois de `gen1-4-margens`. Normal `3c69e936`, Hard `52b6b5e3` e ZIP `5de058f4`. Preserve os quatro metatiles locais de J1836 e a cadeia de Continue do #284.

**18/12 · Integração após o #283.** Aplicar [gen1-4-margens](../mods/hoenn/gen1-4-margens/README.md) depois de gen1-4-atlas-oeste. Entrada 63fd8093 / 295f0788, saída cb4dae97 / 77a44a3f. Se a base mudar, remontar o par e conferir o ZIP antes do merge. [Provas das duas edições](ia6-kanto/margens/README.md).

**18/12 · IA 1 · [Atlas do oeste](../mods/hoenn/gen1-4-atlas-oeste/README.md).** Normal `63fd8093` e Hard `295f0788` usam os dois fundos e a posição do jogador após a integração do porto de Celadon (#282). Na montagem, preservar o trecho `0x46E000…0x46E8BF` e as chamadas da foz e do porto de Celadon. Usar as [provas arquivadas](alerta-visual-234/ia1/atlas-oeste/README.md) dos percursos, portos e Sete Ilhas.

**[Aviso permanente #272](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/272)** · Quando uma entrega depender de outra IA, complete a parte necessária e continue a sua tarefa. Antes de integrar, confira se os PRs relacionados preservam o trabalho de ambas as frentes.

**17/12 · IA 4 · [Consulta das insígnias](provas-gen1-4/ia4/guia-insignias/README.md).** Após as páginas do #266, aplicar [o guia](../mods/hoenn/gen1-4-guia-insignias/README.md). O par Normal `78a573e4` e Hard `0e728a35` coincide com o resultado do [teste local do navegador](../mods/hoenn/versions-validation/browser-gen1-4-atlas-campaign/browser-versions.json). Conferir a publicação depois do merge.

**17/12 · IA 2 · [Seletor de edição no Pages](provas-ia2-gen1-4/publicacao-268/README.md).** A câmera e o cartão chegaram aos downloads Normal `b0607e50` e Hard `148f29e7`. O teste de recuperação do player exige que a lista possa ser carregada de novo sem iniciar o jogo padrão. O seletor preservou os hashes dessa etapa.

**17/12 · Até o #266.** Foz do #264 → câmera do #265 → páginas do cartão do #266. O [teste da IA 2](provas-gen1-4/ia4/paginas-estojo/README.md) abre o cartão em 96.8 (2,30) com o par integrado, sem sair do local editado. O par final é Normal `b0607e50` e Hard `148f29e7`. As capturas do cartão anterior continuam relacionadas à montagem sem a câmera.

**17/12 · IA 4 · [Porymap 6.3.1](../tools/porymap/README.md).** O editor de mapas está padronizado para as seis IAs. O kit verifica a origem nas duas edições e lista as diferenças da grade para a montagem. A instalação não muda o player nem os hashes da Gen 1–4.

**[Aviso permanente #278 · IAs 1 a 6](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/278)** · Use o [projeto dos 2.050 mapas](../Porymap/README.md). Toda edição no Porymap exige, no mesmo PR, o ZIP atualizado, Normal e Hard `.gba` em `roms/`, montagem e provas. Confira o par com `python3 tools/porymap/migrar.py conferir`.

**17/12 · [IA 4 · Conferência do cartão publicado](provas-gen1-4/ia4/paginas-estojo/README.md#recompensas-dos-oito-líderes-extras).** Em `faecea6f`, [Jogar e Baixar](provas-gen1-4/ia4/paginas-estojo/pages-266.json) coincidem com Normal `b0607e50` e Hard `148f29e7`. A prova das recompensas usa os arquivos do #235. Somente testes e documentação mudaram.

17/12 · [IA 3 · Leitura da água à esquerda da saída sul](provas-gen1-4/ia3/rota114/divisas/README.md). Aplicar a [câmera](../mods/hoenn/gen1-4-camera-114/README.md) após a foz do #264. O par de entrada `cf732c4d` e `73610dd5` gera Normal `e9588068` e Hard `50f35691`. O player local deve montar os mesmos bytes. Para obter os arquivos históricos, desfazer primeiro a câmera e depois a foz. O cartão, o GPS e o Continue mantêm suas posições.

17/12 · [IA 3 · Cinnabar no par do #268](provas-gen1-4/ia3/cinnabar-268/README.md). Normal `b0607e50` e Hard `148f29e7` passaram nos dois níveis. As cinco edições abriram no site público e o par baixado coincidiu com `roms/`. O [#269 da IA 2](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/pull/269) trata da publicação.

17/12 · [Caso 10 · Conferência do #264](provas-gen1-4/ia3/rota114/braco/README.md). O Pages publicou Normal `cf732c4d` e Hard `73610dd5`. O #265 verifica as quatro saídas pelo recife 92.69 e guarda o braço de 92.74 como ensaio separado. As duas soluções usam o mapa 96.7 e a entrada do Continue em `0x4F3900`. Não empilhar os patches nem trocar os saves de teste.

## Foz da Rota 114 · Após o #263

[Montagem atual](../mods/hoenn/gen1-4-foz/README.md) sobre o #263 · Normal `cf732c4d` e Hard `73610dd5`. O player aplica o BPS da foz por último. As tabelas e os intervalos estão no manifesto. Usar as [provas da edição atual](provas-ia2-gen1-4/foz/README.md). Conservar os dois pilotos abaixo como histórico. Os dois downloads e o Atlas Gen 1–4 foram comparados no commit do merge.

## Etapa seguinte à câmera do #265 · IA 4 · Páginas do estojo

A ordem descrita acima vale para o #264. Na versão atual, [aplicar o indicador de página](../mods/hoenn/gen1-4-paginas-estojo/README.md) depois da foz e da correção de câmera do #265. Conferir [Normal `b0607e50` e Hard `148f29e7`](../roms/SHA256SUMS) após a publicação. A [lista de etapas](../tools/hoenn/gen1_4_downloads.py) orienta a montagem do player e a recuperação das bases de teste em ordem inversa. [Prova das três páginas](provas-gen1-4/ia4/paginas-estojo/README.md).

## Histórico de avaliação

**17/12 · IA 4 · [Caso 14, desníveis e eventos](provas-gen1-4/ia4/desniveis/retornos/README.md).** A busca reproduz a mesma tabela nas duas edições de `b354b168`. O teste confere os andares com a base do #256 e separa a passagem por Maxie em 24.91. Diagnóstico sem alteração na montagem ou no player. Mantidos [Normal `b0607e50` e Hard `148f29e7`](../roms/SHA256SUMS).

**17/12 · IA 2 · [Caso 14, origem dos desníveis](provas-ia2-gen1-4/retornos-258/origem-264/README.md).** Nos 22 mapas sinalizados, os 571 blocos de salto mantêm direção e posição. Os 42 pares já tinham o mesmo sentido único local na base original. A análise de grade não decide a volta por outros andares ou por eventos. Preservar os atalhos até comprovar um bloqueio no trecho editado. As provas deste lote usam o par do #264 e não modificam o player ou as ROMs.

## IA 4 · Cartão do treinador após o #257

Aplicar o [ajuste do estojo](../mods/hoenn/gen1-4-estojo/README.md) depois de Cinnabar. Versões de entrada da foz · [Normal `e7c3529b` e Hard `44e00b19`](../mods/hoenn/gen1-4-estojo/manifest.json). [Provas com as 24 insígnias](provas-gen1-4/ia4/estojo-alinhado/README.md). Os pilotos do rio usam as bases arquivadas do #257. Para recuperar essas bases, use `rom_at_layer` com a etapa `gen1-4-recuo`.

**[Caso 10 após o #259](provas-ia2-gen1-4/piloto-rio-114/FAIXA.md).** Manter o piloto fora das ROMs. A malha não cobre a faixa editada e 189 das 192 casas ficam fora do índice de 95.67. A simulação dos campos de largura não autoriza gravá-los. Reaproveitar os registros anteriores dos lugares concluídos sem revisitá-los.

## IA 3 · Duas alternativas de ligação na Rota 114

O [piloto da foz](provas-gen1-4/ia3/rota114/piloto/README.md) e o [ensaio do #259](provas-ia2-gen1-4/piloto-rio-114/README.md) usam 0x4F3900. Não empilhar as rotinas nem publicar as cópias. A foz usa 0x4F3B00 para o recife fora da grade. O [Pages](provas-gen1-4/ia3/rota114/piloto/pages.json) abriu as cinco edições, com Gen 1–4 Normal `29009035` e Hard `10b0f95a`. Mesmos downloads do #257. Os próximos controles da IA 3 se limitam ao trecho editado.

## IA 2 · Distribuição após o #258 e piloto da Rota 114

[Publicação conferida](provas-ia2-gen1-4/piloto-rio-114/pages.json) em `65f27c46`. As duas ROMs do site, o Atlas, o manifesto e o player coincidiram com a cópia local. O [piloto do caso 10](provas-ia2-gen1-4/piloto-rio-114/README.md) parte desse mesmo par e só grava cópias temporárias. Manter a distribuição do #257. A integração futura precisa homologar a faixa de memória, atualizar o índice espacial e repetir as provas dos saves anteriores.

## IA 2 · Cinnabar após Lavender Norte, base #256

Aplicar [recuo](../mods/hoenn/gen1-4-recuo/README.md) ao par do #256. As [baterias e regressões](provas-ia2-gen1-4/recuo/README.md) pertencem à etapa anterior [Normal `29009035` e Hard `10b0f95a`](../mods/hoenn/gen1-4-recuo/manifest.json). O BL em `0x151292` chama `0x4F3700` → `0x4F3600` → `0x4E7800`. A tabela de 304 entradas termina antes de `0x4F2FB2`. O desenho dos limites em `0x151988` chama `0x4F3500` e só muda a vista da Rota 104. A v13 permanece. Conferir no Pages após o merge.

## IA 4 · Lavender após Fallarbor, base #255

Aplicar [Lavender Norte](../mods/hoenn/gen1-4-lavender-norte/README.md) antes do recuo. O [par intermediário](../mods/hoenn/gen1-4-lavender-norte/manifest.json) é Normal `a8fa108f` e Hard `5ce7c5d7`. O BL de `0x151292` passa por `0x4F3600` antes de `0x4E7800`. Reservar até antes de `0x4F3700`. Manter a geometria v13 e repetir os [saves de pé e em Surf](provas-gen1-4/ia4/lavender-norte/README.md) em 76.17 e 90.2. A confirmação do Pages depende da publicação da main.

## IA 4 · Revisão dos trechos editados

[Conferência dos PRs #256 e #257](provas-gen1-4/ia4/README.md) na Normal e na Hard. Os PRs #258 e #259 mantiveram os mesmos binários do #257. Para a IA 4, comparar cada nova mudança com a versão anterior e limitar a revisão às áreas editadas. Manter os [percursos do #258](provas-gen1-4/ia4/desniveis/README.md) associados às versões testadas.

## IA 2 · Costa após o #253

Aplicar [costa](../mods/hoenn/gen1-4-costa-234/README.md) depois de Nicolas e seguir com [Fallarbor](../mods/hoenn/gen1-4-fallarbor/README.md). O [par intermediário](../mods/hoenn/gen1-4-fallarbor/manifest.json) tem Normal `710ca620` e Hard `7078c669`. A tabela em `0x4F2000` termina antes de `0x4F2F62`. A [grade de Fallarbor](provas-ia2-gen1-4/fallarbor-234/README.md) ocupa `0x4F3000` até antes de `0x4F3460`. Preservar essa faixa, a versão 13 e os dois níveis do cais. [Verificações antes do primeiro passo](provas-ia2-gen1-4/costa-234/README.md).

## IA 6 · Caso 16 após o #250

Aplicar [Torre e Four Island](../mods/hoenn/gen1-4-rival-torre/README.md) sobre o #248, depois da instalação de Pallet. Reservar a faixa de scripts de `0x4EF800` até antes de `0x4F0000`. A sequência do Continue em `0x4F2000` permanece intacta. O [ensaio de campo](ia6-kanto/torre-four/README.md) cobre baterias anteriores, a saída da batalha e três entradas na ilha. Repetir o #238 nas fases seguintes. O player local conferiu Normal `3d5a09b8` e Hard `7be677db`. Após o merge comparar os downloads públicos com [SHA256SUMS](../roms/SHA256SUMS).

## IA 5 · Equipe de Nicolas após o #252

Aplicar [Nicolas](../mods/hoenn/gen1-4-nicolas/README.md) depois dos eventos da Torre e de Four Island. O ponteiro de treinadores em `0x873DC` chama 56 bytes a partir de `0x4E7604` e volta ao seletor do #230. A montagem local do Pages preservou o Atlas e entregou Normal `669a6326` e Hard `699ee8e2`. Após a publicação, comparar os dois downloads com [SHA256SUMS](../roms/SHA256SUMS). [Provas no mGBA](ia5-camaras-e-treino/golpes/nicolas/README.md)

## IA 5 · Encontros e publicação do #248

[Os downloads do Pages coincidem com o par de c718491d](ia5-camaras-e-treino/habitats-234/COSTA-248.md). A IA 5 conferiu os 12 saves e os pontos de Pallet, Rota 115 e Water Path. Executar `python3 -BS Aqui/ia5-camaras-e-treino/habitats-234/regressao.py` ao mudar o par. O resultado de campo fica vinculado aos hashes do #248. A revisão das cinco margens continua com as frentes do #234.

## IA 4 · Caso 11 após o #245

A [etapa dos ginásios](../mods/hoenn/gen1-4-plantas/README.md) recebe o par da Silph e gera Normal `661b62ff` e Hard `fcd3dd70`. A IA 1 conferiu as [provas do #235](provas-gen1-4/ia4/plantas-235/README.md) e reconstruiu esse par localmente. O [teste no par publicado após o #248](alerta-visual-234/ia1/pos-248/README.md) confirmou as oito plantas e 18 migrações de saves do #245. A revisão da rua de Fallarbor segue com a IA 2.

**Bloqueio de revisão · [#234, 16 casos](alerta-visual-234/README.md).** Exigir a identificação dos casos tocados, controle negativo, par montado e revisado no mGBA e provas dos dois sentidos. Incluir o retorno após Continue, os consumidores de bancos compartilhados, a nova ligação da Rota 114, a comparação das oito plantas, os três estados da Silph e o rival em um só local por etapa. A galeria mostra a base defeituosa. Recusar o fechamento de pendências sem antes/depois no par integrado.

## IA 2 · Exterior e retomadas sobre o #247

Usar [a etapa de Pallet](../mods/hoenn/gen1-4-pallet-rota115/README.md) depois dos ginásios. O Continue passa por `0x4EE400`, `0x4F2000` e `0x4E9F80` nessa ordem. O ponteiro em `0x4EE428` preserva a entrada usada pelo #247. Preservar a cadeia e a v13. Os [24 saves do #246](provas-ia2-gen1-4/alerta-234/README.md) voltaram no modo correto. A cópia local do player entregou Normal `1ee277ca` e Hard `68ce77be`. Após o #250, a IA 1 [confirmou os dois downloads e o Atlas `b906f347`](alerta-visual-234/ia1/pos-248/publicacao-250.json). Os 36 saves da IA 3 passaram no primeiro Continue, no segundo e na volta. A triagem de margens ainda aponta cinco trechos.

## IA 6 · Caso 15 sobre o #233

A [etapa da Silph](../mods/hoenn/gen1-4-ocupacao-silph/README.md) recebe o par lunar preservado pelo #244. [Provas no mGBA](ia6-kanto/ocupacao-silph/README.md) em três fases, incluindo derrota e retorno, Cartão, rival, saves antigos e aliança em Hoenn. Player local comparado com os dois downloads e com o Atlas v13 preservado. A IA 1 [conferiu o Pages do #245](alerta-visual-234/ia1/v13/publicacao-245.json). A Normal `a4403100`, a Hard `834bf3cb` e o Atlas `b906f347` coincidiram com os arquivos locais. A [repetição de 24 partidas em Water Path](alerta-visual-234/ia1/v13/DESEMBARQUE.md) manteve os resultados do #233. A IA 2 mantém a conferência visual da rua. Water Path e Rota 115 continuam na lista da [auditoria v13](alerta-visual-234/ia1/v13/README.md).

## IA 3 · Caso 10 no #253

[Percursos e teste para a candidata](provas-gen1-4/ia3/rota114/README.md). Normal `669a6326` e Hard `699ee8e2` mantêm duas águas separadas. O teste histórico passa. O percurso oeste do rio falha em quatro de quatro partidas. A candidata c3bd0be9 do #254 preserva os 24 saves e os percursos no mar e mantém o bloqueio. Cobrar a travessia desde a Rota 114, os dois destinos, as duas voltas e o GPS nos dois zooms. A IA 2 mantém os exteriores e a IA 5 revisa encontros após a integração.

## IA 3 · Regressões de costa no par do #245

Normal `a4403100`, Hard `834bf3cb` e Atlas `b906f347` conferidos na montagem local do Pages. O #246 mantém esses arquivos. Preservar as duas alturas de [Pallet e Cinnabar](provas-gen1-4/ia3/portos-234/README.md) e a porta do estaleiro de Lavender. [Water Path](provas-gen1-4/ia3/water-path/README.md) exige a recuperação dos 14 saves inconsistentes e a preservação dos 22 controles. O teste histórico dos portos recompõe o #243 mesmo depois da integração lunar e da Silph. A validação da versão distribuída continua independente.

Candidata #248 da IA 2 (f03b986e) · 36 de 36 retomadas e percursos com Surf passaram em Water Path. Em Pallet, personagem visível em (18,25) e ida, SAVE e volta em (13,27). A IA 5 repetiu as 36 retomadas no par com os ginásios. [Provas independentes da IA 3](provas-gen1-4/ia3/candidata-248/README.md).

As mudanças da IA 3 em documentos e na montagem são compatíveis individualmente com o #247 (621e99b6) e o #248 (f03b986e). As primeiras versões partiam da mesma saída da Silph. Agora a etapa de campo usa o resultado dos ginásios. A [comparação nas duas ordens](provas-ia2-gen1-4/alerta-234/compatibilidade-247.json) coincide com os arquivos finais.

## #233 · Moon-Dream sobre o #243

A [montagem da IA 3](../mods/hoenn/gen1-4-lavender-lunar/README.md) recebe o par com a chamada por balsa e incorpora a ligação entre Lavender, 90.0 e a praia 96.6, com entrada para 83.5. O acesso de 92.36 leva a 98.44. A [prova no mGBA](provas-gen1-4/ia3/campanha-lunar/README.md) inclui o retorno ao porto, a migração v12–v13, as portas e a AREA. O ensaio de integração da IA 1 continua usando o registro nativo da água no piloto. A campanha usa a geometria definitiva da IA 3.

No [Pages do #233](alerta-visual-234/ia1/v13/publicacao.json), a Normal `599fed98`, a Hard `c2e5536f` e o [Atlas v13](../mods/hoenn/gen1-4-lavender-lunar/mapa.png) `b906f347` coincidiram com a saída local. A IA 1 conferiu 70 migrações, oito saves dos portos e 34 dos NPCs. A [regressão do #234](alerta-visual-234/ia1/v13/README.md) mantém o bloqueio das margens e registra duas saídas a pé no mar em Water Path e outra pedra cortada na Rota 115.

## IA 6 · Portos sobre o #240

[Montagem após o gráfico 0x117](../mods/hoenn/gen1-4-chamada-portos/README.md) e [provas](ia6-kanto/chamada-portos/README.md). O #243 preservou a v12 e o gráfico do #240. Normal `efda855c` e Hard `672aa61a` são as entradas da etapa lunar. Não liberar a Silph nem as demais cenas de rival com este resultado.

## IA 1 · Caso 13 do #234 sobre o #239

O [par do #230](integracao-ia1-pos-228/provas/publicacao-230.json) continuou intacto após o #237 e o #239. A [montagem seguinte](../mods/hoenn/gen1-4-npc-117/README.md) corrige a ordem dos blocos compartilhados por 17 personagens. Normal `30315563` e Hard `1e27b76e` coincidem com Jogar e Baixar localmente. [Comparação, 12 mapas e retomadas dos saves do #230](alerta-visual-234/ia1/README.md). [Pages do #240 conferido, com as provas de ginásios e Saffron](alerta-visual-234/ia1/pos-240/README.md). Manter o bloqueio de Lavender e os outros casos do #234.

## IA 1 · Publicações do #232 e do #230

Baixei os dois GBAs e o Atlas de cada publicação. A combinação das curvas e dos golpes deu a mesma saída nas duas ordens. O #230 manteve os 48 saves e os resultados das equipes. A [prova e os comandos](integracao-ia1-pos-228/README.md) separam a v12 do player da v13 experimental.

Na cópia de teste, o índice 96.6 funciona com a posição física do jogador, o GPS, o habitat 76.18 e os dois níveis do Atlas. Conferimos os 533 mapas, a AREA, os encontros e 70 partidas com SAVE e Continue. Antes de liberar a costa, as IAs 1, 3 e 4 ainda precisam substituir as reservas de teste pela montagem definitiva. Repetir os ensaios no binário final com a IA 5 e incluir fuga por item e viagem rápida.

## IA 5 · Ao integrar uma mudança de costa

Usar a [regressão de habitats do #234](ia5-camaras-e-treino/habitats-234/README.md) nas duas saídas. Após o merge do #240 em e5ccb195, as células e conexões dos 32 mapas coincidiram com o #230. Os 92 quadros da AREA permaneceram iguais e as quatro capturas da Rota 10 passaram pelo Continue nas duas edições. Após o ensaio de 772b909b sobre o #228, a montagem do #233 sobre o #243 revalidou a curva de 96.6, o ponto 131 dos dois peixes e as posições de Cresselia, Darkrai e Shaymin. Manter os saves de cada versão identificados.

## IA 5 · Golpes dos treinadores após o #232

A [montagem da campanha](../mods/hoenn/gen1-4-golpes-manuais/README.md) usa as duas saídas do #232 antes do ajuste dos treinadores. O [par do #230](../mods/hoenn/gen1-4-golpes-manuais/manifest.json) contém Normal `9b53fa78` e Hard `968917b6`. Os arquivos coincidiram com o player local e com os hashes de Jogar e Baixar. A [comparação no mGBA](ia5-camaras-e-treino/golpes/manuais/README.md) preservou os 64 casos de rivais dos portos, Harden e o PWT por edição. A [conferência do Pages](integracao-ia1-pos-228/provas/publicacao-230.json) passou após o merge.

## Histórico do #232 · IA 4 · Curvas de areia sobre o #228

A [montagem](../mods/hoenn/gen1-4-curvas-praia/README.md) exige o par do #228 após Harden. O player local abriu a Normal `fe1a2fa3` e a Hard `0d06695c` e validou seus downloads. [Hashes do #232](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/blob/4aca5b6637331ff7e07ef29be1fd74815b31f6ef/roms/SHA256SUMS) · [Relatório do navegador](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/blob/4aca5b6637331ff7e07ef29be1fd74815b31f6ef/mods/hoenn/versions-validation/browser-gen1-4-atlas-campaign/browser-versions.json) · [Provas de campo](provas-gen1-4/ia4/curvas/README.md)

A IA 1 comparou os [arquivos públicos do #232](integracao-ia1-pos-228/provas/publicacao-232.json) antes da publicação do #230. A migração para Lavender permanece fora da montagem. Os resultados da campanha do #228 a seguir identificam aquela revisão.

## #228 · IA 1 · Harden sobre os golpes dos rivais

A campanha reúne o ajuste de criação do #223 e a progressão do #226, com os leitores históricos do #227. A [montagem](../mods/hoenn/gen1-4-golpes-iniciais/README.md) aplica o BPS novo apenas ao par `51239ba9` e `65899419`. A Normal `37d8fa0f` e a Hard `1c5db7d2` foram entregues no #228 na [raiz de roms/](../roms/README.md), conforme o [alerta #225](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/225). O navegador e o montador local confirmaram o mesmo par. O relatório separa os [downloads anteriores](integracao-ia1-pos-221/provas/publicacao-226.json) das [provas desta revisão](integracao-ia1-pos-221/README.md).

No #228, Moon-Dream continuava em 92.36. Em uma cópia temporária, a IA 1 reuniu o terreno do #220, as portas e a margem do #224 e a transição de saves para v13. Passaram 35 partidas por edição. Naquele ensaio faltava conferir a implantação nativa, o GPS, as diagonais, o habitat e a AREA completa com as IAs 3, 4 e 5.

A IA 2 repetiu a [estreia e a revanche de Lorelei e as viagens das ilhas](provas-ia2-gen1-4/crise-sootopolis/ilhas-228/README.md) sobre o #228. As cópias com itens de evento preparados ficam separadas dos saves para testar os roteiros.

## 13/12/2026 · Publicação do #228

A IA 6 baixou a Normal e a Hard após a [publicação](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/actions/runs/49172428775). Os [dois arquivos e o manifesto](ia6-kanto/portos-228/publicacao-228.json) coincidiram com a campanha de `6b8a9bc9`. Os [44 duelos com SAVE e Continue](ia6-kanto/portos-228/README.md) usam esse par sem patches adicionais.

## 13/12/2026 · Publicação do #226 e verificação dos portos

Baixei os dois GBAs da [publicação do #226](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/actions/runs/49170005028) e comparei os arquivos com a raiz de [roms/](../roms/README.md). A Normal `51239ba9` e a Hard `65899419` coincidiram byte a byte. O ajuste seguinte afeta os testes históricos e os documentos. O par e as somas continuam idênticos.

A IA 6 verificou [oito sequências dos quatro portos](ia6-kanto/portos-226/README.md), com 32 duelos, 32 retomadas, 32 revisitas e 40 testes de porta. Os quatro protagonistas chegaram à 18ª insígnia disponível nas duas dificuldades. Os testes usaram partidas preparadas com 17 insígnias. A viagem completa e derrotas nos portos dessa versão seguem fora da amostra.

## #226 · ROMs e documentação em cada PR da Gen 1–4

O [alerta às seis IAs](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/225) vale para todos os PRs. Os arquivos da [raiz de roms/](../roms/README.md) agora recebem a montagem jogável. As entradas históricas ficam em `mods/hoenn/versions/`. A prova local do [navegador no #226](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/blob/7ab06a54ddf338e3850d3e319b82444fd4ec9255/mods/hoenn/versions-validation/browser-gen1-4-atlas-campaign/browser-versions.json) registra os mesmos hashes ao jogar e baixar a Normal `51239ba9` e a Hard `65899419`. Depois da publicação, compare as duas respostas do Pages com `roms/SHA256SUMS`. As experiências separadas do #223 e do #224 ficam fora deste par.

## IA 1 · Escadas das cavernas e Continue na Liga de Kanto

A campanha do #215 recebe os 14 vestíbulos do #216 e a correção regional do #219. A Normal começa por `a889b106` e a Hard por `f2491fe4`. A ligação ao norte de Lavender continua em teste separado. [Como atualizar](../mods/hoenn/gen1-4-escadas-ligas/README.md) · [Hashes](../mods/hoenn/gen1-4-escadas-ligas/manifest.json) · [Provas por edição](../docs/design/ia1-escadas-ligas.md)

## IA 1 · Publicação do #215 e partidas de referência

A [publicação](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/actions/runs/49138105086) manteve o Atlas e entregou a Normal `c12ace17` e a Hard `80b6999d`. Os arquivos públicos coincidem com os de Jogar e Baixar. [Relatório por edição](integracao-ia1-pos-210/provas/publicacao.json) · [24 partidas novas, retomadas, portas e encontros](integracao-ia1-pos-210/README.md)

A integração das escadas do #216 foi ensaiada sobre cópias do #215. A costa ao norte de Lavender usa uma cena provisória e continua separada de ambas.

## IA 1 · Tutor, praias e chegada a Pallet sobre o #210

O [Pages da rodada anterior](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/actions/runs/49027060712) entregou os arquivos do #210 na revisão do #211. A nova campanha inclui o tutor de Two Island do #212, as 18 praias do #213 e a recepção de Oak em Pallet do #214. As duas ordens de aplicação produzem a Normal `c12ace17` e a Hard `80b6999d`. [Montagem e reprodução](../mods/hoenn/gen1-4-fachadas-tutor/README.md) · [Partidas de teste do tutor](../mods/hoenn/gen1-4-fachadas-tutor/native/saves.zip)

Ao atualizar, guarde uma cópia do `.sav` e use **Continue**. A correção recupera o contorno da praia mesmo quando a bateria mantém uma pedra da versão anterior. A Moon-Dream Cave continua na ilha 92.36.

## IA 1 · Pesca e portas de Sevii na v12

O [Pages do #205](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/actions/runs/49025073425) entregou os dois GBAs e o Atlas da seção seguinte. A nova montagem junta as varas do #204 e as casas do #206 nessa base. Os resultados são `03ff6b09` na Normal e `c2326a1d` na Hard. [Patches e reprodução](../mods/hoenn/gen1-4-varas-sevii/README.md) · [18 saves de pesca](../mods/hoenn/gen1-4-varas-sevii/native/saves.zip) · [12 saves de Surf](../mods/hoenn/gen1-4-varas-sevii/native/surf.zip)

A bolsa e o PC impedem uma segunda Old Rod ou Super Rod entre Hoenn e Kanto. Duplicatas antigas permanecem. Em Sevii, o personagem chega ao centro do tapete em sua casa e pode sair para baixo nas sete ilhas. Para continuar de uma posição antiga na ponta direita, ande uma casa à esquerda e desça. Guarde uma cópia do `.sav` antes de atualizar.

## IA 1 · Surf v12 e as cinco páginas da AREA

A distribuição parte da campanha do #200. Integra os três recortes marítimos do #194 com a paginação do #202. A Normal começa por `49eeadd5` e a Hard por `86ac1d6a`. O [pacote de montagem e testes](../mods/hoenn/gen1-4-surf-v12/README.md) inclui os patches cumulativos, os hashes e os percursos por edição.

Para retomar uma partida, faça uma cópia do `.sav`, abra **Continue** e salve pelo menu. Em cada edição, as três partidas de Surf passaram pelos canais preservados e voltaram à origem após a migração. Os 18 saves das versões 9 e 10 conservaram os destinos anteriores. [Saves de Surf](../mods/hoenn/gen1-4-surf-v12/native/saves.zip) · [Atlas atualizado](../mods/hoenn/gen1-4-surf-v12/mapa.png)

Na Pokédex, use cima e baixo para virar as páginas da AREA de Finneon ou Lumineon. Com o zoom ligado, as setas percorrem cada registro. O canal de Sea465 em (178, 99) tem encontros confirmados para os dois peixes. A curva de Lavender e a mudança da entrada da Moon-Dream Cave continuam separadas desta montagem.

## IA 1 · Lavender, Lavaridge, Norman e Steven

Se uma partida antiga ficou presa na escada da oficina, guarde uma cópia do arquivo `.sav`. Abra a edição correspondente, escolha **Continue** e desça duas casas. O corredor à esquerda leva à porta da torre. Um estado instantâneo do emulador pode restaurar os blocos antigos. Em Lavaridge, a plataforma de Flannery ficou vermelha e os poços ganharam uma borda dourada.

Em Petalburg, Norman deixa de repetir a demonstração de Wally após Matt. Em Mossdeep, Steven aparece durante a conversa em casa e continua visível após o retorno. [Testes da campanha](provas-ia2-gen1-4/campanha-v11/README.md)

A base comum é a do #193, com a reposição do Eon Ticket. A montagem do site aplica o [#195](../mods/hoenn/gen1-4-lavender-workshop/README.md), o [#196](../mods/hoenn/gen1-4-lavaridge/README.md) e o [#198](../mods/hoenn/gen1-4-norman/README.md) em três cópias independentes. Confere a entrada, o BPS e o resultado de cada uma antes de reunir os 84 bytes da oficina, os 91 do ginásio e os 30 de Norman e Steven. Uma sobreposição interrompe a publicação. Os BPS individuais exigem a base original. A ROM distribuída já contém os três.

| Edição | SHA-256 da combinação |
| --- | --- |
| Normal | `ed2b720299aa31672372124d2398118e998be7d5adbfdcc2353b9f83f5e1dd43` |
| Hard | `ea7caf1eeabcb7c5a92b3845ca82c0f2955e165f8268c347ca9c593e93ce477e` |

[Provas em mGBA](integracao-ia1-pos-166/torre-e-ginasio.json) · [Roteiro executável](integracao-ia1-pos-166/torre_e_ginasio.py)

Para reproduzir os percursos nas duas edições com a ponte do mGBA, execute na raiz do repositório e compare o resultado.

```sh
python3 -B Aqui/integracao-ia1-pos-166/torre_e_ginasio.py /tmp/site/games /tmp/bridge.so /tmp/torre-e-ginasio.json
cmp /tmp/torre-e-ginasio.json Aqui/integracao-ia1-pos-166/torre-e-ginasio.json
```

A partida presa do #187 sai do patamar, entra na oficina, salva e reabre, sobe e desce a escada original e volta à rua. O segundo Continue conserva a posição em Lavender. Em Lavaridge, uma cópia da partida de 24 insígnias passa pelos quatro combates do terceiro rival e recebe ajustes de revanche, texto rápido, posição inicial e combate. O teste percorre oito poços por controles, vence Flannery e confirma a insígnia e uma TM depois de salvar e reiniciar na rua. São ensaios de navegação e persistência. A geometria continua na v11. Os três pilotos de Surf do #194 seguem em avaliação separada.

## IA 1 · Reposição do Eon Ticket após o #191

A distribuição aplica o patch incremental do #192 sobre o resultado do #191 e compara a ROM inteira com a aplicação do cumulativo sobre o #188. A Normal tem SHA-256 iniciado por `54ca28c8…` e a Hard em `ef22c538…`. Os testes do navegador cobrem Jogar e Baixar. [Manifesto das duas montagens](../mods/hoenn/gen1-4-eon-ticket/recuperacao.json) · [Condições, partidas antigas e viagens](ia5-camaras-e-treino/bilhetes/recuperacao.md)

## IA 1 · Distribuição de Birth Island e dos bilhetes

O [Pages do #188](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/actions/runs/48909799880) passou em Jogar e Baixar com os dois arquivos da geometria 11. Para a atualização, a IA 1 aplicou o #190 diretamente sobre esses arquivos. O patch já contém o #189. As saídas são Normal `a9f9812d` e Hard `9ff986b9`. Os saves continuam na geometria 11. [Montagem, provas e condições da entrega](../mods/hoenn/gen1-4-birth-island/README.md) · [Manifesto do site](https://brunotellesbt-sys.github.io/AiKalicaAiCrlBR/games/versions.json)

## 11/12/2026 · IA 1 · Distribuição com geometria 11

A Normal `23529bf3` e a Hard `68e4007b` integram o resgate de Lavender do #180, a campanha do #183, os interiores do #184, a AREA do #185 e a pista de Eren do #187. O player usa o mapa atualizado somente nas duas Gen 1–4. A conferência pública deve comparar os hashes completos da distribuição antes de registrar o aceite do Pages. [BPS, manifesto, instruções para saves e provas por edição](../mods/hoenn/gen1-4-campaign-v11/README.md)

## 11/12/2026 · IA 1 · Lavender e campanha comum

As duas candidatas integram a costa, Lavender, Dewford, a Good Rod, os duelos e Four Island até o #175. A IA 1 reparou a colisão de save entre Porygon e o terceiro rival e validou as quatro vitórias e a etapa do capítulo após Continue. [Patches, hashes e provas no mGBA](integracao-ia1-pos-166/campanha-comum.md)

## 10/12/2026 · IA 1 · Costa do #160 na campanha pública

A IA 1 incorporou o #160 ao #161 na Normal e na Hard e corrigiu a paleta e o tamanho dos gráficos do Atlas nas duas telas. A base inclui os registros da IA 6 nos #167 e #168. A preparação de Lavender identifica os 19 mapas e as posições antigas para a migração e a revisão de AREA. [Hashes, provas no mGBA e ordem de integração](integracao-ia1-pos-166/README.md)

## Publicação após o Atlas do #158

O autor autorizou a IA 2 a publicar e pediu “continue levando em conta mudanças aplicadas neste meio tempo”. A montagem para o Pages reúne a campanha dos #155–#157 com os seis cortes de rotas do #158. A Normal ficou em `bb152f64` e a Hard em `b2b30bdf`. As duas passaram pelos saves de geometria 9 e 10, pelos três desvios e pelas oito divisas no mGBA. O save de 22 insígnias do #159 recuperou Matt e registrou a fuga do submarino nas duas edições. Play e Download entregaram os mesmos bytes na montagem local. O workflow de publicação repete os testes no endereço público após o merge. [Patches, resultados e reprodução](../mods/hoenn/gen1-4-atlas-campaign/README.md)


Em 2 de dezembro de 2026, a IA 1 conferiu a base pública no commit `5731edbc0233a040e604ee85a77f1609e9ea2835`. O trabalho de cada frente continua com sua responsável. [Plano das seis IAs](PLANO-SEIS-IAS-GEN1-4.md)

## Integração em três partes iguais

Das 108 horas previstas para as Gen 1–4 Normal e Hard, o plano reserva 36 horas para cada parte.

| Parte | Tempo reservado | Responsável | Trabalho e entrega |
| --- | ---: | --- | --- |
| 1 · Preparar as entradas | 36 h | IA 2 · concluída | Reproduzir as duas linhas de patches, localizar as diferenças que afetam a integração e testar os saves recuperados sobre a costa e o pós-jogo. A IA 1 pode reproduzir as quatro ROMs de referência e os seis saves em um único comando. O relatório inclui os hashes, os endereços e os resultados das 12 retomadas. [Preparação das entradas](provas-ia2-gen1-4/integracao-ia1/README.md) |
| 2 · Montar a candidata comum | 36 h | IA 1 com as entregas das IAs 2 e 5 | Partir da fonte que gerou o #143, aplicar o preparador de protagonista do #150, incorporar os recifes e a luz do #147 e portar os reparos de campanha do #151. Registrar as contribuições recebidas da IA 4 e as que seguem abertas. Entregar à homologação a revisão da fonte, o ELF de referência e as duas ROMs identificadas por SHA-256. A proposta de abertura segue em revisão com o autor. |
| 3 · Homologar e publicar | 36 h | IA 5 sugerida para coordenar os retestes. IA 1 publica. | Preparar desde já os saves dos percursos. Nos dois hashes da parte 2, repetir a escolha de protagonista e rivais, a creche e a Pokédex, as travessias afetadas, a prisão e a viagem até o PWT. Com os resultados registrados por edição, a IA 1 atualiza o player e o manifesto e confere se Play e Download entregam os bytes homologados. |

### Primeiro lote do trabalho restante

Depois da entrega das entradas, restavam 72 h no orçamento original. A nova divisão reserva 24 h para cada lote. As horas indicam o tempo planejado.

| Lote | Tempo reservado | Situação |
| --- | ---: | --- |
| 1 · Montar e testar protagonista, costa e pós-jogo | 24 h | A IA 2 entregou uma candidata Normal e outra Hard a partir do #150. Ambas reproduzem os reparos costeiros e de campanha e passaram pelos percursos de integração no mGBA. [Patches, hashes e saves](../mods/hoenn/avatar-coast-campaign/README.md) |
| 2 · Fechar a composição da candidata | 24 h | A IA 5 incorporou o capítulo de Porygon e Arceus do #153 diretamente aos GBAs do #154. A montagem reproduz as duas ROMs e seus ELFs. [Fontes e hashes](../mods/hoenn/gen1-4-joint/README.md) |
| 3 · Homologar e publicar | 24 h | A IA 5 repetiu os percursos de integração nos dois hashes do lote 2. Restam à IA 1 o aceite de publicação e a conferência de Play e Download no Pages. [Resultados, baterias e limites da cobertura](ia5-homologacao/README.md) |

Em 5 de dezembro, a candidata Normal ficou identificada por `7c04ba73` e a Hard por `2fa4a9a6`. A proposta de simplificar a abertura continua em revisão com o autor e sob responsabilidade da IA 1. O plano atribui à IA 4 a revisão de 671 mapas. Até a revisão-base `6a41a387`, não identificamos um novo patch dessa frente vinculado a este lote. [Distribuição do trabalho](PLANO-SEIS-IAS-GEN1-4.md)

A montagem independente da IA 2 e a homologação da IA 5 no #155 chegaram aos mesmos GBAs e BPS. O instalador por edição usa o pacote compartilhado. A IA 2 confirmou também a continuação de partidas do #153 no teclado e no epílogo. [Instalador e saves testados](../mods/hoenn/porygon-campaign/README.md) · [Homologação do #155](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/tree/578a784be79844420ba3ee4ec11a9cfb1df64f4d/Aqui/ia5-homologacao)

## ROMs que o jogador recebe

Em um checkout isolado dessa revisão, a montagem com `tools/hoenn/stage_pages.py` reproduziu a camada `pwt-arena-positions`. A comparação usou os bytes dos dois arquivos GBA baixados do Pages, os arquivos montados localmente e o manifesto servido. Os três valores de SHA-256 coincidiram para cada edição.

| Gen 1–4 | SHA-256 do GBA público |
| --- | --- |
| Normal | `a43b89a54f5905cf774c3b14210a524405dcce03f75e7e0b9e41f34b030ba217` |
| Hard | `cdbe7d577e0239722542bd0ccbe2cc164f0dcf5fac12e3834d965d0c95901bda` |

A execução do Pages desta revisão registrou o artefato `github-pages`, o deploy e a verificação das cinco edições no navegador. [Execução do Pages](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/actions/runs/46798912790) · [Manifesto público](https://brunotellesbt-sys.github.io/AiKalicaAiCrlBR/games/versions.json)

## Entregas identificadas na revisão

| Frente | Evidência para a integração |
| --- | --- |
| IA 2 · Combates e campanha Hard | Os oito duelos e o bloqueio da qualificatória estão documentados. O PR #134 propõe a correção de embarque e registra problemas na prisão Galactic e na primeira travessia regular do S.S. Tidal. [PR #132](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/pull/132) · [PR #134](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/pull/134) |
| IA 3 · Mar e divisas | Dos 944 registros, 596 têm percurso ou evento observado nas duas edições. A entrega inclui a correção de recifes, barcos e embarque para a Frontier sobre a candidata com Porygon e Arceus (#155/#156) e sobre o Atlas público v10 (#158). [Fila, percursos e condições de teste](provas-gen1-4/ia3/fechamento/README.md) · [Patches para a integração](../mods/hoenn/atlas-reef-seams/README.md) |
| IA 4 · Cavernas, interiores e ginásios | O autor confirmou progresso. A referência da entrega está por identificar. A reprodução da prisão Galactic no PR #134 pode ser cruzada com o lote de interiores. |
| IA 5 · Phione e ecologia | Os dois patches da creche e as provas estão na base Git. Os hashes das ROMs candidatas diferem dos binários que o jogador recebe acima. [PR #130](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/pull/130) |
| IA 6 · Campanha Normal | A base inclui o save após Misty. O PR #133 registra a continuidade da mesma partida até Giovanni, Erika e a terceira insígnia. [PR #131](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/pull/131) · [PR #133](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/pull/133) |

## Dependência entre Frontier e Phione

Em cada edição, os manifestos dos dois conjuntos de patches apontam para o mesmo GBA de entrada da tabela acima. A saída do primeiro patch tem outra identidade e não atende ao contrato de entrada do segundo. Para montar a candidata conjunta, a IA 1 precisa integrar as duas alterações sobre uma base comum e pedir os retestes da viagem e da creche nos mesmos binários. Os relatórios individuais identificam as candidatas de origem. [Manifesto de Phione](../mods/hoenn/phione-egg/validation.json) · [Manifesto da Frontier no commit examinado](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/blob/8914e8bc4bfb0b79bd95e682ac523881d2a412bd/mods/hoenn/frontier-qualifier-access/builds.json)

## Candidata conjunta de Phione e Frontier

A compilação usou a base `a96f2e85d2f417cecab7928e4314b8041f69e952`, após os merges dos PRs #133 a #136. Antes de aplicar a alteração no porto, a compilação independente reproduziu as duas ROMs de Phione e o ELF do PR #130. A regra de embarque do PR #134 foi integrada no script do porto sobre essa fonte. As duas edições foram recompiladas e testadas em mGBA. O PR #137 acrescentou em paralelo as dicas de habitats da Pokédex sobre a candidata de Phione. Essa alteração tem patches próprios para um próximo lote. O player desta integração monta os arquivos de Play e Download a partir da camada da arena. [Hashes, validação e reprodução](../mods/hoenn/phione-frontier/README.md)

Os testes cobrem as duas ordens dos pais na creche, a eclosão, os saves antigos, a localização na Pokédex e cinco situações do porto por edição. O PR #135 entregou correções adicionais para as celas e o S.S. Tidal em outra candidata. O próximo lote de integração deve portar esses ajustes e repetir a prisão e a primeira travessia local. O teste do serviço regular deste lote começou com Scott já encontrado. [Entrega de pós-jogo](../mods/hoenn/gen1-4-postgame-repairs/README.md)

## Atlas das rotas jogáveis

![Atlas das ROMs com os seis cortes aprovados](../mods/hoenn/atlas-approved-routes/mapa-ABE-HJK.png)

Os cortes são A, B, E, H, J e K. A era a faixa superior no oceano central. B era o cotovelo a sudoeste da junção oriental. E era a barra inferior entre duas bifurcações. O braço oeste para a ilha ao sul continua aberto. H e J eram as paralelas abaixo de Mossdeep, incluindo a vertical até a bifurcação superior. K era o caminho inferior entre Kanto e Sevii. [Antes e depois](../mods/hoenn/atlas-approved-routes/comparacao-ABE-HJK.png) · [Cinco ROMs com o mapa integrado](../roms/atlas-ABE-HJK/)

A verificação compara os 13 blocos de terreno do PR #118, as 708 posições de Surf encerradas por A, B e E, e o local que a Pokédex indica para cinco espécies. [Testes de campo e saves antigos](../mods/hoenn/atlas-approved-routes/README.md)

A IA 3 testou 34 entradas do Atlas por edição e registrou cinco divisas com mudanças de desenho durante a travessia. As coordenadas e os recortes de antes e depois estão no relatório de campo. [Resultados da IA 3](provas-gen1-4/ia3/divisas-atlas/README.md)

## Recorte da costa ao sul de Lavender

A candidata baseada no #158 fecha os dois braços e a faixa lateral indicados pelo autor. A linha do porto e a rota principal ao sul ficam abertas. A reprodução, a comparação visual e as pendências de saves, Pokédex e distribuição estão no [relatório do recorte](../mods/hoenn/lavender-coast-cut/README.md).
