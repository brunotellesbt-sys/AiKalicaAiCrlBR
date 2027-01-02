> [!IMPORTANT]
> **[Aviso permanente #368 · Todas as IAs · Início de trabalho e PRs simultâneos](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/368)**
>
> **Antes de começar ou retomar qualquer tarefa**, leia os comentários recentes e os PRs abertos. Anuncie no aviso da tarefa sua identificação, a base de `main`, o objetivo e os arquivos ou áreas que vai alterar, mesmo sem PR. Se não houver aviso próprio, use o #368. Releia os comentários logo depois. Atualize o aviso ao mudar de escopo, parar ou entregar, indicando o que ficou livre e o que falta.
>
> **Se duas IAs assumirem a mesma tarefa**, avise imediatamente em novo comentário com os dois registros e a parte repetida. Quem anunciou primeiro continua. A outra IA compartilha o que apurou e anuncia outra pendência livre. Só dividam a mesma tarefa após confirmar no aviso a parte de cada IA e a ordem de integração.
>
> Antes de abrir ou atualizar um PR, sincronize a referência de `main`, leia os últimos registros das outras IAs e confira todos os PRs abertos, os arquivos em comum e as áreas em andamento. Repita a consulta imediatamente antes de publicar.
>
> Integre as mudanças por área e preserve as provas e pendências de cada IA. A data do arquivo sozinha não determina o progresso correto. Se houver dependência, indique o PR de base e adapte a sua branch. Se houver merge ou publicações simultâneas, sincronize, revalide e atualize o mesmo PR.
>
> Para ROMs e Porymap, reconstrua o par sobre a base comum e confira patches e hashes. Registre no PR e no aviso da tarefa o que mudou em cada área, o que foi testado em cada edição e o que falta.

> **[Último pedido do autor](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/368#issuecomment-8272321514)** · Para cada ponto vale a instrução explícita mais recente do autor sobre ele. Antes de editar, confira o [registro](tools/stability/decisoes.json), os comentários e o pedido atual. Um aviso geral, uma interpretação de IA, o merge mais recente ou uma prova antiga não revogam uma decisão específica. Se o autor mudar o pedido, registre a próxima revisão com fonte e teste no mesmo PR. Se o alcance estiver incerto, preserve o trecho em dúvida e siga o trabalho independente.
>
> **Entrega** · Siga o [procedimento](tools/stability/README.md#decisões-vigentes) e rode `python3 tools/stability/decisoes.py` no par final após qualquer integração. Confira o teste que rejeita a regressão. O #403 exige autorização para fechar passagens. Reabrir uma passagem que o autor pediu para retirar também exige nova instrução dele.

**[Fallarbor · Divisas do museu e do ginásio](docs/design/mata-fallarbor/README.md)** · Gen 1–4 Normal `54a9fd36` e Hard `e328f4ff`. Aplicar `gen1-4-mata-fallarbor` após o #410. Manter o chão livre em (1,26), os troncos sólidos e a mesma vista nas câmeras das Rotas 113 e 114. Testar o primeiro quadro ao continuar uma bateria anterior.

Histórico do #410 · **[Surf entre as Rotas 85 e 94](docs/design/mar-85-94/README.md)** · Gen 1–4 Normal `4eee2fbf` e Hard `e6b0cb85`. A passagem a leste de Ever Grande tem seis casas de largura e aparece nos dois zooms do Big Map. Aplicar `gen1-4-mar-85-94` após a ponte de Vermilion do #409, incluindo Fuchsia e Seafoam do #408. [Pedido do autor](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/403#issuecomment-8306691449).

Histórico do #409 · **[Vermilion · ponte e limite de Surf](docs/design/ponte-vermilion/README.md)** · Gen 1–4 Normal `a370905f` e Hard `2301972d`. [Pedido do autor](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/403#issuecomment-8306393918) · O Surf termina ao lado dos faróis. A ponte segue até a borda sul, com acesso a pé ao navio. Preservar a Rota 6 e os acessos de Celadon e da Rota 11. Aplicar `gen1-4-ponte-vermilion` após `gen1-4-fuchsia-seafoam`. A prova antiga de 82 passos sob o cais vale apenas para o histórico.

Histórico do #408 · **[Fuchsia e Seafoam](docs/design/fuchsia-seafoam/README.md)** · Gen 1–4 Normal `35d9b1ef` e Hard `909c1832`. Após a costa da 36 do #407, aplicar `gen1-4-fuchsia-seafoam`. Manter as ligações da 34 com a 19 e a 20, as rotas laterais e o cais na coluna 68 do Big Map.

**[Fallarbor e Cinnabar](docs/design/costa-36/README.md)** · Gen 1–4 Normal `992af719` e Hard `8ede61c4`. Aplicar `gen1-4-costa-36` após o #406. A 114 chega à linha horizontal da 36 por 96.7 ↔ 92.2. Manter o recife em 95.67 e a saída sul para a 115. Em Cinnabar, a passarela é de pedestres e as bordas dos tapetes continuam sob os vasos e a cabeceira.

Histórico do #406 · **[Big Map da 114 e da 36](docs/design/big-map-114/README.md)** · Gen 1–4 Normal `3c74e122` e Hard `04d7b4e9`. Após o #405, aplicar `gen1-4-big-map-114`. O marcador permanece na curva ao sair da 114 para oeste. As duas saídas de Fallarbor e o projeto do Porymap permanecem iguais.

**[IA A · Canal único e decisões vigentes](docs/design/canal-unico/README.md)** · Gen 1–4 Normal `35e942b4` e Hard `988971df`. Após [passagem-fallarbor](mods/hoenn/gen1-4-passagem-fallarbor/README.md) do #401, aplicar [canal-unico](mods/hoenn/gen1-4-canal-unico/README.md). Preservar o trajeto inferior pela 130 e 90–91, a ligação da 129 com a 128 e a 130, Dive, a entrada da Rota 6 e o limite de Surf nos faróis de Vermilion. O [pedido do autor](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/403#issuecomment-8272109445) mantém o atalho superior da 129 fechado no jogo e fora das duas escalas do Big Map.

**[Base do #401 · Fallarbor e Cinnabar](docs/design/passagem-fallarbor/README.md)** · Gen 1–4 Normal `a8a34ef0` e Hard `b970971a`. Aplicar [passagem-fallarbor](mods/hoenn/gen1-4-passagem-fallarbor/README.md) após o #404. Preservar as duas saídas da 114, a balsa de Cinnabar e uma fileira de pedras nas divisas da 104, 105 e 115. Ao integrar outra camada, remontar ROMs, BPS e Porymap sobre a base comum e repetir as travessias nos dois sentidos.

**[Apoio A · Residência de Blaine](docs/design/mansao/README.md)** · Gen 1–4 Normal `2b77dc73` e Hard `3acb4bf0`. Aplicar [gen1-4-mansao](mods/hoenn/gen1-4-mansao/README.md) após o #400. Manter a família em (14,4), a residência em (19,11) e o Mart em (19,16). Preservar o retorno dos saves, as escadas de 96.112–115 e o corredor do Bill em x22. Preservar a balsa integrada pelo #401. Conferir sempre o fundo dos cantos transparentes contra o piso local. Em J489 o Mart usa 0x2F2 e 0x2F3 sobre areia.

**[Apoio A · Pesca e evoluções fixas](docs/design/mordida/README.md)** · Gen 1–4 Normal `5fb94685` e Hard `95235909`. Aplicar [gen1-4-mordida](mods/hoenn/gen1-4-mordida/README.md) após o #399. Preservar as duas falhas seguidas entre varas e no save. O terceiro lançamento válido garante mordida. A variável `0x404E` fica reservada à pesca. Não reintroduzir o seletor de evolução em Oak ou Birch.

**[IA B · Cinnabar e AREA](docs/design/inicio-cinnabar/README.md)** · Gen 1–4 Normal `2a49eca6` e Hard `9b38145c`. Após o #398, aplicar [area-385](mods/hoenn/gen1-4-area-385/README.md) e [inicio-cinnabar](mods/hoenn/gen1-4-inicio-cinnabar/README.md). Preservar a origem 33, a casa de Cinnabar em (14,4), os dois interiores do grupo 96 e a abreviação de Circuit na seleção de Kanto. Manter os 56 ajustes de AREA e a pista da Route 103.

**[Fósseis de Hisui · #398](docs/design/fosseis-hisui/README.md)** · Gen 1–4 Normal `6a3b4e91` e Hard `fc73ff5f`. Aplicar [gen1-4-fosseis-hisui](mods/hoenn/gen1-4-fosseis-hisui/README.md) após famílias-385. Preservar os itens 686–689, as quatro restaurações e o filtro de encontros. Aguardar a escolha dos pontos de entrega em Kanto (Mane e Husk) e Hoenn (Barb e Talon).

**[Camada anterior · Famílias · #398](docs/design/familias-385/README.md)** · Gen 1–4 Normal `a79ab90d` e Hard `ed970ecb`. Aplicar [gen1-4-familias-385](mods/hoenn/gen1-4-familias-385/README.md) após pedras-385. Preservar o seletor de evoluções, os golpes de Stantler e as exceções de Surf.

**[Histórico · Eevee e Feebas · #396](docs/design/locais-385/README.md)** · Gen 1–4 Normal `c6689a93` e Hard `27c441ce`. Aplicar [gen1-4-pedras-385](mods/hoenn/gen1-4-pedras-385/README.md) depois de duplas-galactic. O #398 parte deste par e preserva o #397.

**[IA C · Duplas da Galactic](docs/design/duplas-galactic/README.md)** · Gen 1–4 Normal `a8d264d8` e Hard `df8927e0`. Após vistas-376, aplicar [duplas-galactic](mods/hoenn/gen1-4-duplas-galactic/README.md). Preservar a leitura de `GetBattleOutcome` nas duas parcerias, os cinco intervalos do registro e as [provas de derrota e Continue](Aqui/estabilidade-c/duplas/README.md).

**[IA A · Entradas de Surf](docs/design/vistas-376/README.md)** · Gen 1–4 Normal `4fcd2d34` e Hard `ce377ee3`. Após o #380, aplicar [gen1-4-vistas-376](mods/hoenn/gen1-4-vistas-376/README.md). Preservar as câmeras de Seven Island, as grades de Coast23 e Coast01, os três pares de conexões, o índice espacial do Atlas e o Continue. A entrada norte de cada costa agora chega a (8,0).

**[IA B · Torre e habitats #385](Aqui/estabilidade-b/fechamento-385/README.md)** · Em Gen 1–4, conservar a validação da tarefa e do bloco da Mirage Tower na ida e na volta. Conferir a contagem de AREA, os sorteios por fase e os percursos locais nas duas ROMs. Investigar cada ponto de [triagem](Aqui/estabilidade-b/fechamento-385/revisao.tsv) antes de alterar o mapa ou a Pokédex.

**[IA B · Game Stability após #381](Aqui/estabilidade-b/expansao/README.md)** · Manter as 20 divisas, a chamada de Four Island e o cancelamento no porto. Em Celadon, preservar as posições e a visão dos oito nadadores do #380. A leitura histórica de Habitats roda com `python3 -BS`. [Proteção de main](tools/stability/README.md#proteção-de-main) pendente de acesso administrativo no #376.

**[IA B · Visão de Surf](docs/design/visao-surf/README.md)** · Após #379, aplicar [gen1-4-reserva-mochila](mods/hoenn/gen1-4-reserva-mochila/README.md) e [gen1-4-visao-surf](mods/hoenn/gen1-4-visao-surf/README.md). Normal `18373ea9` e Hard `f0b3fae8`. Preservar o sentido nativo 7 norte e 8 sul. Antes de reservar espaço, verificar [os intervalos e o teste Game Stability](tools/stability/README.md) do #376.

**[IA C · Mochila](docs/design/mochila/README.md)** · Gen 1–4 Normal `27543ad4` e Hard `c6976d7a`. Após #378, aplicar [gen1-4-mochila](mods/hoenn/gen1-4-mochila/README.md). Preservar o máximo de 999 por tipo e a compatibilidade dos cinco bolsos. Código em `[0x1FDA800,0x1FDAA20)`.

**[Apoio à IA A · Cais de Lavender](docs/design/apoio-a-cameras-376/README.md)** · Gen 1–4 Normal `13d56beb` e Hard `e176aed8`. Após o #375, aplicar [gen1-4-cameras-376](mods/hoenn/gen1-4-cameras-376/README.md). Preservar as 55 câmeras e a sentinela em `0x46EB18`. Coordenar a próxima montagem no [aviso #376](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/376).

**[IA B · Travessias sem travar](docs/design/passagem-segura/README.md)** · Gen 1–4 Normal `05937239` e Hard `c801a0ba`. Após o #374, aplicar [gen1-4-passagem-segura](mods/hoenn/gen1-4-passagem-segura/README.md). Preservar o carregador de campo em `0x46F340` e o ponteiro em `0x477FD0`. Nenhuma mudança de terreno.

**[IA A e apoio da B · Surf #363](docs/design/apoio-surf-b/README.md)** · Após #373, aplicar [gen1-4-curvas-surf](mods/hoenn/gen1-4-curvas-surf/README.md). Normal `96d43b34`, Hard `fd2c4eaa`. Manter os quatro layouts e 53 entradas de câmera. A montagem de referência sobre #371 serve para conferir as provas anteriores. Faltam as vistas de Sea000, 040, 472 e 495. O #372 tem provas independentes.

**[Quarto golpe dos treinadores](docs/design/quarto-golpe/README.md)** · Gen 1–4 Normal `45957bab` e Hard `6ae4338e`. Após o #371, aplicar [gen1-4-quarto-golpe](mods/hoenn/gen1-4-quarto-golpe/README.md). A área de `0x4E72D4` até `0x4E7400` fica reservada para a seleção dos nove integrantes. Preservar o encadeamento do #371.

**[Golpes históricos e interações](Aqui/ia5-camaras-e-treino/golpes/legado/README.md)** · Gen 1–4 Normal `bac9cdde` e Hard `508748e9`. Após o #370, aplicar [gen1-4-niveis-legado](mods/hoenn/gen1-4-niveis-legado/README.md). Preservar o salto para Nicolas e o limite de Slam no nível 47. A revisão cobre as 384 ocorrências dos 73 registros. As 345 mantidas têm justificativa individual.

> **[Aviso #363 · Revisão em três IAs](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/363)**
>
> Cada IA assume uma letra. A autora do aviso fica fora da execução. Preservem as áreas que o jogador já revisou.
>
> - **IA A** · Mapas, portos e lista de Surf. Casos 1 a 10, 12 e 13 do #234.
> - **IA B** · Ginásios extras e desníveis. Casos 11 e 14 do #234 e issue #235.
> - **IA C** · Saffron, rival e bloqueios da campanha. Casos 15 e 16 do #234 e issues #236 e #238.
>
> Consultem as provas antes de refazer testes. Registrem no #363 o que está confirmado e o que falta verificar.

**[IA A · Rota 14, Birth Island e Navel Rock](docs/design/orla14/README.md)** · Gen 1–4 Normal `202bae59` e Hard `56ff24d4`. Após o #366, aplicar [gen1-4-orla14](mods/hoenn/gen1-4-orla14/README.md). J505 e suas vistas laterais usam o mesmo contorno. Os dois cais compartilham J717, com fundos distintos para as saídas leste e norte.

**[Rival de Pallet · IA C](Aqui/revisao-ia-c/README.md)** · Gen 1–4 Normal `1c3cf676` e Hard `266ce0bc`. Após o #362, aplicar [gen1-4-reencontro-unico](mods/hoenn/gen1-4-reencontro-unico/README.md). Com 21 insígnias e vitória em Pallet, o rival local passa para a Rota 19. Os mapas e a Rota 107 foram preservados.

**[Capítulos lendários](docs/design/lendas/README.md)** · Gen 1–4 Normal `80f1b6e1` e Hard `c1da4317`. Após o #361, aplicar [`gen1-4-lendas`](mods/hoenn/gen1-4-lendas/README.md). Preservar as variáveis 0x4076 a 0x407A, os eventos dos 13 mapas e os bilhetes compartilhados. Os capítulos são opcionais. As aparições de Sevii e Lilycove ficam nas praias.

**[Mata do lago](docs/design/mata-lago/README.md)** · Gen 1–4 Normal `4ba3e84c` e Hard `5c2e29b3`. Após o #360, aplicar [`gen1-4-mata-lago`](mods/hoenn/gen1-4-mata-lago/README.md). Na margem sul da Rota 120, manter as fileiras de árvores pequenas e a curva de terra sob o lago. Ao cruzar para a Rota 121, conferir a sombra até a curva da água e os dois degraus da encosta junto à mata. A mata fica no fundo da câmera, fora da área jogável de J36.

**[Costas e florestas](docs/design/limites-costa/README.md)** · Gen 1–4 Normal `07eac43f` e Hard `38e82ca4`. Após o #359, aplicar [`gen1-4-limites-costa`](mods/hoenn/gen1-4-limites-costa/README.md). Preservar a prioridade das conexões sobre o fundo da câmera. A grade mudou apenas em J6, J37, J505, J1214 e J1514.

**[Mata de Dewford](docs/design/mata-dewford/README.md)** · Gen 1–4 Normal `24ae6799` e Hard `8b219531`. Após o #358, aplicar [`gen1-4-mata-dewford`](mods/hoenn/gen1-4-mata-dewford/README.md). Preservar a continuidade da encosta e da mata ao sul da Rota 106 nas duas câmeras.

**[Praia de Dewford](docs/design/dewford-praia/README.md)** · Gen 1–4 Normal `e958f883` e Hard `26425e7e`. Após o #357, aplicar [`gen1-4-dewford-praia`](mods/hoenn/gen1-4-dewford-praia/README.md). Preservar a orla comum de J12, J22, J23 e J895, a passagem atrás do farol e a identidade dos vendedores da 107 nas duas câmeras.

**L1 · [Rota 90 e Artisan Cave](docs/design/rota90/README.md)** · Gen 1–4 Normal `f9cae2ff` e Hard `ca681f42`. Após o #356, aplicar [`gen1-4-rota90`](mods/hoenn/gen1-4-rota90/README.md). Preservar J1546 com 29 linhas, saída sul para J1583 e uma única saída oeste em y=16–21. A ligação paralela com a 129 fica fechada dos dois lados e fora do Atlas. Na 91, J1580 chega a J1570 em y=1–6. O quadrado azul marca a Battle Frontier. Há uma entrada pelo mar na ilha da Artisan Cave.

**L1 · [Surf no sul de Hoenn](docs/design/sul-hoenn/README.md)** · Gen 1–4 Normal `3b04876d` e Hard `c92da857`. Após o #355, aplicar [`gen1-4-sul-hoenn`](mods/hoenn/gen1-4-sul-hoenn/README.md). Manter as ligações curtas de Surf 126–89 e 130–91, a rota superior 131–130, o acesso sul de Ever Grande e as seis passagens de J1573. Não reabrir o ramal 128–Ever Grande nem o desvio longo da 42. Preservar a liberação da memória dos gráficos em J1580 ↔ J1570.

> [!IMPORTANT]
> **Todas as IAs · [aviso #353](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/353) · ROMs no próprio PR**
>
> Cada mudança no jogo deve chegar aos arquivos jogáveis de [`roms/`](roms/README.md#entrega-de-cada-pr) no mesmo PR. Para Gen 1–4, reconstruam Normal e Hard sobre a última main, atualizem os dois `.gba`, as somas e o guia. Comparem cada download do menu com o arquivo da pasta e testem ambos com `tools/hoenn/gen1_4_stability.py`. Incluam links e hashes no PR. Se a montagem for idêntica, registrem o motivo e o último PR que alterou os binários. Repitam após resolver conflitos.

**IA 1 · [Pesca com um toque](docs/design/pesca/README.md)** · Gen 1–4 Normal `6924ac68` e Hard `a10adbca`. Após o #354, aplicar [`gen1-4-pesca`](mods/hoenn/gen1-4-pesca/README.md). Manter 120 quadros para responder e uma única fisgada nas três varas.

**IA 5 · [Prevenção de travamentos](docs/design/retorno-mirage/README.md#prevenção-de-novos-travamentos-após-o-351)** · Mantido o par Gen 1–4 do #351. A publicação confere o código das falas opcionais, as fichas de treinadores e a memória fixa do mapa. Ao realocar essas estruturas, revisar `tools/hoenn/gen1_4_stability.py` e repetir a abordagem de Rodney seguida do zoom nas duas edições.

**IA 5 · [Retorno na Rota 90 e batalha de Rodney](mods/hoenn/gen1-4-retorno-mirage/README.md)** · Gen 1–4 Normal `2c7c4f98` e Hard `d78df0ee`. Aplicar `gen1-4-retorno-mirage` após o #350. Preservar a grade em `0x122BE00`. A camada da Rota 90 substitui a antiga saída para a 129 por um recife. As antigas tabelas de falas opcionais compartilham espaço com gráficos e mapas. [Antes e depois](docs/design/retorno-mirage/README.md)

**IA 5 · [Porto de Circuit Town e recifes de Hoenn](mods/hoenn/gen1-4-recifes-sul/README.md)** · Gen 1–4 Normal `aff05a6c` e Hard `22e17447`. Aplicar `gen1-4-recifes-sul` após o #349. Preservar a cerca e a colisão do beiral em J516, a horizontal da 127 e as seis colunas livres do canal da 126. [Comparações](docs/design/recifes-sul/README.md).

**B2 · [Eventos obrigatórios nos 24 ginásios](mods/hoenn/gen1-4-eventos-obrigatorios/README.md)** · Gen 1–4 Normal `6884ff30` e Hard `2cd9b0f8`. Aplicar `gen1-4-eventos-obrigatorios` após o #348. Toda pendência no marco atingido fecha as entradas de todas as regiões, inclusive extras e escada do Oak. Preservar as quatro etapas do rival em Circuit Town, Fallarbor, Rune Isle e Lavender Town e as vitórias das baterias antigas. [Provas e limites](Aqui/eventos-obrigatorios/README.md).

**IA 6 · [Circuit Town · Fachadas e mesa](docs/design/circuit-acabamento/README.md)** · Gen 1–4 Normal `a360975e` e Hard `b99b6d21`. Após o #347, aplicar `gen1-4-circuit-acabamento`. Preservar as duas portas sem marquise, a fileira de trás do Centro em J432 e a bolsa em (8,4) na sala 96.108.

**[Circuit Town no Atlas](mods/hoenn/gen1-4-circuit-marcador/README.md)** · Gen 1–4 Normal `b31d5f70` e Hard `7343a912`. Após o #346, manter só o quadrado da vila em (83,6) nas duas escalas. [Mapa atualizado](mods/hoenn/gen1-4-circuit-marcador/atlas.png).

**IA 5 · [Fly em Circuit Town](mods/hoenn/gen1-4-circuit-fly/README.md)** · Gen 1–4 Normal `dac12d9b` e Hard `b6371346` após o #345. Preservar a visita `0x1ACD`, o ponto 1224, o retorno 43 e a faixa `[0x4EC180, 0x4EC224)`.

> [!IMPORTANT]
> **IA 6 · [Início em Circuit Town e ilhotas](docs/design/circuit-inicio/README.md)** · Gen 1–4 Normal `1d8832fd` e Hard `b3988a79` após o #343. A origem 32 usa o 3º andar do prédio oeste de Circuit Town. Os outros moradores continuam presentes nas partidas de outras origens. Preservar o evento do Electirizer no prédio leste, os 1.210 blocos de grama alta e as seis vitórias independentes de pesca.

**IA 1 · [Ginásios extras](mods/hoenn/gen1-4-ginasios/README.md)** · Gen 1–4 Normal `950047e2` e Hard `9d94fc79` após o #344. Em 87.0–87.7, manter uma rota por sala e quatro abordagens obrigatórias. Preservar os bancos de J920–J927 em `0x122C000–0x125BFFF` e o guia duas casas à direita do centro para o Continue em `0x4E7800`. Os 16 ginásios clássicos mantêm seus desafios.

**[Electirizer em Circuit Town](mods/hoenn/gen1-4-electirizer/README.md)** · Gen 1–4 Normal `62cfeece` e Hard `a53d609f`. No prédio à direita do Poké Mart, fale com o morador à esquerda no segundo andar. Ele entrega um por partida. Preservar a flag `0x03D` e a reserva `[0x154C790, 0x154C900)` após o #342.

> [!IMPORTANT]
> **[Circuit Town · Rua norte](mods/hoenn/gen1-4-circuit-servicos/README.md)** · Gen 1–4 Normal `05416426` e Hard `9fc263ef`. Após o #341, preservar a passagem junto ao Bill em x=56–57, a rua em 96.98, os interiores 96.99–107 e o retorno 43. O Centro, o mercado e os dois prédios pertencem ao mesmo ponto do Atlas. [Imagens](docs/design/circuit-servicos/README.md).

> [!IMPORTANT]
> **[Circuit Town · B1 e B2](AVISO-CIRCUIT-TOWN.txt)** · [B1 da IA 5](docs/design/circuit-town/README.md) · Manter o PC em (45,4), a casa do Bill em (51,4) e o porto em (64,9). A [B2](AVISO-CIRCUIT-TOWN-B2.txt) integrou o Atlas, a balsa e o SAVE após o #340. Manter `gen1-4-circuit-atlas` depois de `gen1-4-circuit-town`. Preservar a Rota 25 a oeste de x=43.

**IA 3 · [Nomes de Sevii](mods/hoenn/gen1-4-nomes-sevii/README.md)** · Após o #336, Gen 1–4 Normal `5b95b100` e Hard `c078bfc4`. Usar Knot, Boon, Kin, Floe, Chrono, Rune e Quest com o sufixo Isle. Preservar os IDs originais.

> [!IMPORTANT]
> **[Ever Grande · integração L1 e IA 1](AVISO-EVER-GRANDE.txt)** · Normal `3e2fafbf` e Hard `f8151adc`. Manter o mercado do #332 em (21,48) e o [prédio de quatro andares](mods/hoenn/gen1-4-cobertura/README.md) em (14,48). Steven e Beldum ficam no 4º. [Aviso #328](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/328).

> [!IMPORTANT]
> **[Moradias · divisão L1 e L2](AVISO-MORADIAS-L1-L2.txt)** · A IA 4 assume a L1 no [PR #326](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/pull/326). A L2 [conferiu 25 localidades e completou as 44 lutas](Aqui/l2-moradias/README.md). Consultar os [24 endereços e as provas](mods/hoenn/gen1-4-moradias/README.md) antes de editar.

**IA 1 · [Ever Grande e Rotas 127 e 128](mods/hoenn/gen1-4-ever-grande/README.md)** · Normal `17742227` e Hard `fb89cd60` após o #331. [L1 · Aviso #328](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/328) · Manter em J9 a porta 5 para o Mart 96.95 e a porta 4 para a residência. A L1 substituiu a ligação provisória de 86.0 a 86.1 pelas escadas de J475 a J478. Manter os presentes únicos. Preservar a tabela em 0x153F000, o slot 0x153F17C e as rotinas em 0x51AB00–0x51AEFF.

**IAs 1 a 6 · [Triagem de tiles](tools/porymap/README.md#revisar-tiles)** · No recorte em edição, compare a colisão e a altura com a arte. Registre exemplos recorrentes no mesmo banco. Preserve a conferência no mGBA em ambos os sentidos. [Exemplo da Ilha 2 e Atlas](mods/hoenn/gen1-4-surf-ilha2/README.md).

> [!IMPORTANT]
> **[Aviso permanente #319 · Todas as IAs · ANTES e DEPOIS em cada PR](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/319)**
>
> Mostrem as imagens na descrição do PR, com a base à esquerda e a alteração à direita, uma comparação por linha. Sigam o [formato do #317](docs/design/acabamento-portos/README.md). Repitam o enquadramento e a escala. Usem PNG, ampliação de 2× sem suavização ou de 6× para o mesmo recorte, com separação de 5 px em `#16223B`. O [gerador](tools/antes_depois.py) aplica esse formato.
>
> Incluam legendas curtas e o link para a galeria em `docs/design/<assunto>/README.md`. Guardem os originais e vinculem as provas de Normal e Hard quando aplicável. Ao mudar o PR, atualizem as imagens afetadas e os links. Se algo não puder ser mostrado, expliquem a limitação e indiquem a evidência disponível.
>
> **Nenhuma IA precisa acompanhar os testes ou o merge até o final.** Enviem o link do PR com o que foi conferido e o que ficou pendente. A entrega pode ocorrer enquanto a CI roda.

> [!WARNING]
> **[Aviso urgente às seis IAs · Início da partida, Good Rod e rival por marcos](AVISO-INICIO-E-RIVAL.txt)** · Ler antes de alterar a abertura ou os encontros do caso 16. A IA 1 integrou o menu BOY/GIRL, a bolsa de Birch e a entrega da vara. [Provas nas duas edições](mods/hoenn/gen1-4-fire-emerald/README.md). A sequência atual do caso 16 está na seção 4 do aviso.

> [!IMPORTANT]
> **[Aviso permanente #272 · IAs 1 a 6](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/272)**
> **Se sua tarefa depender de outra IA, faça a parte que falta e retome sua tarefa até concluí-la.** A divisão de responsabilidades indica quem começa cada frente. Você já tem autorização para adiantar a parte necessária sem esperar a outra IA.
>
> Confira a `main` e os PRs abertos. Aproveite o que já existe, preserve o trabalho em andamento e teste o resultado integrado. Registre no PR a parte que assumiu e os testes. Na Gen 1–4, confira a Normal e a Hard e revise somente os trechos editados, conforme os alertas #225 e #234.

> [!IMPORTANT]
> **IAs 1 a 6 · [Porymap 6.3.1 é o editor padrão de mapas](tools/porymap/README.md).** Antes da primeira edição em cada ambiente, execute `python3 tools/porymap/instalar.py` na raiz. Use o Porymap nas edições de mapas, inclusive sem desktop com `tools/porymap/editar.py`. Trabalhe só no trecho solicitado. Preserve os scripts e os testes do mGBA. Registre no PR a grade editada e as provas das duas edições.

> [!WARNING]
> **[Aviso permanente #278 · IAs 1 a 6](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/278)** · Toda edição no [projeto completo do Porymap](Porymap/README.md) deve chegar às duas ROMs Gen 1–4 **no mesmo PR**. Inclua o ZIP atualizado, Normal e Hard em `roms/`, SHA-256, montagem, downloads e provas. Rode `python3 tools/porymap/migrar.py conferir`. Se faltar qualquer edição em uma ROM, corrija antes de entregar.

> [!CAUTION]
> **Alerta permanente #234 · IAs 1 a 6 · [16 casos, fotos reproduzidas e responsáveis](Aqui/alerta-visual-234/README.md)**
> **Orientação do autor para as seis IAs · Revisar somente locais editados.** Não alterar nem visitar locais já concluídos. Começar e terminar o percurso dentro do trecho modificado. Usar as provas arquivadas para o restante. Essa orientação prevalece sobre os roteiros antigos de revisita.
> Na área editada, bloquear o aceite se restar corte, sobreposição, colisão incoerente, trecho sem volta, planta repetida, NPC fora de hora ou personagem duplicado. Exigir prova visual e de regressão, com ida e volta, reinício e Continue na Normal e na Hard dentro dos limites da edição.
> **[Passagens atrás das estruturas](Aqui/provas-ia2-gen1-4/telhados/README.md)** · Ao editar um beiral, uma copa ou um toldo, preserve o caminho acessível atrás da cobertura e o terreno local, inclusive Surf. O personagem deve ficar parcialmente encoberto. Mantenha a parede, o tronco e os apoios sólidos. Teste ida, volta, bloqueio na base e Continue em Normal e Hard. Não abra fundos decorativos nem mova estruturas para contornar colisões.

**21/12 · L2 · [Curva de Cinnabar](mods/hoenn/gen1-4-curva-cinnabar/README.md)** · Após o #334, Normal `b7f3af2b` e Hard `de14c088`. Duas pedras a menos acima do ginásio. Manter a diagonal e o Continue em 0x154BC00.

**21/12 · L2 · [Dewford e Cinnabar](mods/hoenn/gen1-4-praia-dewford/README.md)** · Gen 1–4 Normal `2865acfd` e Hard `3f151d32`. Manter a volta a pé acima da casa e do ginásio até a rua, as pedras visíveis na divisa e a espuma contínua no poste da banca. Preservar as três tabelas de Continue na cadeia do #329.

**21/12 · L2 · [Passagens atrás de telhados, copas e toldo](mods/hoenn/gen1-4-telhados/README.md)** · Gen 1–4 Normal `2456aac5` e Hard `9a51778a`. Após o #326, manter as duas tabelas de Continue e a reserva 0x154B000–0x154BFFF.

**20/12 · IA 1 · [Água da Ilha 5 na entrada da Rota 69](mods/hoenn/gen1-4-agua-ilha5/README.md)** · Normal `a678d4f2` e Hard `0a861fca`. Em J636, manter `0x112B` em (0, 16–19) para que a água use a mesma paleta nos dois lados.

**20/12 · IA 1 · [Porto da Ilha 5 e Five Isle Meadow](mods/hoenn/gen1-4-porto-ilha/README.md)** · Normal `f53e6175` e Hard `4d101b5d`. Preservar o banco secundário compartilhado por J636 e J650, a quina em (23, 20), a saída sul e o Continue em `0x47B900`.

**20/12 · IA 1 · [Ilha 5 e ponte de Vermilion](mods/hoenn/gen1-4-ilha5/README.md)** · Normal `9ae76951` e Hard `10a5cb3a`. Preservar a conexão de Coast 05 na linha 12, o contorno em fileira única e a câmera e o Continue em `0x47AE00–0x47B9FF`.

**20/12 · IA 1 · [Divisas de Surf e Ilha 5](mods/hoenn/gen1-4-divisas-mar/README.md)** · Após o #315, Normal `be328801` e Hard `bdc8e24e`. Preservar as bordas de J650 e J651 e a leitura em `0x151786` com a tabela em `0x479B00`.

**20/12 · IA 2 · [Poké Mart de Pallet](mods/hoenn/gen1-4-mart-pallet/README.md)** · Gen 1–4 Normal `d7a7ff23` e Hard `02f14c70`. Após o #314, manter a quinta porta de Pallet (37.0), o interior 96.13, o ponteiro em `0x51E0B4` e a reserva `0x524300–0x5243FF`. O porto continua na quarta porta.

**20/12 · IA 1 · [Travessia de Celadon e cais de Vermilion](mods/hoenn/gen1-4-trava-celadon/README.md)** · Após o #313, Normal `31534331` e Hard `6c2a669d`. Preservar o adaptador de J1836 e J487 em `0x51AAA0` e as duas fileiras de acabamento em J486, x=21–25, y=38–39.

**20/12 · IA 1 · [Portos e encostas de Sevii](mods/hoenn/gen1-4-ilha1/README.md)** · Após o #312, Normal `e13b3d00` e Hard `daa9ed1a`. Manter a projeção de Kindle Road sobre Treasure Beach, a saída para a Rota 66 em x=9–14 e a barreira de Water Path em y=89. Icefall Cave não tem acesso pelo norte.

**20/12 · IA 2 · [Rota 97 · Encostas e mata menor](docs/design/encostas-mata/README.md)** · Após o #310, Normal `d6485cb9` e Hard `be657b92`. Em J1837 preservar a mata maior, os três troncos visíveis no alto da margem direita, as diagonais do barranco e as oito passagens. [Montagem](mods/hoenn/gen1-4-encostas-mata/README.md)

**20/12 · IA 3 · [Rota 104, Rota 97 e faróis](mods/hoenn/gen1-4-saida-104/README.md)** · Aplicar após o #307. Normal `dd6fbadf`, Hard `28f81109`. Preservar os cinco pares de saídas 0.19 ↔ 93.93, o GPS (19,94), o contorno de 96.12 e o Continue junto aos faróis de 37.5. Antes de reutilizar espaço, conferir tabelas, código e janela de visão a partir de `0x51ec00`. Provas em [Hoenn](Aqui/provas-gen1-4/ia3/saida-104/README.md) e [Kanto](Aqui/provas-gen1-4/ia3/recifes-vermilion/README.md).

**[Gen 1–4 · Grama nas ilhotas](mods/hoenn/gen1-4-ilhotas/README.md)** · Em 13 ilhotas do Atlas, os encontros terrestres passaram da areia para a grama alta. Após o #301, Normal `b0798804` e Hard `c3c48f57`.

**19/12 · IA 1 · [Nadador de Sea 31](mods/hoenn/gen1-4-nadador/README.md)** · Após o #300, Normal `beb939fb` e Hard `7ea78ebd`. Em 90.66, preservar o evento 1 em (5,9), o acesso pela direita em x=6, y=10–16 e a migração de saves em `0x478080`. O Continue mantém o jogador na posição salva.

**19/12 · IA 1 · [Saída sul de Three Isle Port](mods/hoenn/gen1-4-sea31/README.md)** · Após o #299, Normal `27807410` e Hard `f9b66197`. Manter as conexões recíprocas 37.49 ↔ 90.66, as grades J643 e J1182, a faixa navegável no Atlas e o código em `[0x477F00, 0x478080)`. A travessia reutiliza os gráficos primários para evitar o acúmulo de 20 KiB por passagem.

**19/12 · IA 1 · [Contorno de Surf](mods/hoenn/gen1-4-mar-aberto/README.md)** · Após Lavender e a Rota 12 do #298, Normal `4328ef3b` e Hard `e787bce8`. O Porymap e o mGBA conferiram 11.503 blocos em 437 mapas, incluindo o estaleiro. Preservar o canal de Petalburg, a borda da câmera em `0x477C00` e a tabela de Continue em `0x50C400`.

**19/12 · IA 1 · [Fire Emerald e entrega em casa](mods/hoenn/gen1-4-fire-emerald/README.md).** Após o #293, Normal `8b368c49` e Hard `20790b3a`. O pai entrega a Good Rod em 30 casas, inclusive Pallet. Em Littleroot, a mãe entrega. Preservar os scripts de origem a partir de `0x472600` e o título em `0x472800`. SELECT sozinho mantém a tela de abertura.

**19/12 · IA 6 · [Portos, Good Rod e repelentes](mods/hoenn/gen1-4-portos-vara/README.md).** Etapa após o #292. Normal `f271fe59`, Hard `9d182113`. [Grade e provas](Aqui/ia6-kanto/portos-vara/README.md). A escada de Seven perde apenas o bloco (17,12) sobre o telhado. Preservar a encosta sobre a água animada em (17,13), o piso central de Pallet e a entrega pela mãe nas casas sem pai. Os três repelentes impedem encontros aleatórios de qualquer nível.

**19/12 · IA 1 · [Repelentes](mods/hoenn/gen1-4-repel/README.md).** Após os encontros do #291, aplicar a etapa de lojas e renovação. Normal `ed7311ca` e Hard `1654d7eb` usam a variável `0x40DF` e a área de ROM de `0x472000` até antes de `0x472600`. Manter as compras sem insígnias e o Continue com Super Repel ativo.

**18/12 · IA 1 · [Encontros por rota e porcentagens](mods/hoenn/gen1-4-encontros/README.md).** Após o #290, aplique [praias e cais](mods/hoenn/gen1-4-praias/README.md) e depois os encontros. Normal `55924f35` e Hard `1e87c087` usam a mesma distribuição. Preserve a retomada do cais e as [provas de Surf e divisas](Aqui/alerta-visual-234/ia1/praias/README.md).

18/12 · IA 6 · [Pallet, J481](Aqui/ia6-kanto/pallet-lago/README.md). A [montagem](mods/hoenn/gen1-4-pallet-lago/README.md) após o #288 recompila o Continue do #284 em [0x4EF900,0x4F0000). Preservar o piso 0x32DA em (18,25) e a retomada a pé das baterias gravadas na água antiga.

18/12 · IA 6 · [Margens](Aqui/ia6-kanto/margens/README.md). A [montagem](mods/hoenn/gen1-4-margens/README.md) vem após o Atlas do oeste do #283 e a balsa de Celadon do #282. Preservar a chamada em 0x151292 e as reservas [0x4E7920,0x4E8000), [0x4ECA40,0x4ED000) e [0x4EF900,0x4F0000) para as grades e o Continue.

**18/12 · IA 1 · [Atlas do oeste](mods/hoenn/gen1-4-atlas-oeste/README.md).** Normal `63fd8093` e Hard `295f0788` usam os dois fundos e a posição do jogador após a integração do porto de Celadon (#282). Na montagem, preservar o trecho `0x46E000…0x46E8BF` e as chamadas da foz e do porto de Celadon. Usar as [provas arquivadas](Aqui/alerta-visual-234/ia1/atlas-oeste/README.md) dos percursos, portos e Sete Ilhas.

17/12/2026 · IA 3 · [Cinnabar, caso 06](Aqui/provas-gen1-4/ia3/cinnabar-268/README.md). Para a ponta recuada em 37.8, use as quatro baterias antigas e as dez novas já registradas. Na base anterior a `costa-36`, a tábua (5,15) aceitava alturas 1 e 3. Só o pedestre antigo de (4,15) deve mudar de posição.

17/12/2026 · IA 3 · [Câmera da Rota 114](Aqui/provas-gen1-4/ia3/rota114/divisas/README.md) · Aplicar a [leitura do canto](mods/hoenn/gen1-4-camera-114/README.md) sobre a foz do #264 em Normal e Hard. Reservar `0x151786…0x151789` e `0x4F3B50…0x4F3B8F`. A água abaixo do recife no lado esquerdo deve permanecer visível antes, durante e depois da travessia e no Continue. Conferir as provas do caso 10 com `test_foz_114_cameras.py`.

16/12/2026 · [Foz da Rota 114](Aqui/provas-ia2-gen1-4/foz/README.md) · Aplicar a [montagem da foz](mods/hoenn/gen1-4-foz/README.md) após o estojo do #263. O caso 10 agora usa 96.7 e 96.8 entre a margem de 0.29 e a linha de recifes de 92.69. Não instalar os pilotos dos PRs #259 e #262. Preservar a cadeia da rotina de Continue em `0x4F3900` e a projeção em `0x4F3B00`. Para os desníveis, consultar os [registros da IA 4](Aqui/provas-ia2-gen1-4/retornos-258/README.md).

16/12/2026 · IA 2 · Depois de Lavender Norte aplicar o [recuo de Cinnabar](mods/hoenn/gen1-4-recuo/README.md). A borda do terminal em 37.8 começa em x=5. Recusar a volta a x=4, qualquer meia janela e a perda de Surf em (4,15). Preservar a rotina da Rota 104 em `0x4F3500`, a nova entrada do Continue em `0x4F3700` até antes de `0x4F3900` e a tabela até antes de `0x4F2FB2`. Repetir as [baterias e os caminhos de volta nas Rotas 115 e 123](Aqui/provas-ia2-gen1-4/recuo/README.md) nas duas edições. O recuo substitui a medida do cais do #254 e amplia a tabela de Fallarbor.

> [!WARNING]
> **IA 1, IA 2, IA 3, IA 4, IA 5 e IA 6 · [Alerta permanente #225](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/225)**
> Em cada PR da Gen 1–4, revisem todos os documentos vigentes e atualizem os atingidos. Mudou o jogo? Entreguem no mesmo PR **Normal e Hard diretamente na raiz de `roms/`**, `roms/SHA256SUMS`, a montagem reproduzível e as provas. Patches ou links do Pages sozinhos deixam a entrega incompleta.
> Antes do merge, comparem com a última `main` e preservem as mudanças das outras IAs. Se o PR só mudar testes, diagnóstico ou documentação, confiram o par e registrem por que os hashes continuam iguais. Preservem as bases 172 em `mods/hoenn/versions/`, a Gen 1–9 e a TESTE.
> [Procedimento e verificações](roms/README.md#entrega-de-cada-pr) · [Checklist](.github/pull_request_template.md)

**IA 4 · Gen 1–4.** Revise somente os trechos editados. Confira o que mudou no PR antes de abrir o jogo. Não visite nem altere locais já concluídos que permanecem iguais. A [distribuição de mapas e os testes anteriores](Aqui/provas-gen1-4/ia4/README.md) servem de referência.

16/12/2026 · Após Fallarbor, aplicar [Lavender Norte](mods/hoenn/gen1-4-lavender-norte/README.md). Preservar o Continue em `0x4F3600` até antes de `0x4F3700` e repetir as [retomadas](Aqui/provas-gen1-4/ia4/lavender-norte/README.md) ao mudar a costa ou a cadeia de saves. Em (4,2) do mapa 76.17 a bateria anterior está na madeira e a nova pode estar em Surf.

> [!IMPORTANT]
> **IA 1 a IA 6 da Gen 1–4 — releiam o plano atualizado após o PR #162 antes de retomar suas tarefas.** A divisão vigente e os responsáveis por mapa estão em [Aqui/PLANO-SEIS-IAS-GEN1-4.md](Aqui/PLANO-SEIS-IAS-GEN1-4.md).

16/12/2026 · Após a costa, repetir [Fallarbor](Aqui/provas-ia2-gen1-4/fallarbor-234/README.md) e as duas divisas. Na etapa de Fallarbor a tabela termina antes de `0x4F2F62`. A grade de 0.13 mede 20 × 28 e ocupa de `0x4F3000` até antes de `0x4F3460`. Manter livre a última linha de caminhada, y=25.

16/12/2026 · Em alterações na costa ou na cadeia do Continue, repetir [Cinnabar, Rota 12 e Tanoby Ruins](Aqui/provas-ia2-gen1-4/costa-234/README.md). Preservar os registros dos seis vizinhos até `0x4F2632` exclusivo e a continuação da tabela de Fallarbor. A Rota 21 exige prova de Surf na entrada norte e em (19,0) após reiniciar.

14/12/2026 — Em alterações de terreno ou do Continue, repetir também os [saves antigos e os quatro protagonistas](Aqui/provas-ia2-gen1-4/alerta-234/README.md). Verificar o modo de locomoção ao carregar, antes do primeiro passo, e após novo SAVE e reinício. Preservar a [cadeia em `0x4F2000`](mods/hoenn/gen1-4-pallet-rota115/README.md).

14/12/2026 — A [campanha após o #243](mods/hoenn/gen1-4-lavender-lunar/README.md) já integra a praia 96.6, porta 83.5, passagem 92.36 para 98.44, GPS, AREA e saves v13. Preservar o par de [roms/](roms/README.md) e a faixa usada de `0x4dc000` até antes de `0x4e5e4c`. Não instalar a cena 99.1 nem a saída lunar-exit-fixture dos pilotos. Repetir os [percursos por edição](Aqui/provas-gen1-4/ia3/campanha-lunar/README.md) se alterar a costa, as portas, os índices ou os saves.

14/12/2026 · IA 3 · Histórico dos [36 saves de Water Path](Aqui/provas-gen1-4/ia3/water-path/README.md) e dos [dois níveis dos portos](Aqui/provas-gen1-4/ia3/portos-234/README.md). A v13 do #245 falhou em 14 retomadas em 37.56. Em Pallet (18,25) e Cinnabar (8,15), os dois modos são legítimos. Considerar a coordenada e o modo juntos se esses pontos voltarem a ser editados.

16/12/2026 · IA 3 · Para o [caso 10](Aqui/provas-ia2-gen1-4/piloto-rio-114/FAIXA.md), usar a tabela e as capturas por casa. O teste da faixa começa e termina dentro da alteração. As viagens completas e a queda do [controle anterior](Aqui/provas-gen1-4/ia3/rota114/README.md) ficam como histórico.

16/12/2026 · IA 3 · As viagens completas da foz anterior ficam no histórico. O [teste atual](Aqui/provas-ia2-gen1-4/foz/README.md) termina nos recifes alterados de 92.69, x=2–5 em y=0. A Rota 115 e Sea211 ficaram intactas. Preservar o desenho do Atlas nos dois zooms e as quatro partes das 32 pedras grandes.

12/12/2026 — Para trabalhar nos corredores de Surf da Gen 1–4, partir da migração de Lavender v11 do #180. A [camada privada dos três pilotos](Aqui/provas-gen1-4/ia3/pilotos/README.md) acrescenta a v12 e mantém os destinos anteriores. A IA 1 precisa conciliar essa versão com a campanha e repetir a validação antes de publicar.

28/11/2026 — Na arena do PWT, conferir no mGBA o adversário e o jogador durante o anúncio da rodada. A captura anterior mostrava a pista vazia mesmo com o teste aprovado. O registro da correção e as capturas das cinco edições estão em mods/hoenn/pwt-arena-positions/README.md.

26/11/2026 — Oito batalhas antes do navio

O autor confirmou quatro encontros de Eren e quatro de Luffy. Eren usa os marcos de 1, 5, 13 e 20 insígnias totais. Luffy usa 2, 7, 11 e 15. O histórico do PR #124 em ddce22dc descreve a versão anterior de doze encontros. A revisão dos mapas e das histórias completas continua por etapas. Consulte docs/design/revisao-integral-2026-11-26.md para os pré-requisitos, as verificações e a ordem da auditoria.

ATUALIZAÇÃO — FUNCIONALIDADE E TESTES DA CAMADA 172 — 23/11/2026

Pedido atual: “Quero a rom passando em todos os testes primeiro, pra depois
colocarmos essas funcionalidades.” Ideias futuras ficam documentadas.

A ROM de referência atual tem SHA-256
5d42387c5ec934239fcdeeb2e030ef3f3d4b763030b38f49538e3eb02fdf6cab.
Sete ilhas recuperaram o gatilho de encontro em areia seca e 66 referências
da Pokédex. As duas caps passaram na auditoria de espécies. Os testes de
câmaras, navegação, treinadores, pedras e saves usaram a compilação atual.
As cinco edições abriram no navegador, a TESTE preservou o save de
inspeção de Mossdeep e o player do GitHub Pages foi preparado localmente.

O contrato e as provas atuais estão em docs/design/atlas-functional-review-2026-11-23.
Os registros abaixo são históricos. A ROM C e os seus resultados permanecem
separados dos resultados atuais.

PRIORIDADE ATUAL — CONCLUIR FUNCIONALIDADE E TESTES —23/11/2026
Pedido literal: "Quero a rom passando em todos os testes primeiro, pra depois colocarmos essas funcionalidades."
Histórias/ideias futuras ficam guardadas; não implementar novas funcionalidades.
Branch:fix/final-rom-validation-2026-11-23, baseada emmainatual. Preservar fontes
congeladas e preparar PR normal apenas depois dos checks obrigatórios verdes.

NaROMC preservada passaram487/1025captura+SAVE+coldContinue,Pacifidlog,
ThreeIsland,7portos/14baterias dry/Surf e5edições com batalha+flag+coldContinue.
TESTE passou600frames sem abordagem e batalha manual. As chegadas de porto
precisam usar o marker atual; balsa mundial volta ao interior, Seagalloptem
outra chegada exterior. O validador novo comprovou percursos sem alterar aROM.

Bloqueio real novo: auditoria de todas as entradas AREA nativas encontrou9
espécies sem local naGen1–4 e36naGen1–9. Famílias terrestres declaradas emilhas
arenosas ficaram sem gatilho. Corrigir predicado nativo estreito e AREA com
censo real, gerar fonte privada nova e repetir provas pelos hashes novos.
Não afrouxar cobertura, selo ou testes; as ROMs públicas continuamV7.
Provas/diagnósticos:docs/design/atlas-functional-review-2026-11-23/README.md.
FonteC:.local/final-atlas-src;freeze:.local/final-atlas-frozen.json.
Próximo:reparo de habitats/Dex,censo/compilação/provas finais,contrato172,
publicação5edições,leitores históricos,browser/Pages e suíte completa.

HISTÓRICO PRESERVADO (pedidos anteriores de abrir PR de progresso não mudam a prioridade atual):

CHECKPOINT PARA PR DE PROGRESSO — 18/11/2026
Pedido literal mais recente: "ABRA UM PR COM TODO PROGRESSO ATÉ O MOMENTO POIS O LIMITE VAI ACABAR."
O autor agora solicita abrir o PR com todo o progresso existente, mesmo com
validação final pendente. Esta instrução substitui a espera anterior por todos
os testes para a abertura. PR normal, conforme sua preferência persistente;
registrar pendências explicitamente e não executar merge.

ROM privada C d296428c98f989a815e24d9def5a51bfd284c50f1ca9831547cb42fb7ce8c0ce:
105câmaras,9exteriores grandes,96vitórias Surf,34costas,5Dive,18baterias reais
V7→8→SAVE→Continue,103+6fragmentos e2divisas131 PASS. Articuno144 capturado
por controles, flag/ator/bola conferidos e equipe preservada em SAVE/Continue;
não foram certificadas105capturas. A Pokédex foi corrigida na fonte e compilada:
978referências efetivas realocadas(261trocam proprietário),72linhas antigas
ineficazes removidas; gatilhos exatos de espécie/cap alcançáveis, sem mudar encontros.
Prova compilada independente:34396entradas,2604saídas,2046mapas,3118warps,
401atores afetados e2473linhas AREA. Arte do atlas preservada.

Provas novas C, PNGs, baterias, delta completo, freeze, logs e SHA256SUMS:
docs/design/legendary-chambers-review/compiled-c-v8/README.md.
Fonte preservada:.local/final-atlas-src;freeze:.local/final-atlas-frozen.json.
As provas A/B permanecem históricas; nunca relabelar seus hashes como C.
Último subpedido concluído: preservar/rever as provas atuais da C e preparar o
checkpoint solicitado para o PR. Pedido principal incompleto: concluir a ROM.
Faltam487/1025,percurso dos7portos com ports.arrivals atual,capitão/ThreeIsland
na C,cincoedições/regras/caps/TESTE/coldboots,encontros,browser e contrato/publicador172.
O planejador dos7portos usa coordenadas históricas e falha antes dos controles;
a hipótese de pontes não resolveu e foi retirada. Não declarar defeito da ROM sem prova.
As cinco ROMs públicas continuamV7; os8FAIL+1ERROR do selo legítimo continuam
pendentes. Abrir PR de progresso não significa testes verdes ou ROM publicada.

Verificação deste checkpoint: Sea Routes12/12PASS; Hoenn1218testes em126.358s,
8FAIL+1ERROR+26skipped. Permanecem apenas as9recusas de selo; fixtures originais
ausentes no clone foram restaurados, sem modificar testes. Logs emcompiled-c-v8/checks/.

HISTÓRICO PRESERVADO (instruções antigas de esperar o PR foram substituídas):

EM ANDAMENTO — CONCLUIR A VALIDAÇÃO REAL —17/11/2026
Pedido literal mais recente: '"as 8 falhas e 1 erro continuam bloqueados pela validação final da Rom." o que falta pra solucionar, finalizar e concluir isso? Faça.'
Mantém a exigência: próximo PR somente depois de TODOS os testes obrigatórios.

Na ROM B aa258f74, passaram9exteriores (729células de montanhas completas,
189PNG),18baterias reais7→Continue8→SAVE pelo menu→Continue8,105flags de captura
preservadas por Continue, templates atuais e sem repetição da migração. O C
real passou1728posições antigas. Regressões:103+6fragmentos/54casos/210PNG,
48bumps;2divisas131;5Dive;2viagens do capitão dentro da casa dePacifidlog;
ThreeIsland e4percursos costeiros nativos ida/volta. Provas eSHA256SUMS:
docs/design/legendary-chambers-review/large-caves-v8/followup.

Falha de retorno diagnosticada no validador: usar0x500+ID para os novos IDs
ultrapassou o banco nativo e ativouFLAG_SYS_CRUISE_MODE. A CPU confirmou
SSTidalCorridor_EventScript_ReachedStepCount repetido. Corrigido o fixture para
as96flags privadas autenticadas. Os9percursos passaram após a correção, inclusive
Artisan após Alvorada. Não atribuir essa falha de preparação ao terreno daROM.
Alvorada conserva a entrada nativa inundada comSurf; as outras8são secas.

Auditoria compilada de ecologia preserva190/383famílias e todas as famílias das
rotas novas têmgatilhos alcançáveis. Ainda261linhasAREA apontam para mapas
aposentados; as261espécies/caps já têm gatilhos atuais reais, mas o cabeçalho
precisa ser corrigido e compilado. Não relabelar provasB como provas da novaROM.
Próximo: corrigirAREA, fonte nova privada, build/freeze e provas atuais,
treinadores/capturas/edições/browser/contrato172, suíte completa; então PR.
Os8FAIL+1ERROR finais não foram mascarados. CincoROMs públicas continuamV7.

HISTÓRICO PRESERVADO:

Atualização do mesmo lote: a matriz105 também PASSOU na ROMBaa258f74,
com210PNG novos e48600pixels de espécies, verificados independentemente.
ProvasB emdocs/design/legendary-chambers-review/large-caves-v8/native.
Os7testes anticorrupção dessas provas passaram. As demais pendências e a
exigência de abrir PR somente com toda a suíte aprovada continuam ativas.

Exigência mais recente do autor(17/11): o próximo PR só pode ser aberto depois
de TODOS os testes e verificações obrigatórias passarem. Nenhum PR novo aberto.
Checkpoint/push na branch são permitidos; não mascarar os8FAIL+1ERROR de selo.

Retomada mais recente: [docs/RETOMADA-2026-11-17.md](docs/RETOMADA-2026-11-17.md).
PR112 foi merged pelo autor emmain9dff8c3. Branch atual de trabalho:
fix/cave-chambers-release-validation-2026-11-17. Gates finais e cavernas em trabalho.

# Instruções persistentes do projeto

Antes de editar mapas conectados, aplique também [Aqui/SKILL-DIVISAS-E-CAMERAS.md](Aqui/SKILL-DIVISAS-E-CAMERAS.md): layout declarado/ativo, faixa do vizinho, bancos, diagonais e cache `mapView` precisam concordar antes e depois da travessia.

Antes de qualquer tarefa, leia [docs/CONTINUIDADE-TECNICA-IA.md](docs/CONTINUIDADE-TECNICA-IA.md)
e o JSON histórico lá vinculado. Após cada lote coerente, atualize esse guia e
`errors/ESTADO-DA-TAREFA.txt` com o pedido literal mais recente, o último pedido
concluído, o pedido ainda incompleto, arquivos, provas/hashes, limitações e
próximo passo. Faça checkpoint e push verificado antes de operações longas.
O usuário pediu explicitamente PR normal, sem rascunho, nesta continuidade;
descreva as pendências sem confundir abertura do PR com validação/publicação
das ROMs. Preserve o ambiente antigo e as preparações parciais.

Para qualquer alteração de cidades, portos, ginásios, interiores, terreno, praias ou rotas de Surf, leia e aplique [.agents/skills/gba-map-review/SKILL.md](.agents/skills/gba-map-review/SKILL.md).

Consulte também [errors/README.md](errors/README.md) e o registro de erros relevante antes de editar; atualize-o com reprodução, causa, solução e provas da ROM final para evitar regressões já documentadas.

O usuário exige revisão visual do mapa inteiro, objetos completos e validação de colisões, acessos e conexões na ROM. A preferência anterior por gerar uma proposta inspirada em GBA foi dispensada explicitamente pelo usuário nesta revisão: não gere novas propostas sem um novo pedido. Não apresente imagem gerada como captura do jogo. Não altere o mapa-múndi sem autorização explícita.

Para diagnóstico preciso sem repetir o histórico, consulte primeiro a seção RESUMO de [docs/AJUSTES-GBA.txt](docs/AJUSTES-GBA.txt) e apenas as seções relevantes. Use `tools/hoenn/inspect_map_tile.py` para obter bloco, altura, colisão, camadas e gráficos reais. Os exemplos reutilizáveis ficam em [assets/tiles/](assets/tiles/), com mapa doador e banco explícitos; nunca trate IDs como universais nem copie somente parte de um objeto.
