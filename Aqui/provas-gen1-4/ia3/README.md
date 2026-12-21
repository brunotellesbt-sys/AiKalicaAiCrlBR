# IA 3 · Costa, Surf e mergulho em Gen 1–4

**[Circuit Town no Atlas](../../../mods/hoenn/gen1-4-circuit-marcador/README.md)** · Gen 1–4 Normal `b31d5f70` e Hard `7343a912`. Após o #346, manter só o quadrado da vila em (83,6) nas duas escalas. [Mapa atualizado](../../../mods/hoenn/gen1-4-circuit-marcador/atlas.png).

**[Electirizer em Circuit Town](../../../mods/hoenn/gen1-4-electirizer/README.md)** · Gen 1–4 Normal `62cfeece` e Hard `a53d609f`. No prédio à direita do Poké Mart, fale com o morador à esquerda no segundo andar. Ele entrega um por partida.

**IA 3 · [Nomes de Sevii](../../../mods/hoenn/gen1-4-nomes-sevii/README.md)** · Após o #336, Gen 1–4 Normal `5b95b100` e Hard `c078bfc4`. Usar Knot, Boon, Kin, Floe, Chrono, Rune e Quest com o sufixo Isle. Preservar os IDs originais.

**Parte 1 após o #331 · [Provas da Ilha 2 e do Atlas](../../../mods/hoenn/gen1-4-surf-ilha2/README.md#parte-1-após-o-331)** · Normal `28686e3f` e Hard `5b9bcbd2`. O Continue preserva o desembarque e a volta ao mar. Ao conferir a câmera, inclua a passagem sob o telhado do #329 nas casas (7,8) e (8,8). [Comparação no mGBA](../../../docs/design/ilha2-atlas/README.md#comparação-após-a-integração).

**#324 · [Desembarque em Two Island e Atlas](../../../mods/hoenn/gen1-4-surf-ilha2/README.md)** · A parte 1 usa o #323 como base, Normal `9dac2f76` e Hard `e130a0d0` na saída. [Relatórios históricos e ferramenta](padroes-tiles/README.md).

**20/12 · [Rota 104 e Rota 38](saida-104/README.md) · [Rota 97 e Vermilion](recifes-vermilion/README.md)** · Normal `dd6fbadf`, Hard `28f81109`. Testes no mGBA com as baterias do #307. Cinco passagens nos dois sentidos junto ao barco, GPS nos dois níveis de zoom e seis casos em Kanto por edição. O percurso de ligação com a Rota 18 se limita à primeira casa da divisa. O caso 04 da mata a leste da Rota 104 permanece com a prova anterior.

**17/12 · [Cinnabar, ponta oeste após o #268](cinnabar-268/README.md).** As quatro baterias do #256 e os dez novos SAVEs preservam o nível e a equipe. A cobertura se limita à coluna de água restaurada e à primeira tábua. A conferência usa as ROMs do cartão do #266. O total de mapas continua igual.

**17/12 · [Rota 114 · Antes e depois da câmera](rota114/divisas/README.md).** O par Gen 1–4 preserva a ligação da IA 2. A água que aparece no canto inferior esquerdo do canal acompanha a travessia sem trocar por recifes. As novas provas usam 24 insígnias em Normal e Hard.

17/12 · [Caso 10 · Conferência do #264](rota114/braco/README.md). O Pages publicou Normal `cf732c4d` e Hard `73610dd5`. O #265 verifica as quatro saídas pelo recife 92.69 e guarda o braço de 92.74 como ensaio separado. As duas soluções usam o mapa 96.7 e a entrada do Continue em `0x4F3900`. Não empilhar os patches nem trocar os saves de teste.

## Histórico

> **Atualização após o #262.** A [foz integrada](../../provas-ia2-gen1-4/foz/README.md) usa os mapas 96.7 e 96.8 e o recife de 92.69. Os ensaios anteriores da Rota 114 abaixo ficam como histórico, com as respectivas bases originais.

**16/12 · [Foz da Rota 114 depois do #259](rota114/piloto/README.md).** Trabalhar só nas áreas editadas. O teste da IA 3 limita os quatro saves sem insígnias à foz e às duas entradas. O caso 10 permanece aberto pela projeção no Atlas, pelas margens, pela reserva de dados e pela ecologia. A saída continua fechada nas ROMs de download.

**16/12 · [Rota 114, Cinnabar e Rota 115 no #253](rota114/README.md).** A queda funciona nas duas edições. A saída oeste continua fechada. Guardamos 24 saves e as travessias de 17 divisas nos dois sentidos. O teste da ligação parte de quatro baterias do rio e rejeita as duas ROMs do #253. O inventário histórico dos 944 mapas permanece inalterado.

**[Comparação com a candidata #248 da IA 2](candidata-248/README.md).** As 36 partidas de Water Path passaram, o personagem ficou visível em Surf na ponte de Pallet e o passo sul permitiu salvar e voltar. Os resultados abaixo descrevem o #245.

**14/12/2026 · Após a Silph, #245.** [Water Path](water-path/README.md) reproduziu o problema nos dois sentidos e guardou 36 partidas de teste. [Pallet, Cinnabar e Lavender](portos-234/README.md) ganharam 36 novas gravações a partir de seis antigas. As portas e as rampas testadas permitem a volta. Os casos 05, 06 e 12 seguem abertos. A rodada mantém os 944 registros originais e não acrescenta mapas ao total de aprovados.

**Verificação local em 14/12.** Passaram 1.314 testes de Hoenn sem pulos, incluindo três sobre os registros do #248, 12 de rotas marítimas, 6 de CI, 6 de ROM hacks, 11 de Journey, 10 de regiões, 7 de Unova e 8 da triagem v13. O mGBA confirmou 21 travessias da suíte marítima. O Chromium abriu as cinco edições. Os downloads das duas Gen 1–4 corresponderam à montagem local do Pages. O teste separado de recuperação de Water Path reprovou 14 de 36 retomadas. A IA 3 não publicou ROMs nesta rodada.

**Urgente · [#234, casos 03–10 e 12](../../alerta-visual-234/README.md).** Coordenar com a IA 2 as divisas marítimas e a água abaixo da cachoeira da Rota 114, agora ligada por requisito a Cinnabar ao norte e à rota de Meteor Falls ao sul. Rever barcos, rampas, portas e retorno em Pallet, Cinnabar e Lavender, incluindo migração e Continue nos dois lados. A IA 2 edita o exterior da Rota 12. Compatibilizar com o #233. Em 16, verificar a presença única do rival no estaleiro de Lavender com a IA 6 (#238).

**14/12/2026 · Campanha após o #243.** A [praia de Moon-Dream e a curva de Lavender](campanha-lunar/README.md) estão nas [duas ROMs da Gen 1–4](../../../roms/README.md), conforme o [alerta #225](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/225). A revisão corrige a margem leste nos dois zooms e integra os destinos das cavernas. As seis colunas de Surf, 35 saves e as marcas de AREA foram testados por edição.

**13/12/2026** · [Curva ao norte de Lavender e praia de Moon-Dream](lua/README.md). A v13 privada acrescenta o mapa 96.6, fora da contagem histórica dos 944. Há travessias, saves e encontros Normal e Hard, com duas coordenadas da margem leste em revisão.

[Três pilotos de Surf e inventário de pontas](pilotos/README.md) · [Migração anterior de Lavender e portas marítimas](lavender-v10/README.md)

Dos **944 mapas** da fila marítima Gen 1–4, **596 têm percurso ou evento observado nas duas edições**. Os 348 restantes compreendem 273 registros retirados do Atlas, 74 mapas cuja grade inteira está bloqueada inclusive no emulador e um protótipo sem ligação com o mundo. A rodada de fechamento acrescentou provas para 404 mapas e corrigiu recifes, cascos avistados do mar e a viagem regular à Frontier. [Relatório e capturas](fechamento/README.md) · [Resultado dos 944 registros](fechamento/fila.tsv) · [Patches por base e edição](../../../mods/hoenn/atlas-reef-seams/README.md)

As seções a seguir preservam as bases, os métodos e as medições das rodadas anteriores.

## Como reproduzir as edições

A base foi o commit `4037467729fa85b9c874db672a09b169393efe98`. Sobre cada arquivo Gen 1–4 de `roms/`, aplicamos os seis BPS da mesma edição, começando por Atlas HJK e seguindo por PWT Complete, Sootopolis Rescue, Titan Story, Crossover Badges e PWT Arena Positions. Conferimos o resultado com o manifesto final antes de abrir o emulador. Toda a preparação de jogo ocorreu em cópias das baterias.

| ROM testada | SHA-256 |
| --- | --- |
| Gen 1–4 Normal | `a43b89a54f5905cf774c3b14210a524405dcce03f75e7e0b9e41f34b030ba217` |
| Gen 1–4 Hard | `cdbe7d577e0239722542bd0ccbe2cc164f0dcf5fac12e3834d965d0c95901bda` |

[Manifesto das edições](../../../mods/hoenn/pwt-arena-positions/validation.json) · [Plano das seis IAs](../../PLANO-SEIS-IAS-GEN1-4.md)

## Triagem dos 944 mapas

Lemos em cada ROM os cabeçalhos, dimensões, dados de terreno, saídas com destino fixo e conexões dos 2.047 mapas registrados. A tabela de grupos começa no offset `0x1516858`. A ordem dos 99 grupos da base Atlas foi conferida pelo SHA-256 do registro, acrescido do grupo 99 de Sootopolis Rescue. As duas edições coincidiram em todos os registros comparados. Cruzamos esses nomes e dimensões com a fila da IA 3, que reúne 885 rotas marítimas, 40 mapas portuários e 19 subaquáticos.

| Resultado da leitura a partir da Rota 130 | Mapas |
| --- | ---: |
| Há caminho de ida e volta no grafo de conexões e saídas fixas | 576 |
| Mapas retirados da rede ativa, conservados no registro | 273 |
| Somente caminho de volta, nas sete pousadas dos portos | 7 |
| Somente caminho de ida, em Underwater Marine Cave | 1 |
| Sem caminho de ida ou de volta pelas entradas fixas | 87 |
| **Total** | **944** |

O cálculo ignora scripts, itens, insígnias, obstáculos entre as entradas e o estado da campanha. Um caminho no grafo indica onde testar. Dos 87 mapas da última linha, 74 têm todas as células bloqueadas no layout declarado. Cinco outros são os fundos oceânicos alcançados por Dive nesta rodada. O jogo resolve o mergulho durante a partida. A lista registra uma próxima verificação para cada mapa e preserva os IDs históricos.

[Planilha de triagem](triagem.tsv) · [Contagens e identidade das ROMs](triagem.json) · [Percursos submersos](mergulho.json)

## Fast-forward e texto

Abrimos **START → OPTION → TEXT SPEED → FAST** com os botões do jogo em ambas as edições. Usamos RetroArch 1.20.0 e núcleo mGBA 0.10.5, sem janela. O RetroArch aplicou o seu próprio limitador a 1× e o seu fast-forward a 4×. O ensaio verificou a indicação de fast-forward do emulador a cada quadro. O relógio monotônico do sistema mediu os intervalos entre os quadros.

| Trecho de ida e volta | Normal 1× | Normal 4× | Hard 1× | Hard 4× |
| --- | ---: | ---: | ---: | ---: |
| Rota 130, de (2, 22) a (0, 22) | 4,0183 s | 1,0048 s | 4,0184 s | 1,0049 s |
| Rota 130 (2, 22) ↔ Rota 131 (59, 22) | 4,0191 s | 1,0049 s | 4,0185 s | 1,0051 s |
| Pacifidlog (19, 14) ↔ Rota 131 (2, 14) | 4,0182 s | 1,0050 s | 4,0182 s | 1,0042 s |

Cada célula é a mediana de três repetições. Cada repetição cobre 240 quadros, incluindo pausas iguais para observar a chegada e o retorno. Para comparar somente o deslocamento, os resultados individuais registram também o tempo desde o botão até a primeira leitura da coordenada-alvo. Na primeira ida da Normal da Rota 130 à 131, por exemplo, a chegada levou 0,419 s a 1× e 0,105 s a 4×. O tempo da campanha inteira depende também de leitura, decisões e batalhas.

Restauramos o mesmo estado inicial por edição e bateria. Em cada um dos seis pares edição/percurso, as seis execuções produziram a mesma sequência de coordenadas e os mesmos pixels nas capturas dos destinos e dos retornos. Um percurso exploratório para leste na Rota 130 acionou um encontro selvagem e ficou fora da amostra. As baterias vieram de testes anteriores com preparação de equipe, progresso e posição.

[36 medições e hashes](tempos.json) · [Texto FAST nas duas edições](texto-fast.png) · [Sequências de controle](controles.json)

## Câmera das divisas

Nos dois extremos da Rota 131, acompanhamos a mesma formação de rocha e água nas duas câmeras. Coletamos 96 quadros em cada posição, depois que o letreiro da rota saiu da tela. Em cada uma das quatro combinações de edição e divisa, encontramos cinco fases distintas em que os 1.024 pixels do recorte de 32 × 32 coincidiam integralmente antes da entrada, depois da travessia e na volta. As molduras das figuras identificam o recorte comparado. Os hashes usam os pixels originais do jogo.

[Normal](cameras-Normal.png) · [Hard](cameras-Hard.png) · [Coordenadas dos recortes, quadros e hashes](cameras.json)

## Sete portos de Sevii

Para cada ilha e dificuldade carregamos por **Continue** a bateria no cais e depois a bateria na água. No primeiro caso fizemos cais → Surf → cais. No segundo fizemos Surf → cais → Surf. Confirmamos com A o diálogo de Surf. As coordenadas e o mapa na chegada e na volta conferiram nos 28 percursos. As viagens de balsa entre as sete ilhas e Pallet foram verificadas na rodada seguinte.

[Normal](portos-Normal.png) · [Hard](portos-Hard.png) · [Posições, baterias e hashes](portos.json) · [Origem das baterias](../../../mods/hoenn/versions/evidence/atlas-surf-layout/seven-ports)

## Cinco mergulhos do Atlas

Em Mares, Origens, Profundezas, Dimensões e Abismo, partimos na superfície em (11, 10). Mergulhamos, atravessamos o portal e chegamos ao interior de cada santuário em (14, 17). Retornamos pelo portal e emergimos na mesma casa de partida. Registramos os cinco pontos de cada percurso nas duas dificuldades.

Usamos uma cópia da bateria da Rota 130 para cada local. A preparação posicionou o personagem e seu objeto salvo na água, selecionou o layout de destino, limpou a antiga faixa de câmera e pôs Dive no terceiro espaço de golpes do Mudkip. Recalculamos os checksums do Pokémon e dos setores alterados. Após **Continue**, todo o percurso usou os botões do jogo. Essa prova começa sobre o ponto de Dive e cobre as duas direções do portal. A obtenção de Dive e a viagem de campanha até o ponto inicial ainda precisam de uma partida de progressão.

[Normal](mergulho-Normal.png) · [Hard](mergulho-Hard.png) · [Cinco pontos por percurso com SHA-256](mergulho.json)

## Continuidade da IA 3

Os 96 treinadores de Surf conservaram a vitória depois de SAVE e Continue em ambas as edições. A balsa completou 14 viagens de ida e volta entre as sete ilhas de Sevii e Pallet. Com as duas rodadas, 117 dos 944 mapas da fila já têm uma prova em jogo vinculada na planilha. Cada prova identifica o trecho ou evento testado.

[Resultados por treinador, viagens, capturas e medição do fast-forward em batalha](treinadores-e-balsas/README.md)

Em seguida, testamos a colisão contra 34 recifes do Atlas em ambas as edições. Depois de tentar atravessar a pedra, navegamos pela casa de água adjacente e voltamos ao ponto inicial. Os 68 casos passaram. Dos 34 mapas, 25 receberam sua primeira prova em jogo na planilha, elevando o total a 142.

[Coordenadas e capturas dos recifes](recifes/README.md)

## Divisas das 34 entradas do Atlas

Nas candidatas Gen 1–4 com o patch de Phione, percorremos as 34 entradas costeiras em ida e volta. Em cada rota externa, salvamos pelo menu, reabrimos o emulador e retornamos à origem. Das 68 divisas físicas examinadas em cada edição, cinco apresentaram mudança de desenho no mesmo trecho do cenário. Em outras quatro, as cores mudaram entre a ida e a partida reaberta, com o desenho preservado. A planilha ganhou provas de jogo para 43 mapas do lote, chegando a 185 dos 944 no conjunto das rodadas.

[Coordenadas, diagnóstico e capturas das divisas](divisas-atlas/README.md)

A cobertura pendente inclui as outras pedras e colisões, a continuidade de câmera nas demais rotas do Atlas, outros destinos da rede de balsas e os acessos de campanha aos pontos preparados. Os cinco santuários têm coordenadas de ida e retorno para a IA 4 conferir com as câmaras do seu lote. O capítulo de Ho-Oh e o evento Eon seguem em revisão de roteiro. A IA 1 cuida da integração e da publicação das ROMs.

## Correção dos cinco recifes

A candidata da IA 3 construída sobre a camada de habitats da Pokédex corrige as cinco mudanças de desenho vistas no PR #136. Em Normal e Hard, as oito fases de cada recorte passaram a coincidir entre os lados da divisa, na ida e na volta. As duas edições completaram as 34 rotas com SAVE e Continue em um novo processo do emulador. A planilha indica os recifes para reteste pela IA 1 após a integração. A cobertura acumulada continua em 185 dos 944 mapas.

[Comparação antes e depois, coordenadas e provas de colisão](correcao-cameras/README.md) · [Patches Normal e Hard](../../../mods/hoenn/coastal-camera/README.md)

## Luz de madrugada nos dois portos

A comparação com o relógio do jogo a 00 h e 12 h explicou as quatro diferenças de cor. Os cais exteriores de Birth Island e Navel Rock eram tratados como interiores pelo cálculo da luz. A candidata corrigida usa a iluminação do horário já na ida e mantém a cor ao voltar após Continue. Na base com os recifes do PR #140, todas as 68 divisas examinadas por edição passaram na comparação RGB de madrugada. A planilha registra as seis entradas afetadas para reteste na futura integração.

[Comparação de dia e de madrugada nas duas bases Gen 1–4](luz-portos/README.md)

## Recifes e luz sobre a base da IA 1 com Pokédex

Reunimos os ajustes dos PRs #140 e #144 sobre as ROMs Gen 1–4 do PR #143. Nas duas dificuldades, a candidata completou as 34 rotas de madrugada com oito fases idênticas em cada uma das 68 divisas examinadas. A mesma candidata passou nos 68 ensaios de colisão e reabriu os saves de chegada à Frontier do PR #143. São retestes dos mapas da fila já cobertos.

[Comparação com a base, saves da Frontier e capturas das duas edições](recifes-frontier/README.md) · [Patches para a IA 1](../../../mods/hoenn/coastal-frontier/README.md)

## Continue nas sete pousadas antigas de Sevii

Nas edições Gen 1–4 Normal e Hard, a candidata do PR #147 reabriu os saves gravados dentro das sete pousadas no PR #143. Em todos os 14 casos, o jogador saiu para o cais, entrou no terminal atual e retomou o controle após um novo SAVE e Continue no exterior. Na Ilha Quatro, o teste incluiu a conversa de Leaf. Com essas sete pousadas, a planilha reúne provas para 192 dos 944 mapas. [Percursos, capturas e reprodução](pousadas-sevii/README.md)

## Lavender e acessos marítimos da Gen 1–4

As candidatas v11 recuperam saves nas faixas de Surf retiradas, nas duas enseadas isoladas e nas três casas ocupadas pelos nadadores transferidos. Em cada edição, 15 baterias v10 e três v9 passaram por SAVE e dois Continues. A planilha identifica o alcance das provas para os 90 IDs da nova distribuição. [Candidatas, capturas e reprodução](lavender-v10/README.md)
