# Aviso de revisão no Porymap · Acabamentos e bordas de pedra do Surf

**[Six Island e Water Path](design/water-path-original/README.md)** · Gen 1–4 Normal `41fb9713` e Hard `2c00bbce`. A ligação de Surf com a Rota 72 já aparece no Big Map em 1× e 2×. O cais, a trilha e as encostas voltaram à forma anterior ao #317. Preservar J638 em 24 × 30 e J654 com a trilha em terra. Não reabrir o canal nem a ponte do #317.

**[Portos e rival por insígnias](design/acabamento-portos/README.md)** · Gen 1–4 Normal `490ac6d5` e Hard `2fb787fb`. Em Seven, manter o limite de x=23 até a encosta. A comparação de 13 paredes está na galeria. As demais áreas da lista continuam com revisão própria. [Montagem](../mods/hoenn/gen1-4-acabamento-portos/README.md) · [Provas](../Aqui/ia6-kanto/acabamento-portos/README.md)

**20/12 · IA 1 · [Divisas de Surf e Ilha 5](../mods/hoenn/gen1-4-divisas-mar/README.md)** · Após o #315, Normal `be328801` e Hard `bdc8e24e`. Preservar as bordas de J650 e J651 e a leitura em `0x151786` com a tabela em `0x479B00`.

**20/12 · IA 1 · [Travessia de Celadon e cais de Vermilion](../mods/hoenn/gen1-4-trava-celadon/README.md)** · Após o #313, Normal `31534331` e Hard `6c2a669d`. Preservar o adaptador de J1836 e J487 em `0x51AAA0` e as duas fileiras de acabamento em J486, x=21–25, y=38–39.

**20/12 · IA 1 · [Portos e encostas de Sevii](../mods/hoenn/gen1-4-ilha1/README.md)** · Após o #312, Normal `e13b3d00` e Hard `daa9ed1a`. Manter a projeção de Kindle Road sobre Treasure Beach, a saída para a Rota 66 em x=9–14 e a barreira de Water Path em y=89. Icefall Cave não tem acesso pelo norte.

**20/12 · IA 5 · [16 novas passagens de Surf](../Aqui/ia5-camaras-e-treino/saidas-surf/README.md)** · Em Four Island, preservar o corredor para a Rota 66 em x=9–14, a saída oeste em y=30–35 e os quatro blocos de gelo. As coordenadas e as provas de cada divisa estão na tabela da visita.

> **Gen 1–4 · Normal e Hard** — As caixas indicam áreas a conferir no [projeto do Porymap](../Porymap/Journey-Gen1-4.zip). Preserve os [acabamentos aprovados no PR #293](../Aqui/ia6-kanto/portos-vara/README.md). Marque cada área depois de conferir os dois lados da divisa.

**20/12 · IA 3** · Em Hoenn, manter a [saída para a Rota 38](../Aqui/provas-gen1-4/ia3/saida-104/README.md) no intervalo y=45 a 49 da Rota 104. Em Kanto, conferir as [imagens da Rota 97 e dos faróis](../Aqui/provas-gen1-4/ia3/recifes-vermilion/README.md) antes de mexer na costa. Esta revisão não cobre a extensão de JourneyCeladonChannel nem encerra o item de Celadon.

**19/12 · [Revisão do Surf nas duas ROMs](../mods/hoenn/gen1-4-mar-aberto/README.md)** · A leitura no mGBA confirmou as alterações dos 437 mapas, incluindo o estaleiro. A contagem de quadrados de 2×2 preenchidos por pedrinhas caiu de 6.828 para zero. Os itens de acabamento de praias, cavernas e construções continuam separados abaixo.

## O que conferir em cada trecho

- [x] **Limite do Surf** — Uma linha de pedras inteiras acompanha o limite navegável. Atrás dela, a água mantém o aspecto do mar. Verificar pilhas de pedras, rochas cortadas e frestas que prendem o jogador.
- [ ] **Passagens** — Conferir se as pedras deixam livres as saídas previstas, o espaço dos barcos e os pontos de desembarque. Comparar o desenho com a colisão e a altura.
- [ ] **Margens** — Seguir a direção das ondas, a espuma e a base da encosta nas curvas. Conferir os cantos internos e externos, inclusive quando ficam parcialmente cobertos por telhados.
- [ ] **Terra firme** — Conferir copas e troncos inteiros, pontas de cerca, degraus e tábuas. Verificar se o fundo de cada peça combina com a areia, a grama, a água ou a rocha vizinha.

## Áreas geradas junto à costa

Os números de **Coast** são os sufixos de `JourneyAtlasCoast` no Porymap. Por exemplo, **Coast 07** corresponde a `JourneyAtlasCoast07`.

### Kanto

- [x] **Lavender e Rota 12 · Coast 07, 08, 22 e 23** — Seguir a praia `96.6`, o canal `JourneyAtlasSea000` e o estaleiro `76.17`. Conferir a água ao redor das pontas do cais e as duas saídas da rota. [Revisão no Porymap e no mGBA · Normal e Hard](../Aqui/ia6-kanto/costa-lavender/README.md)
- [ ] **Rotas 13 e 14 · Coast 25 e 26** — Conferir as curvas do recife e a passagem estreita de `JourneyAtlasSea091` nas emendas com os vizinhos.
- [ ] **Fuchsia e Rota 19 · Coast 27** — Conferir a linha de pedra na saída para o mar e a faixa de areia ao lado do embarque.
- [ ] **Cinnabar · Coast 02 e Rota 20** — Conferir a continuidade das pedras nos limites da ilha e o espaço de manobra junto ao barco. Preservar o caminho acima da casa do barqueiro.
- [ ] **Pallet e Rota 21 (37.39 e 37.40)** — Conferir a continuidade do canal na divisa com a cidade e a linha de pedras até Cinnabar.
- [ ] **Celadon e Vermilion · JourneyCeladonChannel (96.9)** — Conferir a barreira lateral, a praia oeste e o acesso ao porto nas duas pontas do canal.
- [x] **[Cerulean e Rota 25 (37.44)](design/cerulean-cais/README.md)** — Encosta fechada, [água uniforme até a grama](design/cerulean-cais/margens.png) e pedras junto ao casco. O vão fica reservado ao barco. [Surf e desembarque nas duas edições](../Aqui/ia6-kanto/cerulean-cais/README.md).

### Sevii

- [ ] **One Island e Treasure Beach · Coast 12 e 13** — Conferir as junções entre escada, areia e rocha e o canal ao sul da praia.
- [x] **Two Island · Coast 33** — [Travessia nos dois sentidos e curva da montanha junto ao barco](../Aqui/ia5-camaras-e-treino/encosta/README.md) conferidas na Normal e na Hard.
- [x] **[Three Isle Port · saída sul](../mods/hoenn/gen1-4-sea31/README.md)** — Canal de cinco casas aberto nas duas edições. O teste sai do cais, atravessa as cinco colunas nos dois sentidos e confirma a ligação com a rota oeste e com o cruzamento ao sul.
- [x] **[Nadador de Sea 31 · 90.66](../mods/hoenn/gen1-4-nadador/README.md)** — Evento 1 dentro do canal. Retiradas as sete pedras que separavam a água à direita. A prova inclui Continue antigo e início da batalha em Surf.
- [ ] **Three Island Port · Coast 32** — Conferir a mudança de água para areia atrás do telhado e as duas extremidades do tablado.
- [x] **Four Island · Coast 06 e Sea224** — Passagens oeste e sul, barreira do iate e borda do gelo verificadas nas duas edições.
- [ ] **Four e Five Island · Coast 06 e 05** — Comparar o fundo dos telhados. Em Four há água e em Five há areia. Conferir os recifes de aproximação.
- [ ] **Six Island · Coast 30** — Conferir a margem sob a cerca, o fim da escada e a faixa navegável junto ao embarque.
- [ ] **Seven Island e Tanoby Ruins · Coast 28 e 29** — Seguir a borda até a entrada de Sevault Canyon (37.59). Conferir a parede junto às flores e ao barco.
- [ ] **Birth Island e Navel Rock · Coast 00, 01 e 11** — Conferir as pedras nas entradas dos portos, o contorno da ilha e o acesso à água aberta.

### Hoenn

- [ ] **Fallarbor, Rotas 114 e 115, Rustboro · Coast 15** — Seguir `JourneyRoute114Mouth` (96.7) e `JourneyRoute114Channel` (96.8). Conferir a foz, a curva da praia e a fileira de pedras perto da gruta.
- [x] **Petalburg e Rotas 104 e 105 · Coast 14** — Conferir os dois lados do canal de cinco tiles em `93.93`, `94.16` e `94.28`. Preservar a saída leste da enseada.
- [ ] **Dewford e Rotas 106 e 107 · JourneyDewfordPortIsland (76.58)** — Conferir os cantos do cais, a espuma e a continuidade do recife entre as duas rotas.
- [ ] **Slateport · Coast 31** — Conferir as pontas de pedra no encontro da praia com o canal de saída do porto.
- [ ] **Mossdeep e Rotas 124 e 125 · Coast 09, 10, 16 e 17** — Conferir os encontros de canais em `JourneyAtlasSea334` e as entradas entre as pedras.
- [ ] **Sootopolis e Rotas 126 a 129 · Coast 18 a 21** — Conferir as curvas das paredes, a passagem sul e a separação entre recife e água profunda.
- [ ] **Rota 130 e Pacifidlog · Coast 24** — Seguir as Rotas 131 e 132 pelos dois lados da vila. Conferir as bordas junto às correntes e às passarelas.
- [ ] **Ever Grande · Coast 03 e 04** — Conferir as duas ligações ao mar e o fechamento da encosta nas quinas.

## Demais áreas geradas do Atlas

- [ ] **Mar aberto · JourneyAtlasSea** — Revisar os 392 mapas com conexões no projeto. Começar pelos cruzamentos `040`, `091` e `334`. Manter fechados os [trechos H, J e K retirados do Atlas](../mods/hoenn/atlas-route-pruning/README.md).
- [ ] **Ilhotas e bancos de areia · JourneyAtlasScene000 a 082** — Conferir as curvas de praia, os fragmentos de rocha e a saída de Surf. Usar a praia de `JourneyAtlasScene048` (93.9) como referência.
  - [x] [Grama e encontros em 97 ilhotas](design/ilhotas-surf/README.md) · Interior com mais de quatro casas livres. Conferidos os blocos novos e os 64 nadadores nas duas edições. A revisão geral de rochas e praias continua separada.
  - [x] [Orlas e pescadores](design/circuit-inicio/README.md) · Acabamento dos 97 trechos de grama em 64 mapas, com pescadores nas seis ilhas de maior área interna.
  - [x] [Vegetação e pontas de praia em 18 mapas](design/ilhotas/README.md) · Conferidas as seis praias menores, a retomada de Surf em 90.64 e as curvas de espuma dos trechos editados.
- [ ] **Exteriores de cavernas · JourneyAtlasCave00 a 07 e 14** — Conferir o pé da montanha e o acesso a Alvorada, Artisan, Brisa, Espuma, Farol, Horizonte, Maré, Ocaso e Coral.
- [ ] **Exteriores de santuários e câmaras · JourneyAtlasCave08 a 13 e 15 a 17** — Conferir faces de pedra completas, entradas visíveis e espaço para desembarcar e voltar ao mar.
- [ ] **Pontos de mergulho · JourneyAtlasDive** — Conferir os limites de água profunda em Mares, Origens, Dimensoes, Profundezas e Abismo.

## Referências a preservar no porto

- [x] **Pallet (37.0)** — Água alinhada na frente da casa, passarela de um tile em (18,25) com desembarque a pé pelos dois lados, passagem leste livre e copas completas ao sul.
- [x] **Cinnabar (37.8)** — Caminho de terra contínuo entre a placa e o telhado, com a curva acompanhando a lateral da casa.
- [x] **Seven Island (37.17)** — Encosta em (17,12), faixa de rocha sobre água azul no canto esquerdo em (17,13) e duas colunas de escada alinhadas ao cais.
