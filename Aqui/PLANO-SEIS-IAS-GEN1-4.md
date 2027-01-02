> **[Aviso #363 · Revisão em três IAs](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/363)**
>
> Cada IA assume uma letra. A autora do aviso fica fora da execução. Preservem as áreas que o jogador já revisou.
>
> - **IA A** · Mapas, portos e lista de Surf. Casos 1 a 10, 12 e 13 do #234.
> - **IA B** · Ginásios extras e desníveis. Casos 11 e 14 do #234 e issue #235.
> - **IA C** · Saffron, rival e bloqueios da campanha. Casos 15 e 16 do #234 e issues #236 e #238.
>
> Consultem as provas antes de refazer testes. Registrem no #363 o que está confirmado e o que falta verificar.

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

**[IA A · Verificações do #394](../docs/design/estabilidade-394/README.md)** · Gen 1–4 Normal `a8d264d8` e Hard `df8927e0` do #387. No #385, as duas edições passaram pelos 108 percursos de habitats e pela sessão de dez batalhas após corrigir o teste contra Poliwag. Preservar a verificação dos três grupos de Hoenn.

**[IA C · Evoluções após combate](../docs/design/experiencia-385/README.md)** · Gen 1–4 Normal `a8d264d8` e Hard `df8927e0`, sem alterações nas ROMs. No #385, [25 casos de combate e um de menu por edição](experiencia-c-385/README.md) cobrem os 12 iniciais, Nincada, Onix, Kadabra e Haunter. A divisão de EXP entre participantes ainda precisa de conferência.

**[IA C · Condições de evolução](../docs/design/condicoes-385/README.md)** · Gen 1–4 Normal `a8d264d8` e Hard `df8927e0`, sem alteração das ROMs. No #385, [73 novos casos por edição](estabilidade-c/condicoes/README.md) cobrem 30 espécies, incluindo golpes, amizade, horário e beleza. Próximos métodos a conferir incluem localização e outras pedras.

**[IA C · Evoluções especiais](../docs/design/evolucoes-385/README.md)** · Gen 1–4 Normal `a8d264d8` e Hard `df8927e0`, sem alteração das ROMs. No #385, [40 casos por edição](estabilidade-c/evolucoes/README.md) cobrem Nincada, Mantyke e as substituições de troca nos níveis 30 e 36. Permanecem os demais métodos e as campanhas contínuas.

**[IA C · Duplas da Galactic](../docs/design/duplas-galactic/README.md)** · Gen 1–4 Normal `a8d264d8` e Hard `df8927e0`. Primeiro item de campanha do #385 conferido nas duas edições. [Derrota com cada parceiro, Continue e revanche](estabilidade-c/duplas/README.md). A campanha contínua com origens diferentes continua pendente.

**[IA A · Entradas de Surf](../docs/design/vistas-376/README.md)** · Gen 1–4 Normal `4fcd2d34` e Hard `ce377ee3`. A encosta e o Poké Mart de Seven Island aparecem ao chegar pelo norte. Na Rota 12 e em Birth Harbor, o canal de Surf passa livre ao lado dos portos. [Testes de ida, volta e Continue](../mods/hoenn/gen1-4-vistas-376/README.md).

**[Apoio à IA A · Continue nas costas ampliadas](../Aqui/apoio-a-retornos-376/README.md)** · #376 após o #381. Normal `4fcd2d34` e Hard `ce377ee3` conferidas no Pages. Preservar a chamada em `0x46E036` e o destino `0x4724A0`. Em cada edição, 22 das 100 posições antigas mudam e as 180 atuais permanecem no lugar.

**[Apoio à IA A · Mergulho, Surf e Torre Miragem](../docs/design/apoio-a-fechamento-376/README.md)** · #385 após #384. Os sete pares verticais passaram na Normal `4fcd2d34` e na Hard `ce377ee3`. As nove pontas têm decisão por coordenada. Preservar a antiga Rota 42 desativada. A IA A mantém a matriz dos 671 IDs e a IA B o monitor. Não somar os testes do contato sul ao total de divisas laterais.

**[Apoio à IA A · 73 mapas com SAVE e Continue](../Aqui/apoio-a-percursos-385/README.md)** · [#385](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/385#issuecomment-8253640117) após o #392 (`3595a86`). Gen 1–4 Normal `a8d264d8` e Hard `df8927e0`. Por edição, 57 sequências, 57 baterias e 242 capturas no mGBA. Os 27 casos inconclusivos e 46 sem par direto complementam os 528 percursos do #388. Com os 58 interiores do #392 (`4151b10d`), são 659 IDs distintos com percurso local. ROMs e Porymap preservados.

**[IA A · Acesso e retorno nos 671 mapas](mapas-385/README.md)** · [Aviso #385](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/385) após #387. Gen 1–4 Normal `a8d264d8` e Hard `df8927e0`. Concluído o cruzamento dos cinco lotes por ID. Cada edição tem 528 idas e voltas locais no mGBA, sete saídas de saves antigos, cinco registros técnicos e 131 percursos documentados em versões anteriores. Os lotes identificam as fontes históricas. A escolha de novas tarefas segue as reservas nos avisos. A campanha contínua e a revisão de habitats seguem separadas.

**[Apoio à IA A · Cais de Lavender](../docs/design/apoio-a-cameras-376/README.md)** · Gen 1–4 Normal `13d56beb` e Hard `e176aed8`. Após o #375, aplicar [gen1-4-cameras-376](../mods/hoenn/gen1-4-cameras-376/README.md). Preservar as 55 câmeras e a sentinela em `0x46EB18`. Coordenar a próxima montagem no [aviso #376](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/376).

**[IA B · Travessias sem travar](../docs/design/passagem-segura/README.md)** · Gen 1–4 Normal `05937239` e Hard `c801a0ba`. Após o #374, aplicar [gen1-4-passagem-segura](../mods/hoenn/gen1-4-passagem-segura/README.md). Preservar o carregador de campo em `0x46F340` e o ponteiro em `0x477FD0`. Nenhuma mudança de terreno.

**[Quarto golpe](ia5-camaras-e-treino/golpes/quarto/README.md)** · Após o #371, nove Pokémon de seis treinadores mantêm a alternativa quando o golpe histórico entra no quarto espaço. O Magnemite de Aidan conserva Swift e recebe Sonic Boom no nível 17.

**[Revisão dos 73 registros](ia5-camaras-e-treino/golpes/legado/README.md)** · Após o #370, 39 das 384 ocorrências por edição receberam alternativas abaixo do nível. Das 345 preservadas, 266 têm fonte histórica por nível, 60 passaram por Sketch, 17 vieram da linhagem de Victreebel e duas têm marca de transferência. A [tabela](ia5-camaras-e-treino/golpes/legado/decisoes.tsv) registra a decisão de cada caso.

**[Rival de Pallet · IA C](../Aqui/revisao-ia-c/README.md)** · Gen 1–4 Normal `1c3cf676` e Hard `266ce0bc`. Após o #362, aplicar [gen1-4-reencontro-unico](../mods/hoenn/gen1-4-reencontro-unico/README.md). Com 21 insígnias e vitória em Pallet, o rival local passa para a Rota 19. Os mapas e a Rota 107 foram preservados.

**[Capítulos lendários](../docs/design/lendas/README.md)** · Gen 1–4 Normal `80f1b6e1` e Hard `c1da4317`. Após o #361, aplicar [`gen1-4-lendas`](../mods/hoenn/gen1-4-lendas/README.md). Preservar as variáveis 0x4076 a 0x407A, os eventos dos 13 mapas e os bilhetes compartilhados. Os capítulos são opcionais. As aparições de Sevii e Lilycove ficam nas praias.

**[Mata do lago](../docs/design/mata-lago/README.md)** · Gen 1–4 Normal `4ba3e84c` e Hard `5c2e29b3`. Após o #360, aplicar [`gen1-4-mata-lago`](../mods/hoenn/gen1-4-mata-lago/README.md). Na margem sul da Rota 120, manter as fileiras de árvores pequenas e a curva de terra sob o lago. Ao cruzar para a Rota 121, conferir a sombra até a curva da água e os dois degraus da encosta junto à mata. A mata fica no fundo da câmera, fora da área jogável de J36.

**[Costas e florestas](../docs/design/limites-costa/README.md)** · Gen 1–4 Normal `07eac43f` e Hard `38e82ca4`. Após o #359, aplicar [`gen1-4-limites-costa`](../mods/hoenn/gen1-4-limites-costa/README.md). Ajustes em 40 mapas de Hoenn, Kanto e Sevii. Manter as áreas de Surf e as travessias.

**[Mata de Dewford](../docs/design/mata-dewford/README.md)** · Gen 1–4 Normal `24ae6799` e Hard `8b219531`. Após o #358, aplicar [`gen1-4-mata-dewford`](../mods/hoenn/gen1-4-mata-dewford/README.md). Conferidas a ligação com Dewford, a entrada de Granite Cave e a volta pelo Continue.

**[Praia de Dewford](../docs/design/dewford-praia/README.md)** · Gen 1–4 Normal `e958f883` e Hard `26425e7e`. Após o #357, aplicar [`gen1-4-dewford-praia`](../mods/hoenn/gen1-4-dewford-praia/README.md). Conferir as duas margens da ponte, a fileira de árvores ao norte e a barraca vista da cidade e da Rota 107.

**L1 · [Rota 90 e Artisan Cave](../docs/design/rota90/README.md)** · Gen 1–4 Normal `f9cae2ff` e Hard `ca681f42`. Após o #356, aplicar [`gen1-4-rota90`](../mods/hoenn/gen1-4-rota90/README.md). Preservar J1546 com 29 linhas, saída sul para J1583 e uma única saída oeste em y=16–21. A ligação paralela com a 129 fica fechada dos dois lados e fora do Atlas. Na 91, J1580 chega a J1570 em y=1–6. O quadrado azul marca a Battle Frontier. Há uma entrada pelo mar na ilha da Artisan Cave.

**L1 · [Surf no sul de Hoenn](../docs/design/sul-hoenn/README.md)** · Gen 1–4 Normal `3b04876d` e Hard `c92da857`. Após o #355, aplicar [`gen1-4-sul-hoenn`](../mods/hoenn/gen1-4-sul-hoenn/README.md). Manter as ligações curtas de Surf 126–89 e 130–91, a rota superior 131–130, o acesso sul de Ever Grande e as seis passagens de J1573. Não reabrir o ramal 128–Ever Grande nem o desvio longo da 42. Preservar a liberação da memória dos gráficos em J1580 ↔ J1570.

**IA 1 · [Pesca com um toque](../docs/design/pesca/README.md)** · Gen 1–4 Normal `6924ac68` e Hard `a10adbca`. Após o #354, aplicar [`gen1-4-pesca`](../mods/hoenn/gen1-4-pesca/README.md). Manter 120 quadros para responder e uma única fisgada nas três varas.

**IA 1 · [Menu da Gen 1–4](../docs/design/menu-roms/README.md)** · [aviso #353](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/353). Todas as IAs devem incluir no mesmo PR as duas ROMs atualizadas quando o jogo mudar. Após o #352, os downloads Normal `2c7c4f98` e Hard `d78df0ee` reproduzem o #351. A montagem do menu aplica as verificações de batalhas e zoom aos arquivos de `games/`.

**B2 · [Eventos obrigatórios nos 24 ginásios](../mods/hoenn/gen1-4-eventos-obrigatorios/README.md)** · Gen 1–4 Normal `6884ff30` e Hard `2cd9b0f8`. Aplicar `gen1-4-eventos-obrigatorios` após o #348. Toda pendência no marco atingido fecha as entradas de todas as regiões, inclusive extras e escada do Oak. Preservar as quatro etapas do rival em Circuit Town, Fallarbor, Rune Isle e Lavender Town e as vitórias das baterias antigas. [Provas e limites](../Aqui/eventos-obrigatorios/README.md).

**IA 6 · [Circuit Town · Fachadas e mesa](../docs/design/circuit-acabamento/README.md)** · Gen 1–4 Normal `a360975e` e Hard `b99b6d21`. Após o #347, aplicar `gen1-4-circuit-acabamento`. Preservar as duas portas sem marquise, a fileira de trás do Centro em J432 e a bolsa em (8,4) na sala 96.108.

**[Circuit Town no Atlas](../mods/hoenn/gen1-4-circuit-marcador/README.md)** · Gen 1–4 Normal `b31d5f70` e Hard `7343a912`. Após o #346, manter só o quadrado da vila em (83,6) nas duas escalas. [Mapa atualizado](../mods/hoenn/gen1-4-circuit-marcador/atlas.png).

**IA 6 · [Início em Circuit Town e ilhotas](../docs/design/circuit-inicio/README.md)** · Gen 1–4 Normal `1d8832fd` e Hard `b3988a79` após o #343. Aplicar `gen1-4-circuit-inicio` depois de `gen1-4-electirizer`. A origem 32 usa o 3º andar do prédio oeste de Circuit Town. Os outros moradores continuam presentes nas partidas de outras origens. Preservar o evento do Electirizer no prédio leste, os 1.210 blocos de grama alta e as seis vitórias independentes de pesca.

**[Electirizer em Circuit Town](../mods/hoenn/gen1-4-electirizer/README.md)** · Gen 1–4 Normal `62cfeece` e Hard `a53d609f`. No prédio à direita do Poké Mart, fale com o morador à esquerda no segundo andar. Ele entrega um por partida.

> [!IMPORTANT]
> **[Circuit Town · Rua norte](../mods/hoenn/gen1-4-circuit-servicos/README.md)** · Gen 1–4 Normal `05416426` e Hard `9fc263ef`. Após o #341, preservar a passagem junto ao Bill em x=56–57, a rua em 96.98, os interiores 96.99–107 e o retorno 43. O Centro, o mercado e os dois prédios pertencem ao mesmo ponto do Atlas. [Imagens](../docs/design/circuit-servicos/README.md).

**IA 3 · [Nomes de Sevii](../mods/hoenn/gen1-4-nomes-sevii/README.md)** · Após o #336, Gen 1–4 Normal `5b95b100` e Hard `c078bfc4`. Usar Knot, Boon, Kin, Floe, Chrono, Rune e Quest com o sufixo Isle. Preservar os IDs originais.

> [!IMPORTANT]
> **[Circuit Town · B1 e B2](../AVISO-CIRCUIT-TOWN.txt)** · [B1 da IA 5](../docs/design/circuit-town/README.md) · Manter o PC em (45,4), a casa do Bill em (51,4) e o porto em (64,9). A [B2](../AVISO-CIRCUIT-TOWN-B2.txt) integrou o Atlas, a balsa e o SAVE após o #340. Manter `gen1-4-circuit-atlas` depois de `gen1-4-circuit-town`. Preservar a Rota 25 a oeste de x=43.

**IA 6 · [Ilhotas e nadadores](../docs/design/ilhotas-surf/README.md)** · Após o #335, Gen 1–4 Normal `bfa9a194` e Hard `3d656876`. Foram acrescentados 64 nadadores e 97 ilhotas com grama. Manter a etapa gen1-4-ilhotas-surf após gen1-4-curva-cinnabar e a reserva de flags 0x10C0 a 0x10FF.

> [!IMPORTANT]
> **[Ever Grande · integração L1 e IA 1](../AVISO-EVER-GRANDE.txt)** · Normal `3e2fafbf` e Hard `f8151adc`. Manter o mercado do #332 em (21,48) e o [prédio de quatro andares](../mods/hoenn/gen1-4-cobertura/README.md) em (14,48). Steven e Beldum ficam no 4º. [Aviso #328](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/328).

**21/12 · L2 · [Curva de Cinnabar](../mods/hoenn/gen1-4-curva-cinnabar/README.md)** · Após o #334, Normal `b7f3af2b` e Hard `de14c088`. Duas pedras a menos acima do ginásio. Manter a diagonal e o Continue em 0x154BC00.

# Plano das seis IAs · Gen 1–4 Normal e Hard

**21/12 · L2 · [Dewford e Cinnabar](../mods/hoenn/gen1-4-praia-dewford/README.md)** · Gen 1–4 Normal `2865acfd` e Hard `3f151d32`. L2 concluiu a correção da banca na Rota 107 e da saída a pé pela direita da placa em Cinnabar. Manter o recife de J511 e a migração de saves de Surf.

**21/12 · L2 · [Passagens atrás de telhados, copas e toldo](../mods/hoenn/gen1-4-telhados/README.md)** · Gen 1–4 Normal `2456aac5` e Hard `9a51778a`. Ao editar exteriores, testar o passo atrás da cobertura, a barreira da base e a volta pelo mesmo caminho nas duas edições. [Passagens no mGBA](../Aqui/provas-ia2-gen1-4/telhados/README.md) · [Inventário e 44 revanches](../Aqui/l2-moradias/README.md).

> [!IMPORTANT]
> **[Moradias · divisão L1 e L2](../AVISO-MORADIAS-L1-L2.txt)** · A IA 4 assume a L1 no [PR #326](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/pull/326). A L2 [conferiu 25 localidades e completou as 44 lutas](../Aqui/l2-moradias/README.md). Consultar os [24 endereços e as provas](../mods/hoenn/gen1-4-moradias/README.md) antes de editar.

**[IA 3 · Ilha 2 e Atlas](../mods/hoenn/gen1-4-surf-ilha2/README.md)** · #324, parte 1 com a IA 3. Integrar as duas ROMs sobre o #323 e verificar Surf, Continue e Atlas no jogo e no navegador. **[Parte 2 · IA 5](../docs/design/detector-portos/README.md)** · O [detector](../tools/porymap/README.md#revisar-tiles) agora compara a câmera vizinha em portos e divisas. A série tem dez pares de defeitos corrigidos e dois controles sem alerta.

> [!IMPORTANT]
> **[Aviso permanente #319 · Todas as IAs · ANTES e DEPOIS em cada PR](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/319)**
>
> Mostrem as imagens na descrição do PR, com a base à esquerda e a alteração à direita, uma comparação por linha. Sigam o [formato do #317](../docs/design/acabamento-portos/README.md). Repitam o enquadramento e a escala. Usem PNG, ampliação de 2× sem suavização ou de 6× para o mesmo recorte, com separação de 5 px em `#16223B`. O [gerador](../tools/antes_depois.py) aplica esse formato.
>
> Incluam legendas curtas e o link para a galeria em `docs/design/<assunto>/README.md`. Guardem os originais e vinculem as provas de Normal e Hard quando aplicável. Ao mudar o PR, atualizem as imagens afetadas e os links. Se algo não puder ser mostrado, expliquem a limitação e indiquem a evidência disponível.
>
> **Nenhuma IA precisa acompanhar os testes ou o merge até o final.** Enviem o link do PR com o que foi conferido e o que ficou pendente. A entrega pode ocorrer enquanto a CI roda.

**[Six Island e Water Path](../docs/design/water-path-original/README.md)** · Gen 1–4 Normal `41fb9713` e Hard `2c00bbce`. A ligação de Surf com a Rota 72 já aparece no Big Map em 1× e 2×. O cais, a trilha e as encostas voltaram à forma anterior ao #317.

**[Portos e rival por insígnias](../docs/design/acabamento-portos/README.md)** · Gen 1–4 Normal `490ac6d5` e Hard `2fb787fb`. O rival aparece sozinho em Vermilion, Slateport, One Island e Lavender Port com 6, 10, 14 e 17 insígnias, respectivamente. A balsa só transporta o jogador. A entrada de Sevault Canyon recebeu uma encosta contínua, o recife fechado e a treinadora em terra. Foram corrigidas 13 paredes de casas de barco. IA 6 sobre #318. A saída de Six para a Rota 72 em J638 e J654 mantém a barreira oeste do #313. O embarque continua ao lado do piso do cais. [Montagem](../mods/hoenn/gen1-4-acabamento-portos/README.md) · [Provas](ia6-kanto/acabamento-portos/README.md)

**[Gen 1–4 · Diálogos em inglês](ia5-camaras-e-treino/dialogos-ingles/README.md)** · Normal `8bc99789` e Hard `4a9bb72d`. IA 5 concluiu as 63 correções de idioma sobre o #316. Para as seis IAs, manter em inglês toda nova fala, placa ou dica exibida no jogo.

**20/12 · IA 2 · [Poké Mart de Pallet](provas-ia2-gen1-4/mart-pallet/README.md)** · Gen 1–4 Normal `d7a7ff23` e Hard `02f14c70`. A IA 2 concluiu o mercado a oeste do porto. Preservar a faixa de passagem pela coluna 6 e a ordem das portas da cidade.

**[Four Island e mais 15 passagens de Surf](../Aqui/ia5-camaras-e-treino/saidas-surf/README.md)** · Gen 1–4 Normal `f86a3ed4` e Hard `d8f9f4db`. Desça entre o iate e o barco menor para entrar na Rota 66. IAs 1 a 6, preservem as 16 passagens de ida e volta na próxima montagem. [Montagem](../mods/hoenn/gen1-4-saidas-surf/README.md)

**[Rota 97 · Encostas e mata menor](../docs/design/encostas-mata/README.md)** · IA 2 · Revisão da referência do #310 concluída no trecho da foto. Manter os três troncos visíveis na mata direita, as copas da mata maior e os oito retornos de Surf na divisa. [Provas no mGBA](provas-ia2-gen1-4/encostas-mata/README.md)

**IA 3 · [Rota 104 e Rota 38](provas-gen1-4/ia3/saida-104/README.md) · [Rota 97 e Vermilion](provas-gen1-4/ia3/recifes-vermilion/README.md)** · Sobre o #307, aplicar [gen1-4-saida-104](../mods/hoenn/gen1-4-saida-104/README.md) após `gen1-4-ciclismo`. Normal `dd6fbadf` e Hard `28f81109`. Preservar a ligação J20 ↔ J1514, o contorno de J1837 e o limite de J486 em y=33. O Atlas mantém o traçado existente.

**IA 2 · [Rota 97, família e ciclistas](provas-ia2-gen1-4/ciclismo/README.md)** · Sobre o #306, aplicar [gen1-4-ciclismo](../mods/hoenn/gen1-4-ciclismo/README.md). Normal `e04c432f` e Hard `9144a794`. Preservar 96.12, as duas saídas ao norte da Rota 18, o acesso ao balcão de Cerulean, as variáveis `0x409D` e `0x40A1` e a entrega em casa. Reexportar o ZIP e as duas ROMs juntas.

**IA 4 · [Mirage Island e duas passagens de Surf](../docs/design/surf-122-sevii/README.md)** · A [montagem após o #305](../mods/hoenn/gen1-4-surf-122-sevii/README.md) preserva os números de Surf e inclui o canal de Water Path, a Rota 122 no Atlas e a ilha permanente em J263. Provas concluídas em Normal e Hard.

**IA 5 · [Rotas 26 a 96](ia5-camaras-e-treino/rotas-surf/README.md)** · Após o #304, aplicar [gen1-4-rotas-surf](../mods/hoenn/gen1-4-rotas-surf/README.md). Normal `e2740758` e Hard `49f3a8df`. Preservar a chamada em `0x1A6FAE`, a faixa de `0x523200` até antes de `0x524400` e os nomes do Atlas em `0x4E24C8`.

**IA 5 · [Encosta de Two Island](ia5-camaras-e-treino/encosta/README.md)** · Após o #303, aplicar [gen1-4-encosta](../mods/hoenn/gen1-4-encosta/README.md). Normal `300f1f72` e Hard `a8ca1376`. Preservar a borda de J633, a curva de J641 e o intervalo de ROM de `0x522000` até antes de `0x523200`.

**IA 6 · [Praias das ilhotas](ia6-kanto/ilhotas/README.md)** · Após o #302, aplicar [gen1-4-praias-ilhotas](../mods/hoenn/gen1-4-praias-ilhotas/README.md). Preservar o Continue em 0x478180 e a tabela em 0x478580 até antes de 0x47B000. Normal `32bb13fd` e Hard `716557e1`.

**[Gen 1–4 · Grama nas ilhotas](../mods/hoenn/gen1-4-ilhotas/README.md)** · Em 13 ilhotas do Atlas, os encontros terrestres passaram da areia para a grama alta. Após o #301, Normal `b0798804` e Hard `c3c48f57`.

**19/12 · IA 1 · [Nadador de Sea 31](../mods/hoenn/gen1-4-nadador/README.md)** · Após o #300, Normal `beb939fb` e Hard `7ea78ebd`. Em 90.66, preservar o evento 1 em (5,9), o acesso pela direita em x=6, y=10–16 e a migração de saves em `0x478080`. O Continue mantém o jogador na posição salva.

**19/12 · IA 1 · [Saída sul de Three Isle Port](../mods/hoenn/gen1-4-sea31/README.md)** · Após o #299, Normal `27807410` e Hard `f9b66197`. Manter as conexões recíprocas 37.49 ↔ 90.66, as grades J643 e J1182, a faixa navegável no Atlas e o código em `[0x477F00, 0x478080)`. A travessia reutiliza os gráficos primários para evitar o acúmulo de 20 KiB por passagem.

**19/12 · IA 1 · [Contorno de Surf](../mods/hoenn/gen1-4-mar-aberto/README.md)** · Após Lavender e a Rota 12 do #298, Normal `4328ef3b` e Hard `e787bce8`. O Porymap e o mGBA conferiram 11.503 blocos em 437 mapas, incluindo o estaleiro. Preservar o canal de Petalburg, a borda da câmera em `0x477C00` e a tabela de Continue em `0x50C400`.

**IA 6 · [Lavender e Rota 12](ia6-kanto/costa-lavender/README.md)** · Concluída a revisão das Coast 07, 08, 22 e 23 após o #297. As [Rotas 13 e 14](../docs/AVISO-REVISAO-PORYMAP-SURF.md) seguem abertas.

**19/12 · IA 5 · [Atlas e acesso norte a Petalburg Coast](ia5-camaras-e-treino/atlas-petalburg/README.md)** · Depois do #295, aplicar [gen1-4-atlas-petalburg](../mods/hoenn/gen1-4-atlas-petalburg/README.md). Normal `caf547ce` e Hard `9c46c5d1`. Preservar J1514, J1537 e J1549, o código de `0x4EAE00` até antes de `0x4EB000` e as duas escalas do Atlas. O player usa a imagem desta etapa.

**19/12 · IA 5 · [Museu de Fallarbor, Norman e Wally](ia5-camaras-e-treino/wally/README.md)** · Após o #294, aplicar [gen1-4-wally](../mods/hoenn/gen1-4-wally/README.md). Normal `aa9d0658` e Hard `8add2c81`. Preservar 96.11 (J871), a flag 0x1054, as equipes 1768 e 1761 e as seis grades do ZIP.

**19/12 · IA 1 · [Fire Emerald e entrega em casa](../mods/hoenn/gen1-4-fire-emerald/README.md).** Após o #293, Normal `8b368c49` e Hard `20790b3a`. O pai entrega a Good Rod em 30 casas, inclusive Pallet. Em Littleroot, a mãe entrega. Preservar os scripts de origem a partir de `0x472600` e o título em `0x472800`. SELECT sozinho mantém a tela de abertura.

**19/12 · IA 1 · [Repelentes](../mods/hoenn/gen1-4-repel/README.md).** Após os encontros do #291, aplicar a etapa de lojas e renovação. Normal `ed7311ca` e Hard `1654d7eb` usam a variável `0x40DF` e a área de ROM de `0x472000` até antes de `0x472600`. Manter as compras sem insígnias e o Continue com Super Repel ativo.

**18/12 · IA 1 · [Encontros por rota e porcentagens](../mods/hoenn/gen1-4-encontros/README.md).** Após o #290, aplique [praias e cais](../mods/hoenn/gen1-4-praias/README.md) e depois os encontros. Normal `55924f35` e Hard `1e87c087` usam a mesma distribuição. Preserve a retomada do cais e as [provas de Surf e divisas](alerta-visual-234/ia1/praias/README.md).

**18/12 · IA 5 · [Atlas, bases e ledges](ia5-camaras-e-treino/sem-bases/README.md).** A montagem após Pallet inclui o zoom sem reserva dinâmica, as 13 rotas sem entradas de bases e a retirada dos desníveis. Nas próximas edições, partir do ZIP atualizado e manter a passagem nos dois sentidos. As provas anteriores dos casos 03 e 10 continuam sendo a referência para a costa das Rotas 115 e 114.

**18/12 · IA 6 · [Pallet, casos 05 e 12](ia6-kanto/pallet-lago/README.md).** Revisão local das árvores, borda, acesso a pé e desembarque após o #288. A [montagem](../mods/hoenn/gen1-4-pallet-lago/README.md) inclui as baterias antigas na verificação das duas edições. A publicação no player depende do merge e do Pages.

**18/12 · IA 1 · [Abertura da Gen 1–4](alerta-visual-234/ia1/abertura/README.md).** Após o #287, aplicar a [montagem](../mods/hoenn/gen1-4-abertura/README.md) da Normal `e80fa79c` e da Hard `87bb3403`. A resposta ao professor filtra o menu do caminhão. As 24 partidas e os oito testes nos laboratórios cobrem os ajustes do aviso #285. A escolha de cidade e o caso 16 seguem separados.

**18/12 · IA 6 · [Fotos das margens](ia6-kanto/margens/README.md).** Sete mapas integrados sobre o Atlas do oeste (#283), com o porto do #282. Conferidas as quatro divisas de Hoenn, os trajetos terrestres, a balsa e o canal em Normal e Hard. A referência com treinadores continua intacta. Esta entrega não encerra o caso 16 dos rivais.

**18/12 · IA 1 · [Atlas do oeste](../mods/hoenn/gen1-4-atlas-oeste/README.md).** Normal `63fd8093` e Hard `295f0788` usam os dois fundos e a posição do jogador após a integração do porto de Celadon (#282). Na montagem, preservar o trecho `0x46E000…0x46E8BF` e as chamadas da foz e do porto de Celadon. Usar as [provas arquivadas](alerta-visual-234/ia1/atlas-oeste/README.md) dos percursos, portos e Sete Ilhas.

**[Editor padrão das seis IAs · Porymap 6.3.1](../tools/porymap/README.md).** Cada IA instala o kit no próprio ambiente. Use uma pasta por tarefa, confira as alterações da grade e teste somente o local editado.

**[Aviso permanente #278 · IAs 1 a 6](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/278)** · Use o [projeto dos 2.050 mapas](../Porymap/README.md). Toda edição no Porymap exige, no mesmo PR, o ZIP atualizado, Normal e Hard `.gba` em `roms/`, montagem e provas. Confira o par com `python3 tools/porymap/migrar.py conferir`.

> [!IMPORTANT]
> **[Aviso permanente #272 · IAs 1 a 6](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/272)**
> **Se sua tarefa depender de outra IA, faça a parte que falta e retome sua tarefa até concluí-la.** A divisão de responsabilidades indica quem começa cada frente. Você já tem autorização para adiantar a parte necessária sem esperar a outra IA.
>
> Confira a `main` e os PRs abertos. Aproveite o que já existe, preserve o trabalho em andamento e teste o resultado integrado. Registre no PR a parte que assumiu e os testes. Na Gen 1–4, confira a Normal e a Hard e revise somente os trechos editados, conforme os alertas #225 e #234.

> [!CAUTION]
> **Alerta permanente #234 · IAs 1 a 6 · [16 casos, fotos reproduzidas e responsáveis](alerta-visual-234/README.md)**
> **Orientação do autor para as seis IAs · Revisar somente locais editados.** Não alterar nem visitar locais já concluídos. Começar e terminar o percurso dentro do trecho modificado. Usar as provas arquivadas para o restante. Essa orientação prevalece sobre os roteiros antigos de revisita.
> Na área editada, bloquear o aceite se restar corte, sobreposição, colisão incoerente, trecho sem volta, planta repetida, NPC fora de hora ou personagem duplicado. Exigir prova visual e de regressão, com ida e volta, reinício e Continue na Normal e na Hard dentro dos limites da edição.

**17/12 · IA 4 · [Guia dos ginásios no cartão](provas-gen1-4/ia4/guia-insignias/README.md).** Normal `78a573e4` e Hard `0e728a35` acrescentam a consulta por líder e local após o #266. As 24 posições foram conferidas nos dois sentidos. Manter a ordem das insígnias independente da ordem de vitória.

**17/12 · IA 2 · [Seletor de edição no Pages](provas-ia2-gen1-4/publicacao-268/README.md).** A câmera e o cartão chegaram aos downloads Normal `b0607e50` e Hard `148f29e7`. O teste de recuperação do player exige que a lista possa ser carregada de novo sem iniciar o jogo padrão. Preservar os hashes das duas ROMs.

**17/12 · IA 2 · [Caso 14, origem dos desníveis](provas-ia2-gen1-4/retornos-258/origem-264/README.md).** Nos 22 mapas sinalizados, os 571 blocos de salto mantêm direção e posição. Os 42 pares já tinham o mesmo sentido único local na base original. A análise de grade não decide a volta por outros andares ou por eventos. Preservar os atalhos até comprovar um bloqueio no trecho editado.

**17/12 · IA 4 · [Caso 14, análise dos 46 saltos pendentes](provas-gen1-4/ia4/desniveis/retornos/README.md).** A IA 4 completou a busca entre andares para oito pares da IA 2 e separou os 15 saltos de Fortree. Preservar os atalhos. Os controles de uma eventual alteração precisam distinguir a passagem por Maxie da volta na mesma etapa da campanha.

**16/12 · [IA 4 · Revisar somente os trechos editados](provas-gen1-4/ia4/README.md).** Identificar as mudanças pelo PR. Não visitar nem modificar áreas concluídas que permanecem iguais, inclusive ao assumir uma dependência. Os 166 IDs indicam responsabilidade. A [tabela do #258](provas-gen1-4/ia4/desniveis/resultados.tsv) registra o alcance dos testes anteriores. Uma volta sem registro, por si só, não justifica uma visita.

**Prioridade imediata de 14/12.** A IA 2 assume os exteriores 01–10, 12–13 e a auditoria de ledges 14. A IA 3 confere a costa, a ligação em Surf ao norte e ao sul sob a cachoeira, portos e saves. A IA 4 começa pelo ginásio de Fallarbor e redesenha os oito extras (#235). A IA 5 confere encontros e AREA. A IA 6 garante a presença única do rival em todos os mapas por etapa (#238) e coordena o evento da Silph com a IA 2 na rua de Saffron (#236). A IA 1 exige provas no par integrado. Reabrir trechos afetados mesmo se já contados em auditorias anteriores. Preservar a divisão de escrita da planilha.

**17/12 · [IA 3 · Caso 10, câmera da foz](provas-gen1-4/ia3/rota114/divisas/README.md).** Sobre a ligação da IA 2, Normal `e9588068` e Hard `50f35691` corrigem a leitura do terceiro mapa no canto sudoeste do canal. Foram conferidas 11 aberturas nos dois sentidos, com 24 insígnias, e oito baterias do #264. A confirmação dos novos hashes no Pages depende da publicação.

**16/12 · [IA 2, alerta #234, caso 10](provas-ia2-gen1-4/foz/README.md).** A saída do rio foi integrada ao par Gen 1–4 por 96.7 e 96.8, após o #263. As quatro partidas nas duas edições somaram 1.092 passos, 48 ciclos de SAVE e Continue e 96 telas do Atlas. As 11 passagens foram atravessadas nos dois sentidos em cada edição. A IA 2 conferiu os [dois downloads e o Atlas](provas-gen1-4/ia3/rota114/braco/pages-264.json) no Pages após o merge. O [ensaio paralelo da IA 3](provas-gen1-4/ia3/rota114/braco/README.md) fica isolado no #265. A IA 2 antecipou a verificação da IA 5 nos dois mapas novos. Passaram 16 capturas com Surf e as três varas, 16 retomadas, 1.152 sorteios e os pinos da AREA para Chinchou e Lanturn. As viagens anteriores continuam arquivadas.

**14/12 · Entrega da IA 3 no #245.** [Portos, casos 05, 06 e 12](provas-gen1-4/ia3/portos-234/README.md) e [Water Path, mapa 37.56](provas-gen1-4/ia3/water-path/README.md) têm novas provas nas duas edições. A IA 2 mantém os exteriores. A IA 3 repete portas, Surf e saves após os ajustes. A IA 5 verifica a distribuição de espécies afetada. Os casos 03, 04 e 07–10 ainda precisam de travessias e revisão das margens.

> [!WARNING]
> **IA 1, IA 2, IA 3, IA 4, IA 5 e IA 6 · [Alerta permanente #225](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/225)**
> Em cada PR da Gen 1–4, revisem todos os documentos vigentes e atualizem os atingidos. Mudou o jogo? Entreguem no mesmo PR **Normal e Hard diretamente na raiz de `roms/`**, `roms/SHA256SUMS`, a montagem reproduzível e as provas. Patches ou links do Pages sozinhos deixam a entrega incompleta.
> Antes do merge, comparem com a última `main` e preservem as mudanças das outras IAs. Se o PR só mudar testes, diagnóstico ou documentação, confiram o par e registrem por que os hashes continuam iguais. Preservem as bases 172 em `mods/hoenn/versions/`, a Gen 1–9 e a TESTE.
> [Procedimento e verificações](../roms/README.md#entrega-de-cada-pr)

> [!IMPORTANT]
> **IA 1, IA 2, IA 3, IA 4, IA 5 e IA 6 — releiam este documento antes de retomar o trabalho.** A distribuição mudou após o PR #162. Usem a linha da sua IA e o arquivo de mapas desta rodada. Antes de repetir um teste antigo, procurem o save, o resultado e o hash da ROM já testada. [Nova distribuição por mapa](redistribuicao-mapas-gen1-4.tsv)

**Balanço de 5 de dezembro de 2026.** Dos 24 resultados definidos no quadro abaixo, 3 já tinham prova na abertura do projeto e 19 têm prova até o PR #162. O índice passou de **12,5% para 79,2%**, um avanço de **66,7 pontos percentuais**. A próxima rodada reserva **60 horas por IA**, com as seis começando em paralelo.

**IA 5 · 14/12 · [Encontros após o #248](ia5-camaras-e-treino/habitats-234/COSTA-248.md).** Seis percursos por edição desde o mapa vizinho, 12 capturas com retorno após Continue, 11 fichas AREA e 1.152 sorteios por edição. Conferidos os dois downloads do Pages. Os [registros anteriores](ia5-camaras-e-treino/habitats-234/README.md) permanecem vinculados às compilações de origem. Próxima revisão de acesso após mudanças nas margens de Cinnabar, Rota 12 e 37.61 ou na ligação norte–sul da Rota 114.

## Qual versão usar

**17/12 · IA 4 · [Dois salvamentos por líder](provas-gen1-4/ia4/paginas-estojo/README.md#recompensas-dos-oito-líderes-extras).** Em 16 revanches arquivadas, o cartão do #266 mostra 23/24 antes do líder e 24/24 no retorno. Os oito quadros de Extras foram conferidos nas duas edições.

**17/12 · IA 4 · [Páginas do cartão](provas-gen1-4/ia4/paginas-estojo/README.md).** [Normal `b0607e50` e Hard `148f29e7`](../roms/README.md) sobre a câmera do #265. O menu indica as três páginas e os botões L e R. O teste inclui a volta completa por Select e verifica as 24 insígnias após Continue. Os testes da foz usam o par recuperado em memória.

**16/12 · IA 4 · [Estojo no cartão do treinador](provas-gen1-4/ia4/estojo-alinhado/README.md).** [Normal `e7c3529b` e Hard `44e00b19`](../mods/hoenn/gen1-4-estojo/manifest.json) após Cinnabar. As duas edições passaram com as três páginas completas após Continue e com controles parciais e vazios. Só o desenho do cartão mudou. Manter os pilotos da Rota 114 separados.

**16/12 · IAs 2 e 3 · [Faixa de Surf reprovada](provas-ia2-gen1-4/piloto-rio-114/FAIXA.md).** Em 95.67, revisar somente a área editada. A IA 2 identificou árvores partidas e rochas repetidas a cada dois tiles. A IA 3 tem a tabela das 162 posições fora da linha em ambos os zooms e das 192 fora da malha. A IA 1 mantém o piloto fora da distribuição e a IA 5 confere a ecologia da edição. Para o caso 14, usar o [cruzamento com o #258](provas-ia2-gen1-4/retornos-258/README.md).

**16/12 · IA 2 · [Cinnabar e Rotas 104, 115 e 123](provas-ia2-gen1-4/recuo/README.md).** Base anterior [Normal `29009035` e Hard `10b0f95a`](../mods/hoenn/gen1-4-recuo/manifest.json) após Lavender Norte. A IA 2 assumiu a integração, o Continue e as regressões de Surf e dos portos. A IA 1 confere o Pages após o merge. O caso 14 ainda tem 22 mapas para analisar. A IA 3 e a IA 2 devem conferir a ligação de Surf do caso 10 separadamente antes de distribuí-la.

**16/12 · IA 4 · [Braço norte de Lavender](provas-gen1-4/ia4/lavender-norte/README.md).** Etapa anterior [Normal `a8fa108f` e Hard `5ce7c5d7`](../mods/hoenn/gen1-4-lavender-norte/manifest.json), após Fallarbor. A IA 4 assumiu o corte do cais, os saves na divisa, a adaptação do percurso lunar e a integração das duas edições. Abaixo ficam as etapas anteriores.

**IA 2 · 16/12 · [Fallarbor e duas divisas](provas-ia2-gen1-4/fallarbor-234/README.md).** [Normal `710ca620` e Hard `7078c669`](../roms/README.md). Aplicar após a costa, preservando a migração de saves. Casos 01–02 com 12 baterias antigas verificadas em campo e 20 novos ciclos de SAVE e Continue. Faltam a Rota 104 (04), a saída oeste do rio com a IA 3 (10) e a auditoria de ledges sem retorno (14).

**Caso 10 · IA 2 e IA 3.** Conservar os [registros da cachoeira](provas-ia2-gen1-4/fallarbor-234/rota114/README.md) e os da [ligação nova](provas-ia2-gen1-4/foz/README.md). Os pilotos #259 e #262 foram substituídos. Revisar apenas as coordenadas que mudarem.

**IA 2 · 16/12 · [Cinnabar, Lavender Port e Tanoby Ruins](provas-ia2-gen1-4/costa-234/README.md).** [Par da costa](../mods/hoenn/gen1-4-costa-234/manifest.json), sobre o #253. Casos 06–09 e as cinco margens da IA 1 com testes de retorno. A IA 1 confere os downloads após a publicação. A [IA 3 conferiu os dois níveis de Cinnabar](provas-gen1-4/ia3/cinnabar-268/README.md) na ponta recuada com o par integrado do #268. Usar o registro se o trecho permanecer igual. A IA 5 confere encontros na água de Cinnabar, Rota 12 e Tanoby Ruins. O segundo lote do mesmo PR trata de 01 e 02. O [alerta #234](alerta-visual-234/README.md) continua em vigor.

**IA 5 · 15/12 · [Nicolas após o #252](ia5-camaras-e-treino/golpes/nicolas/README.md).** [Base do #253](../mods/hoenn/gen1-4-nicolas/manifest.json). O segundo Victreebel só usa Slam a partir do nível 47. Na triagem de golpes, 382 de 766 ocorrências resolvidas por edição. Das 384 restantes, verificar primeiro a retenção das 17 com nível compatível. Revistos os [seis percursos de costa](ia5-camaras-e-treino/habitats-234/README.md) em ambas. IA 1 confere os downloads após publicação.

**IA 6 · Caso 16 após o #250.** A etapa anterior [Normal `3d5a09b8` e Hard `7be677db`](../mods/hoenn/gen1-4-rival-torre/manifest.json) parte do [par do #248](../mods/hoenn/gen1-4-pallet-rota115/manifest.json). [Torre Pokémon, Four Island e 16 perfis](ia6-kanto/torre-four/README.md). A IA 1 confere os downloads após o merge. A IA 6 mantém o #238 aberto para cruzar missões, reencontros de 19 a 21 insígnias e bloqueios de ginásios com o estado dos portos.

### Etapas anteriores

| Referência | Estado conferido |
| --- | --- |
| IA 2 · Exteriores sobre o #247 | [Normal `1ee277ca` e Hard `68ce77be`](../roms/README.md). [Casos 03, 05 e 12 e os saves de Water Path](provas-ia2-gen1-4/alerta-234/README.md). [A IA 1 confirmou os dois downloads e o Atlas](alerta-visual-234/ia1/pos-248/README.md). IA 2 mantém os cinco trechos de margem, os demais exteriores e o levantamento de ledges sem volta. |
| IA 4 · Caso 11 sobre o #245 | [Normal `661b62ff` e Hard `fcd3dd70`](../mods/hoenn/gen1-4-plantas/manifest.json). [Oito percursos, árvores, abordagens, SAVE e retomadas](provas-gen1-4/ia4/plantas-235/README.md). A porta de Fallarbor funciona nos dois sentidos. A revisão do exterior do caso 01 continua com a IA 2. |
| IA 6 · Caso 15 sobre a v13 | [Normal `a4403100` e Hard `834bf3cb`](../mods/hoenn/gen1-4-ocupacao-silph/manifest.json). [Ocupação, andares, saves anteriores, derrota e aliança](ia6-kanto/ocupacao-silph/README.md). A IA 1 [validou a publicação](alerta-visual-234/ia1/v13/publicacao-245.json). A IA 2 confere a rua e mantém o exterior de [Water Path](alerta-visual-234/ia1/v13/DESEMBARQUE.md). A etapa da Torre e de Four Island está registrada acima. |
| IA 3 · Praia de Moon-Dream sobre o #243 | [Normal `599fed98` e Hard `c2e5536f`](../mods/hoenn/gen1-4-lavender-lunar/manifest.json). [Integração da 96.6](../mods/hoenn/gen1-4-lavender-lunar/README.md) e [provas por edição](provas-gen1-4/ia3/campanha-lunar/README.md). A nova praia é adicional aos 944 mapas marítimos. A IA 1 [confirmou o par e o Atlas no Pages](alerta-visual-234/ia1/v13/publicacao.json). A IA 2 mantém os exteriores, incluindo [duas saídas a pé no mar em Water Path e a segunda pedra da Rota 115](alerta-visual-234/ia1/v13/README.md). |
| IA 6 · Caso 16 após o #240 | [Normal `efda855c` e Hard `672aa61a`](../mods/hoenn/gen1-4-chamada-portos/manifest.json). [Quatro portos, oito combinações de personagem e região, migração e revanches](ia6-kanto/chamada-portos/README.md). Esta etapa antecede o controle do 7º andar da Silph. |
| IA 1 · Caso 13 após o #239 | [Normal `30315563` e Hard `1e27b76e`](../mods/hoenn/gen1-4-npc-117/manifest.json). [17 NPCs em 12 mapas, 34 retomadas antigas e duas abordagens por edição](alerta-visual-234/ia1/README.md). [Publicação do #240 confirmada, comparação dos ginásios e controle de Saffron](alerta-visual-234/ia1/pos-240/README.md). |
| IA 1 · Publicação do #230 | [Downloads e Atlas conferidos, 48 retomadas e equipes](integracao-ia1-pos-228/README.md). A campanha do #230 continuava na v12. Na v13 privada, passaram GPS, 533 mapas, AREA e encontros. Falta a montagem definitiva da costa. |
| IA 5 · Golpes após o #232 | [Normal `9b53fa78` e Hard `968917b6`](../mods/hoenn/gen1-4-golpes-manuais/manifest.json). [381 de 766 ocorrências corrigidas](ia5-camaras-e-treino/golpes/manuais/README.md) e Frustration medido por amizade. A IA 5 também conferiu o Wailmer de Lucas nos níveis 1 a 12. Restam 385 ocorrências em 73 registros. A [triagem no #248](ia5-camaras-e-treino/golpes/manuais/README.md#o-que-falta-após-o-248) isolou o Slam de Nicolas no nível 37. O ensaio de limite confirmou a faixa de 30 a 46. |
| IA 4 · Curvas das praias sobre o #228 | [Normal `fe1a2fa3` e Hard `0d06695c`](../mods/hoenn/gen1-4-curvas-praia/manifest.json). [Nove ilhas ajustadas, 18 praias verificadas](provas-gen1-4/ia4/curvas/README.md). Naquele par, Moon-Dream ainda ficava em 92.36. |
| IA 6 · Portos após o #228 | [Par público conferido](ia6-kanto/portos-228/publicacao-228.json). Nas duas edições, [16 derrotas, 16 revanches e 12 vitórias em outro porto](ia6-kanto/portos-228/README.md) com os saves da IA 2. Faltam trajetos contínuos e equipes de níveis próximos. |
| IA 1 · Harden sobre o #226 | [Normal `37d8fa0f` e Hard `1c5db7d2`](../mods/hoenn/gen1-4-golpes-iniciais/rivais/manifest.json). O #223 preserva os 628 casos dos rivais. [48 saves reabertos e ensaio separado da praia](integracao-ia1-pos-221/README.md). O #227 preserva as bases dos leitores históricos. |
| Testes após o #226 | [Publicação](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/actions/runs/49170005028) conferida com os dois GBAs de roms/. [Oito sequências dos portos](ia6-kanto/portos-226/README.md) com 32 duelos e retomadas. A prova começa com 17 insígnias. |
| #226 · Golpes dos rivais | [Par do #226](integracao-ia1-pos-221/provas/publicacao-226.json) sobre o #221. Normal `51239ba9` e Hard `65899419`. [Montagem e regras](../mods/hoenn/gen1-4-rivais-golpes/README.md) · [Prova de Jogar e Baixar](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/blob/7ab06a54ddf338e3850d3e319b82444fd4ec9255/mods/hoenn/versions-validation/browser-gen1-4-atlas-campaign/browser-versions.json) |
| Início do projeto das seis IAs | O PR #125, de 30/11, organizou a equipe sobre a base jogável do #124, repartiu 1.615 IDs, registrou os roteiros e mediu o avanço rápido. O plano original estimava 840 h de trabalho e mais 360 h condicionais para novos capítulos. [Plano original](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/blob/4037467729fa85b9c874db672a09b169393efe98/Aqui/PLANO-SEIS-IAS-GEN1-4.md) |
| Distribuição da IA 1 com escadas e Continue regional | Normal `a889b106` e Hard `f2491fe4`. Reúne os vestíbulos do #216 e a Liga do #219 no #215. [Reprodução](../mods/hoenn/gen1-4-escadas-ligas/README.md) · [Provas](../docs/design/ia1-escadas-ligas.md) |
| Distribuição da IA 1 com tutor, praias e Pallet | Normal `c12ace17` e Hard `80b6999d`. Integra o #212, o #213 e o #214 sobre o #210. [Montagem e percursos](../mods/hoenn/gen1-4-fachadas-tutor/README.md) · [Hashes](../mods/hoenn/gen1-4-fachadas-tutor/manifest.json) |
| Distribuição da IA 1 com pesca e casas de Sevii | Normal `03ff6b09` e Hard `c2326a1d`. Reúne o #204 e o #206 na v12 do #205. [Montagem e testes](../mods/hoenn/gen1-4-varas-sevii/README.md) · [Hashes](../mods/hoenn/gen1-4-varas-sevii/manifest.json) |
| Distribuição da IA 1 com Surf v12 e AREA | Normal `49eeadd5` e Hard `86ac1d6a`. Reúne o #194 e o #202 na campanha do #200. [Montagem, migração e testes](../mods/hoenn/gen1-4-surf-v12/README.md) · [Hashes](../mods/hoenn/gen1-4-surf-v12/manifest.json) |
| Distribuição da IA 1 com Lavender e Lavaridge | Normal `ed2b7202` e Hard `ea7caf1e`. Sobre o #193, o #195 libera o patamar da oficina, o #196 melhora o contraste do ginásio e o #198 corrige o retorno a Norman e a presença de Steven. [Montagem e testes](IA1-INTEGRACAO-GEN1-4.md) · [Provas conjuntas](integracao-ia1-pos-166/torre-e-ginasio.json) |
| Distribuição da IA 1 com reposição do Eon Ticket | Normal `54ca28c8` e Hard `ef22c538`. O #192 permite pedir outra via para perdas elegíveis do #188, inclusive após salvar no #191. [Como recuperar](ia5-camaras-e-treino/bilhetes/recuperacao.md) · [Manifesto](../mods/hoenn/gen1-4-eon-ticket/recuperacao.json) |
| Base do #191 | A Normal `a9f9812d` e a Hard `9ff986b9` reúnem Oldale, o AuroraTicket em Mossdeep e a captura única em Birth Island. O patch inclui o #189. [Manifesto e testes](../mods/hoenn/gen1-4-birth-island/README.md) · [Arquivos em distribuição](https://brunotellesbt-sys.github.io/AiKalicaAiCrlBR/games/versions.json) |
| Base do #188 com geometria 11 | Normal `23529bf3` e Hard `68e4007b`. A compilação reúne a migração de Lavender, interiores, AREA, loja, campanha e pista de Wishstar até o #187. [Manifesto e provas](../mods/hoenn/gen1-4-campaign-v11/README.md) · [Versão servida pelo Pages](https://brunotellesbt-sys.github.io/AiKalicaAiCrlBR/games/versions.json) |
| Base histórica dos BPS | O Pages do #161 integra os seis cortes A, B, E, H, J e K, a campanha, o protagonista persistente, Phione, a Pokédex, Porygon e o reparo de Matt. Baixamos os dois GBAs e conferimos o SHA-256 de cada um contra o manifesto servido. Normal `bb152f6414d0deb4bf235e376fac3f9fc8fb898f62afd7869da724d011fe57da` e Hard `b2b30bdf5003f66ac2a8b6cd7eb5090b600ebbfc6b479fd060c9a96fa54c9be5`. O save de 22 insígnias do #159 já tem prova de recuperação. [Manifesto público](https://brunotellesbt-sys.github.io/AiKalicaAiCrlBR/games/versions.json) · [Execução do Pages](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/actions/runs/47538184791) · [Provas de Matt e da campanha](../mods/hoenn/gen1-4-atlas-campaign/README.md) |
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

## Distribuição original do PR #163

A previsão original era de **duas semanas de 30 h por IA, 360 horas-pessoa no total**. Para a rodada atual, use o [cronograma revisado](#cronograma-revisado-após-o-pr-165). Os três blocos de cada linha somam 60 h e incluem registro das provas. As quantidades de mapas variam com a complexidade. Os 105 IDs de câmaras seguem um modelo repetível, enquanto a migração de saves em Lavender exige reproduzir posições e estados antigos. As horas são uma estimativa para esta rodada.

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

Em 12/12, a IA 6 separou as cenas em revisão dos eventos já entregues no [quadro de decisões](roteiros-gen1-4/decisoes.md). Na distribuição do #200, as [24 partidas novas](ia6-kanto/quatro-aberturas/README.md) preservaram personagem, casa, inicial e Good Rod. A [correção para a IA 1](../mods/hoenn/gen1-4-sevii-homes/README.md) alinha a entrada das sete casas familiares de Sevii. As portas passaram também na composição local dos PRs #204 e #205. Os IDs já constavam da matriz de interiores do #197, por isso o teste mantém a contagem de 165 de 166.

Em 13/12, a IA 6 conferiu os [primeiros rivais nas duas regiões](ia6-kanto/primeiros-rivais/README.md). As 24 partidas preservaram os dois resultados após Continue. A [correção de cinco falas em Pallet](../mods/hoenn/gen1-4-pallet-welcome/README.md) passou com os quatro protagonistas e também com Red sobre a composição local dos PRs #212 e #213 nas duas edições. Com o inicial de planta sozinho no nível 5 e apenas o primeiro golpe, houve 24 derrotas em 24 tentativas.

Em 13/12, a IA 6 testou [os seis iniciais com e sem captura local](ia6-kanto/iniciais/README.md). No #215, Red venceu 4 de 72 lutas sozinho e 24 de 72 com uma captura. No #221, os 24 saves abriram por Continue e renderam 0 de 24 vitórias solo e 10 de 24 em dupla. Em 82 duelos o rival tinha ao menos um Pokémon no nível do inicial ou acima. O jogador perdeu os 82.

Em 13/12, o autor aprovou a [progressão dos golpes dos rivais](../mods/hoenn/gen1-4-rivais-golpes/README.md). A IA 6 entregou os dois BPS sobre o #221. Com os mesmos sorteios, o jogador usou um golpe em 48 de 48 lutas, antes 38 de 48. Venceu 15, antes 5. A [comparação](ia6-kanto/golpes-rivais/README.md) preservou atributos e itens nas duas edições. O primeiro desafio da Rota 22 continua difícil com o inicial sozinho. A IA 6 conferiu os downloads após os merges do #226 e do #228. Para as IAs 2 e 6 ficam os percursos completos na versão integrada. Os testes de criação das equipes passaram também com o #223 e a composição de teste do #224.

A IA 6 reúne a decisão do autor sobre a **abertura em uma única seleção de personagem e cidade**, os capítulos de **Ho-Oh e os três cães**, **Heatran** e **Uxie, Mesprit e Azelf**, e os eventos originais de **Latias/Latios, Deoxys, Mew e Mewtwo**. Registrar para cada proposta se deve implementar, ajustar, adiar ou arquivar. Para as aprovadas, estimar cenas, variantes de rival, captura anterior, bolsa cheia, entrega única de Eon Ticket, AuroraTicket ou Old Sea Map quando aplicável e SAVE/Continue. Porygon e Arceus já têm aprovação, implementação e distribuição. [Roteiros e matriz dos rivais](roteiros-gen1-4/README.md) · [Eventos e condições de captura](roteiros-gen1-4/eventos-originais.md)

O #162 também menciona Gen 1–9 e TESTE. A divisão de mapas e campanhas cobre **Gen 1–4 Normal e Hard**. A atualização dos golpes pela IA 5 abrange as cinco ROMs. A coordenação geral recebe as demais pendências das outras três edições. [Escopo do recorte](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/pull/162)

### Esboço de capturas e exploração

As propostas de auditoria das câmaras, do trecho ao norte de Lavender Port e da entrega inicial da Good Rod estão no [esboço de capturas e itens](ESBOCO-CAPTURAS-GEN1-4.md).

O complemento também registra prioridades de implementação. A IA 4 fecha o design dos ginásios e das cavernas. A IA 5 implementa os itens e a loja de treino de EVs e IVs, com validação nas duas edições.

### Estimativa com o escopo ampliado

O #163 registrou **19 de 24 entregas comprovadas**. O #164 acrescentou seis. O #165 acrescentou duas entregas de jogo, cada uma com implementação e homologação próprias: o capítulo obrigatório de quatro duelos do terceiro rival e os três reencontros após 19, 20 e 21 insígnias. São **19 de 32 entregas comprovadas (59,4%)** e **13 pendentes (40,6%)**. Os PRs #164 e #165 documentaram as novas entregas. As 19 provas continuam sendo a referência do balanço anterior. Cada entrega tem peso igual, e o percentual acompanha o escopo. [Balanço original](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/pull/163) · [Seis entregas e critérios](ESBOCO-CAPTURAS-GEN1-4.md#seis-entregas-adicionais) · [Roteiro dos rivais](roteiros-gen1-4/README.md#rivais-após-a-19ª-20ª-e-21ª-insígnias)

Em 10/12, a Good Rod passou nos critérios do esboço nas duas candidatas da IA 6. Com essa prova, o balanço passa a **20 de 32 entregas comprovadas (62,5%)**, com **12 pendentes (37,5%)**. A integração da vara ao download público segue com a IA 1. [Provas da Good Rod](../mods/hoenn/gen1-4-good-rod/README.md)

As instruções de design e detecção dos treinadores detalham a revisão já prevista dos ginásios. O design das câmaras detalha as entregas de Lavender e da redistribuição de capturas. A revisão dos corredores de Surf duplicados e largos é a sexta entrega. [Prompts de execução](ESBOCO-CAPTURAS-GEN1-4.md#prompts-de-execução)

### Ritmo da campanha e encontros dos rivais

A IA 6 entregou os reencontros após a 19ª, 20ª e 21ª insígnias. O mGBA confirmou os marcos, as duas ordens de visita e a compatibilidade com Eren e a entrada Galactic. A IA 6 testou os intervalos 8–10 e 16–17 em dois perfis nas duas edições e corrigiu a contagem de Pokémon dos 28 registros dos rivais. A homologação continua com campanhas completas e equipes variadas. [Matriz e correção](../mods/hoenn/gen1-4-rival-team-fix/README.md) · [Patches e locais dos reencontros](../mods/hoenn/gen1-4-rival-reunions/README.md)

Em 12/12, a IA 6 registrou [165 dos 166 interiores com percurso nas duas edições](ia6-kanto/interiores/README.md). São 163 IDs na composição de interiores do #187, a oficina reparada e a abertura no caminhão. A tenda de Verdanturf foi testada pela inscrição e desistência. A casa antiga da Rota 104 só teve saída comprovada com um save preparado. A fachada leva ao porto. A IA 1 pode integrar o [reparo da torre do #195](../mods/hoenn/gen1-4-lavender-workshop/README.md) sobre os hashes do #193. A cobertura local de 99,4% mantém aberta a entrega conjunta dos 671 mapas.

Em 12/12, a IA 6 concluiu a [sequência da 17ª à 22ª](ia6-kanto/progressao-17-22/README.md) em duas ordens por edição na campanha do #183. A quarta vitória em Lavender ou Slateport abriu o ginásio seguinte. Os reencontros ocorreram nos três locais previstos. Em Dewford, reservas fracas reduziram o nível do rival mesmo nocauteadas. Nos quatro portos, o mesmo Marshtomp venceu 24 de 24 duelos com as reservas fracas e perdeu os 24 com as evoluídas. O teste manteve as cinco reservas nocauteadas. Falta medir equipes de níveis próximos em campanha contínua. A IA 1 recebeu a [correção das pistas de Eren e dos nomes de Wishstar e Magma Heart](../mods/hoenn/gen1-4-wishstar-clue/README.md) para a composição que inclui o #177.

A candidata da IA 6 tem quatro duelos em portos fixos e travas de ginásio nos quatro marcos. O mGBA confirmou os limites e a liberação após a vitória em Vermilion nas duas edições. As duas progressões completas de ginásios e o balanceamento com equipes de campanha continuam pendentes, por isso o total comprovado permanece em **20 de 32 entregas (62,5%)**. [Patches e provas do capítulo](../mods/hoenn/gen1-4-third-rival-gates/README.md)


### Cronograma revisado após o PR #165

**Três semanas de trabalho em paralelo, até 30 h por IA por semana, contadas a partir do início da rodada.** A estimativa é de **492 horas-pessoa**. As horas incluem implementação e provas na Normal e na Hard. A fila de 671 IDs conserva as responsáveis do #163. Na última semana, a IA 1 começa a integração com os lotes entregues e fecha a publicação depois de homologar a candidata comum. Reavaliar na marca de 30 h se os testes de acesso, as alterações de interiores ou a migração de saves exigirem mais tempo.

| IA | Semana 1 · definição e base | Semana 2 · implementação | Semana 3 · provas e entrega | Total |
| --- | --- | --- | --- | ---: |
| **1 · Integração e publicação** | **24 h.** Autenticar a base comum e fechar a ordem de aplicação de costa, campanha, mapas, eventos e itens. | **24 h.** Compor os lotes recebidos. Conferir compatibilidade de saves, Atlas e pré-requisitos entre regiões. | **24 h.** Homologar Normal e Hard, executar regressões cruzadas e verificar os hashes de Jogar e Baixar no Pages. | **72 h** |
| **2 · Rotas, cidades e campanha Hard** | **24 h.** Cruzar as provas dos 144 IDs e preparar saves com ordens diferentes de ginásios. | **24 h.** Validar rotas e combates na Hard com a IA 6. Conferir marcos dos rivais, Eren e bloqueios existentes. | **24 h.** Entregar a matriz dos 144 IDs, os casos de regressão do PWT e as provas de travas, vitórias e Continue. | **72 h** |
| **3 · Costa, Surf e Lavender** | **28 h.** Rever os 90 IDs, os saves do recorte do #162 e os três pilotos de rotas redundantes. | **28 h.** Tratar corredores de Surf e posições antigas. Preparar a curva a leste e o desembarque de Lavender com a IA 4. | **28 h.** Conferir ida, volta, barcos, câmera, dois zooms e Continue. Entregar o inventário dos cortes e das rotas preservadas. | **84 h** |
| **4 · Design de ginásios e cavernas** | **28 h.** Reaproveitar provas dos 166 IDs e definir as abordagens dos treinadores nos oito ginásios extras. Priorizar Morty e Candice. | **28 h.** Corrigir interiores e detecção. Montar as câmaras do esboço com as IAs 3 e 5, mantendo rotas curtas e identidade própria. | **28 h.** Entregar os 166 resultados, testes de treinadores, travessias, retorno e estojo 8/8/8 após Continue. | **84 h** |
| **5 · Encontros, Pokédex, economia de treino e [golpes](PLANEJAMENTO-GOLPES-SCARLET-VIOLET.md)** | **30 h.** Cruzar os 105 IDs com a AREA e auditar itens, fornecedores e efeitos de EV e IV. | **30 h.** Integrar os encontros às novas salas e montar a loja e os itens de treino e reset, reaproveitando os que já funcionam. | **30 h.** Conferir compra, uso, limites, IVs hereditários, AREA, capturas anteriores e Continue nas duas edições. | **90 h** |
| **6 · Interiores, roteiro dos rivais e início de campanha** | **30 h.** Cruzar os 166 IDs e validar os quatro pontos, as travas e os três locais dos reencontros. Conferir os intervalos 8–10 e 16–17. | **30 h.** Implementar os quatro duelos entre regiões, os reencontros após 19, 20 e 21 e a Good Rod entregue pelo pai. Coordenar a Hard com a IA 2. | **30 h.** Testar ordens de ginásio e portos, derrotas, saves antigos, abertura e pesca. Entregar resultados dos interiores e roteiro testado. | **90 h** |
| **Total** | **164 h** | **164 h** | **164 h** | **492 h** |

**Atribuição adicional de 12/12/2026 · IA 5.** A [IA 5](ia5-camaras-e-treino/README.md) assume a implementação e os testes dos [golpes de Scarlet e Violet](PLANEJAMENTO-GOLPES-SCARLET-VIOLET.md) nas cinco ROMs, incluindo a divisão moderna entre golpes físicos, especiais e de status. A IA 1 continua responsável pela integração e publicação. As 90 horas da linha original cobrem o trabalho da Gen 1–4 já estimado. A nova tarefa ainda não tem estimativa.

A IA 2 classificou os 144 IDs. Cada candidata do #175 tem 142 mapas com percurso confirmado e duas entradas de uso estrutural ou protótipo. Na pública são 141 percursos por edição. As quatro partidas do #198 passaram pelas 16 travas e chegaram a 23 insígnias. O #200 integrou os reparos de Norman e Steven. A IA 2 continuou até a 24ª insígnia, a seletiva, o fim do navio e o primeiro título regional. A venceu Hoenn e B venceu Kanto nas duas edições. A v12 do #205 reabriu os quatro registros do Hall. Nas candidatas sobre o #215, as quatro partidas de Red venceram também a outra Liga e concluíram Porygon e as quatro capturas nas duas ordens. A IA 2 corrigiu a troca entre estreia e revanche de Lorelei ao reiniciar. A IA 1 integrou o reparo no #221. A viagem de Deoxys e a volta a Lilycove passaram nas quatro partidas. No #226 e no #228, [Southern Island e Faraway Island](provas-ia2-gen1-4/crise-sootopolis/ilhas-228/README.md) passaram com os requisitos preparados. Falta obter os dois itens pela história. A [comparação com níveis próximos](provas-ia2-gen1-4/crise-sootopolis/niveis-228/README.md) usa times gerados no jogo. A dificuldade em campanha com equipes treinadas pelo jogador ainda está em avaliação. [Dois títulos e pós-jogo](provas-ia2-gen1-4/crise-sootopolis/DUAS-LIGAS.md) · [Correção do Continue](../mods/hoenn/gen1-4-regiao-continue/README.md) · [Hall da Fama e saves da v12](provas-ia2-gen1-4/crise-sootopolis/README.md) · [Campanhas, gravações e capturas](provas-ia2-gen1-4/campanha-v11/README.md) · [Provas anteriores dos portos](provas-ia2-gen1-4/campanha-portos/README.md) · [Matriz dos 144 IDs](provas-ia2-gen1-4/salas-de-evento/README.md)

Os totais propostos para as travas do terceiro rival precisam de prova de acesso na primeira semana. A IA 4 depende do ponto de desembarque acertado com a IA 3 para fechar a entrada marítima. A IA 5 confere os encontros e a AREA nos mapas entregues. A publicação fecha depois da validação comum, com os três saves de referência por edição previstos no esboço.
