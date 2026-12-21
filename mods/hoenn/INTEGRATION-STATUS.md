**IA 6 · [Circuit Town · Fachadas e mesa](../../docs/design/circuit-acabamento/README.md)** · Gen 1–4 Normal `a360975e` e Hard `b99b6d21`. Após o #347, aplicar `gen1-4-circuit-acabamento`. Preservar as duas portas sem marquise, a fileira de trás do Centro em J432 e a bolsa em (8,4) na sala 96.108.

**IA 6 · [Início em Circuit Town e ilhotas](../../docs/design/circuit-inicio/README.md)** · Gen 1–4 Normal `1d8832fd` e Hard `b3988a79` após o #343. Aplicar `gen1-4-circuit-inicio` depois de `gen1-4-electirizer`. A origem 32 usa o 3º andar do prédio oeste de Circuit Town. Os outros moradores continuam presentes nas partidas de outras origens. Preservar o evento do Electirizer no prédio leste, os 1.210 blocos de grama alta e as seis vitórias independentes de pesca.

**[Electirizer em Circuit Town](../../mods/hoenn/gen1-4-electirizer/README.md)** · Gen 1–4 Normal `62cfeece` e Hard `a53d609f`. No prédio à direita do Poké Mart, fale com o morador à esquerda no segundo andar. Ele entrega um por partida.

**[Circuit Town · B2](../../mods/hoenn/gen1-4-circuit-atlas/README.md)** · Normal `8966ac5b` e Hard `83c2607f`. Depois da B1 do #340, aplicar `gen1-4-circuit-atlas`. O ZIP só muda os três arquivos gráficos do Atlas. Preservar o ponto 1224, a divisão x=42/43 e as reservas em `0x4E5E28` e `0x4EC280`.

**[Circuit Town · B1 da IA 5](../../mods/hoenn/gen1-4-circuit-town/README.md)** · Gen 1–4 Normal `7ae505bd` e Hard `5da8130f`. Aplicar `gen1-4-circuit-town` após `gen1-4-nomes-sevii`. Manter J516, o terminal em (45,4), a passagem em x=60 e o banco compartilhado de Cerulean. A B2 mantém a identificação da vila no Atlas e nas viagens.

**IA 6 · [Ilhotas e nadadores](../../docs/design/ilhotas-surf/README.md)** · Após o #335, Gen 1–4 Normal `bfa9a194` e Hard `3d656876`. Foram acrescentados 64 nadadores e 97 ilhotas com grama. Manter a etapa gen1-4-ilhotas-surf após gen1-4-curva-cinnabar e a reserva de flags 0x10C0 a 0x10FF.

# Progressão da campanha e atualizações costeiras

**18/12 · [Porto de Pallet](gen1-4-pallet-lago/README.md).** Nova etapa após a abertura do #288. Somente a J481 mudou no projeto. O Continue corrige os blocos antigos e devolve a postura a pé ao sair do Surf. [Provas Normal e Hard](../../Aqui/ia6-kanto/pallet-lago/README.md).

**18/12 · [Margens Gen 1–4](gen1-4-margens/README.md).** A etapa posterior ao Atlas do oeste (#283) encadeia o Continue, mantém a balsa e corrige as posições antigas em água isolada. [Testes com as duas edições](../../Aqui/ia6-kanto/margens/README.md).

**Gen 1–4 · [Pendências de mapas, ginásios, Saffron e rivais](../../Aqui/alerta-visual-234/README.md).** O [caso 13 da Rota 10](../../Aqui/alerta-visual-234/ia1/README.md) recebeu a correção do gráfico dos 17 NPCs na Normal e na Hard. A galeria do #230 preserva os 16 exemplos do alerta #234. O [caso 16 nos portos](../../Aqui/ia6-kanto/chamada-portos/README.md) recebeu a chamada por balsa. O [caso 15 em Saffron](../../Aqui/ia6-kanto/ocupacao-silph/README.md) recebeu o controle da ocupação. Na [Torre Pokémon e em Four Island](../../Aqui/ia6-kanto/torre-four/README.md), o rival aparece no duelo e liga na chegada à ilha. A revisão do #238 continua nas demais fases.

## Distribuição da Gen 1–4

Depois de [Lavender Norte](gen1-4-lavender-norte/README.md), o player aplica o [recuo de Cinnabar](gen1-4-recuo/README.md) e compara o resultado com Normal `29009035` e Hard `10b0f95a`. [Provas de campo, saves e travessias](../../Aqui/provas-ia2-gen1-4/recuo/README.md).

A etapa de [Fallarbor](gen1-4-fallarbor/README.md) transforma o par da costa em [Normal `710ca620` e Hard `7078c669`](gen1-4-fallarbor/manifest.json). [Provas](../../Aqui/provas-ia2-gen1-4/fallarbor-234/README.md)

A etapa de [costa](gen1-4-costa-234/README.md) após o #253 gera [Normal `318566bf` e Hard `79d0515e`](gen1-4-costa-234/manifest.json). A correção ocupa 46 células, três atributos e 98 novos registros no Continue do #248. [Campo, divisas e saves](../../Aqui/provas-ia2-gen1-4/costa-234/README.md).

O player aplica os rivais do #226, [Harden para Metapod](gen1-4-golpes-iniciais/README.md) do #228, as curvas do #232 e os [golpes dos treinadores](gen1-4-golpes-manuais/README.md). Sobre o [par do #230](gen1-4-golpes-manuais/manifest.json), o player reorganiza os blocos do gráfico 0x117. A [chamada por balsa](gen1-4-chamada-portos/README.md) usa o [par do #240](gen1-4-npc-117/manifest.json). A [praia de Moon-Dream](gen1-4-lavender-lunar/README.md) usa o [par do #243](gen1-4-chamada-portos/manifest.json). O [par lunar do #233](gen1-4-lavender-lunar/manifest.json) recebe a [ocupação da Silph](gen1-4-ocupacao-silph/README.md). O [par do #245](gen1-4-ocupacao-silph/manifest.json) recebe as [plantas do #235](gen1-4-plantas/README.md). Sobre [o par do #247](gen1-4-plantas/manifest.json), a [montagem de Pallet, Rota 115 e Water Path](gen1-4-pallet-rota115/README.md) gera [Normal `1ee277ca` e Hard `68ce77be`](gen1-4-pallet-rota115/manifest.json). As [provas de campo](../../Aqui/provas-ia2-gen1-4/alerta-234/README.md) incluem o Continue com os saves do #246. O Atlas do player acompanha a v13.

O #252 aplica os [eventos da Torre e de Four Island](gen1-4-rival-torre/README.md) ao par do #248 mantido no #250. Gera [Normal `3d5a09b8` e Hard `7be677db`](gen1-4-rival-torre/manifest.json). A comparação byte a byte com `roms/` passou na montagem local.

O #253 aplica [Nicolas](gen1-4-nicolas/README.md) sobre o #252. Nessa etapa foram geradas [Normal `669a6326` e Hard `699ee8e2`](gen1-4-nicolas/manifest.json). O teste reconstrói a entrada exata para manter a verificação dos eventos da Torre. [Equipes e saves](../../Aqui/ia5-camaras-e-treino/golpes/nicolas/README.md) · [Percursos com captura](../../Aqui/ia5-camaras-e-treino/habitats-234/README.md)

A IA 1 [comparou as publicações do #232 e do #230](../../Aqui/integracao-ia1-pos-228/README.md) com as respectivas montagens e repetiu as equipes nas cópias privadas de 96.6. A campanha do #230 permanece na v12.

### IA 5 · Encontros sob o alerta #234

A [prova sobre o #248](../../Aqui/ia5-camaras-e-treino/habitats-234/COSTA-248.md) cobre os acessos a Pallet, Rota 115 e Water Path a partir das divisas. A AREA de 977 registros mostrou os 11 marcadores esperados nas duas edições. As provas preservam o par publicado e a sequência de montagem.

A [prova com o par do #230](../../Aqui/ia5-camaras-e-treino/habitats-234/README.md) cobre 11 mapas e 40 saves. As tabelas e os 32 terrenos comparados permaneceram iguais após a integração do #240. Nessa versão, a IA 5 repetiu a AREA e as quatro capturas da Rota 10 com retorno após Continue. A [prova no #243 com a v13](../../Aqui/provas-gen1-4/ia3/campanha-lunar/README.md) confirmou os dois registros adicionais da AREA em 96.6. Nenhuma etapa nova de montagem é necessária para estes testes.

### #232 · Curvas de areia

A IA 4 aplicou as [curvas de areia](gen1-4-curvas-praia/README.md) sobre o #228. Os resultados dessa etapa foram Normal `fe1a2fa3` e Hard `0d06695c`. O player compara cada arquivo com [roms/](../../roms/README.md) antes de servir o download.

### #228 · Harden

O #228 aplica [Harden para Metapod](gen1-4-golpes-iniciais/README.md) após os rivais. O manifesto de `gen1-4-golpes-iniciais/rivais/` define a Normal `37d8fa0f` e a Hard `1c5db7d2`. A [migração lunar experimental](../../Aqui/integracao-ia1-pos-221/README.md) continua separada.

O teste de campanha da IA 2 preserva o par do #228. [Baterias abertas após os dois títulos](../../Aqui/provas-ia2-gen1-4/crise-sootopolis/ilhas-228/README.md) · [Comparação de Normal e Hard](../../Aqui/provas-ia2-gen1-4/crise-sootopolis/niveis-228/README.md)

No #228, a IA 6 comparou o [par público](../../Aqui/ia6-kanto/portos-228/publicacao-228.json) com a pasta de ROMs e testou [derrotas e revanches](../../Aqui/ia6-kanto/portos-228/README.md). A montagem permaneceu igual.

### Histórico do #226 e do #227

Consulte o [guia de downloads](../../roms/README.md) e o [histórico da IA 1](../../Aqui/IA1-INTEGRACAO-GEN1-4.md). Em 13/12, os dois arquivos publicados correspondiam ao #221. O [ajuste dos golpes dos rivais](gen1-4-rivais-golpes/README.md) já integra a montagem do #226. O teste compara o par da raiz de `roms/` com o do player e os [hashes de Jogar e Baixar](versions-validation/browser-gen1-4-atlas-campaign/browser-versions.json). Após o merge, os dois downloads da [publicação](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/actions/runs/49170005028) coincidiram com os GBAs de `roms/`. Os verificadores avulsos de PWT e Sootopolis usam a base histórica compartilhada e mantêm os hashes originais.

## Histórico das camadas

**171 — generated-area-review**. A [revisão dessa camada](../../docs/generated-area-review.md) liga o canal oeste de Treasure Beach à rota horizontal ao sul, sem redesenhar o mapa-múndi. Corrige cantos de encosta, rochas incompletas e limites visíveis dos portos, restaura o embarque de Six Island, fecha portais inativos em Horizonte e corrige duas emendas de câmera.

As 12 provas da camada 171 vinculam a auditoria de fonte e os percursos nativos à ROM final, mais abertura e regras das cinco edições. Há 35 mapas inteiros antes/depois, navegação física preservada em 389 mapas, sete retornos do Surf aos cais, ida/volta pelo canal novo, animação e Continue. A regressão costeira anterior também foi reexecutada; os demais relatórios históricos conservam seus hashes e escopos. Não representa quatro campanhas completas. A TESTE continua sem encontros e abordagem automática. O pacote do GitHub Pages usa os mesmos bytes e recebe a publicação após o merge em `main`.

Histórico preservado: **164 — badge-story**. Consulte [competição da 18ª, rivais e Galactic na 22ª](../../docs/badge-story.md). A vitória na competição libera as duas Ligas com 18 insígnias; Galactic fica disponível com 22. O evento usa o estádio do PWT com controlador independente, dois grupos de três e final entre seus vencedores. Rivais seguem o personagem e a região inicial; Eren e Luffy recebem a escala dos demais rivais. O circuito de 24 ginásios e as geometrias costeiras são preservados.

Na camada 164, as 26 provas passaram vinculadas às cinco ROMs finais: auditoria de 50 arquivos e 32.240 hashes de source e, por edição, competição, identidades dos rivais, permissões, modo normal/TESTE e boot. Foram executadas 40 batalhas da competição e 20 de encontros existentes, com 295 capturas nativas verificadas; as cenas inteiras também receberam revisão separada de source. Os 53 testes do contrato de publicação incluem controles negativos para resultados, itens, gates, identidades, pixels e histórico. As 31 provas da camada 163 e as anteriores permanecem históricas, sem relabelar seus hashes. Não representa uma nova campanha completa jogada.

Histórico anterior — **163 — coastal-closures**. Consulte [encostas completas, praias animadas e rotas costeiras](../../docs/coastal-closures.md). Six recebe a lateral oeste e o pé da montanha junto ao porto completos, preservando doze árvores inteiras. Dewford tem areia seca no mesmo nível, escada completa e espuma animada com a água; uma atualização privada após o DMA evita que a recarga do banco reponha um quadro estático. Os sete antigos portos separados se chamam COAST, com a projeção interna do marcador corrigida. Os gráficos do mapa-múndi, os oito ginásios, a campanha e as conexões permanecem.

A entrega exige 31 provas atuais ligadas aos hashes finais: auditoria independente de 24 arquivos e seis verificações em cada edição, incluindo componentes nativos dos sete portos, 26 emendas de água e 25 ligações das rotas costeiras. Os relatórios distinguem fixtures, percursos por controles, pixels reais e limitações. A TESTE permanece sem encontros e abordagens automáticas e sua abertura usa o save distribuído. Não representa uma nova campanha completa jogada.

Histórico anterior — **162 — sevii-integrated-piers**. Consulte [terminais integrados, retorno do Surf e Six Island](../../docs/sevii-integrated-piers.md). As sete pontes levam fisicamente aos terminais nas próprias ilhas; o Surf permite desembarcar de volta ao tablado. A revisão anterior recompôs 18 árvores; a camada 163 remove seis inteiras para fechar a lateral oeste. Os padrões de água das emendas afetadas foram unificados sem redesenhar o mapa-múndi nem alterar os oito ginásios.

As 42 provas da camada 162 conservam seus hashes originais: auditoria de 108 arquivos de origem, 428 ligações externas de Surf com 856 travessias e oito verificações em cada uma das cinco edições. Incluem 26 emendas gráficas por edição, 720 tiles de Six, 22 corrimãos da ponte de Dewford, os sete terminais e as nove entradas de cavernas. A tela azul do My Boy não foi reproduzida no mGBA e sua causa não foi confirmada. O player é preparado e testado; o GitHub Pages recebe a entrega após o merge em `main`.

Histórico anterior — **161 — dewford-coast-safety**. A [revisão costeira anterior](../../docs/dewford-sevii-coast-safety.md) conserva as 27 provas originais e seus hashes. As provas antigas de ginásios e campanha também permanecem históricas; esta revisão não refez toda a campanha.

Histórico anterior — **160 — extra-gyms**. Consulte [ginásios, travessias e limites das evidências](../../docs/ginasios-extras-e-travessias.md). Os marcos de 18/22 receberam especificação e são implementados na camada 164; as provas desta seção continuam históricas.

Os oito ginásios extras têm interiores temáticos, quatro treinadores em passagens obrigatórias e entradas sem NPCs. A Ilha 6 mantém somente o terminal completo: o telhado antigo foi removido e a rampa tem retorno nativo ativado. As quatro ROMs normais e a TESTE acompanham o player; na TESTE, não há encontros selvagens nem aproximações automáticas.

Esta revisão preserva os PRs #94 e #95 e mantém e acrescenta o [mercado externo da Battle Frontier](../../docs/vendinha-dewford.md), com um vendedor, e a [distribuição de 105 espécies especiais em 48 câmaras nomeadas](../../docs/cavernas-lendarias.md). O Hyper Training permanece em Dewford, novamente acompanhado pelo segundo vendedor de itens. As cinco edições são verificadas no emulador, incluindo os recursos de Ever Grande e o rio, e a campanha completa não foi refeita.

Histórico anterior — camada 159, [casas e feira de Ever Grande](../../docs/ever-grande-market.md), com Mega Stones por ₽200.000, dois presentes únicos e o marcador vermelho de Sootopolis. Inclui a [correção do rio de Fallarbor](../../docs/fallarbor-river.md), com praia caminhável, contorno nativo restaurado e desembarque conferido até a cidade. Evidências atuais em `ever-grande-market-validation/`; as rotas e os portos preservam a feira competitiva, o Hyper Training e as formas Origin da camada 158 (PR #93). A validação ampla de Surf continua histórica, vinculada ao seu próprio hash.

Histórico anterior — as camadas 152–153 incluem os [portos de Mossdeep e Dewford](../../docs/portos-mossdeep-dewford.md). Mossdeep usa o terminal e a ponte nas coordenadas indicadas; Dewford tem o terminal original mais nítido, ponte suspensa preservada, quatro tiles de escada baixa na cor dos apoios da ponte, praias contínuas nos dois acessos e 35 árvores completas na mata do norte, sem ampliar a ilha, canal de saída na lateral direita do terminal, e passagem livre entre a casa ao sul e a ponte. As cinco compilações (base e quatro edições) têm caminhada, Surf, portas e viagem de ida e volta conferidos em mGBA. A reprodução independente preserva 31.092 entradas alheias a essas camadas. Evidências em `island-harbors-validation/`; as verificações anteriores continuam históricas.

Atualização anterior: a camada 151 inclui os [sete terminais de Sevii](../../docs/portos-sevii.md),
com navios e capitães internos, píeres prolongados três tiles e barcos pequeno
e médio em lados opostos. Uma fileira de água ao sul e duas colunas a oeste
ficam livres; as conexões e o atlas são preservados. Cinnabar permite Surf sob o cais.
Os testes atuais ficam em `sevii-harbors-validation/`, separados das evidências
originais dos demais portos.

Atualização anterior: a camada 148 troca a casa de [Lavender Port](../../docs/porto-lavender.md)
pelo terminal de Pallet, dois tiles abaixo e dois à esquerda da primeira posição.
O fundo do telhado e a faixa lateral usam areia. Há um navio e um único capitão
interno, e as viagens da rede geral desembarcam dentro do prédio. As evidências
atuais ficam em `lavender-harbor-validation/` e `versions/evidence/sevii-surf/`.
O porto de Pallet e o atlas do PR #85 continuam incluídos; o GPS cobre 414.398 tiles.

Atualização posterior: as quatro edições incluem o [porto de Sootopolis](../../docs/porto-sootopolis.md),
com ponte prolongada e ligada à terra, terminal, capitão interno da rede geral e submarino 64×64.
Os testes novos de caminhada, portas e viagens passaram em cada edição e também no layout
da crise. A camada 141 reproduziu seus 21 arquivos. Os resultados costeiros abaixo pertencem
à publicação anterior, preservada com seus hashes; não foram repetidos integralmente nesta revisão.

As quatro ROMs atuais incluem as casas de Pallet/Fuchsia/Sevii, pontes e embarcações revisadas, navios maiores de Hoenn, os portos compactos, a sala de Rotom com visual de Lavender, bordas completas de areia, níveis dinâmicos e entradas de Eren/Luffy fora da câmera, com orientação estável e diálogos maiores. O mapa marítimo inclui os corredores originais de Surf e as conexões novas, desenhados em segmentos ortogonais; Seafoam e as 14 cavernas novas usam acessos reais. O zoom detalhado de 448×224 funciona no menu e na AREA, com locais especiais corrigidos. A Diglett’s Cave tem dois combates opcionais Galactic e um grunt de levantamento. As evidências novas ficam em `coastal-update-validation/`: 140 camadas, 1.483 arquivos reproduzidos, 21 portos, 343 mapas auditados estruturalmente e 57 costas geradas. Foram observados dois pontos válidos de entrada dos rivais em cada uma das 12 rotas. A campanha inteira não foi jogada do começo aos créditos nesta entrega.

O atlas agora une os mares contínuos sem desenhar divisões entre arquivos como rotas, usa grandes áreas retangulares e oculta o protótipo desconectado. O GPS compilado cobre 408.618 tiles, com deslocamento máximo de dois pixels entre vizinhos e igualdade nas bordas compartilhadas. Há pontos próprios para 145 andares de cavernas originais. Oito viagens por controles atravessam os 56 mares gerados ativos e os corredores nativos solicitados, totalizando 7.468 tiles e 152 transições. A equipe de nível 100, Rare Candies e repels são recursos do teste. Veja [navegação, imagens e pendências finais](../../docs/navegacao-e-pendencias-finais.md).

Resultados de PWT e mecânicas das seções abaixo são históricos do PR #79. Seus bytes e hashes originais foram preservados em `validation-baselines/pr79/`; nenhum torneio foi repetido nesta atualização. Consulte [imagens e detalhes](../../docs/atualizacao-costeira.md).

---

Registro histórico do PR #79, de 14/10/2026: build de 116 camadas, PWT e encontros especiais. As seções abaixo descrevem essa validação anterior e seus limites. Veja [balanceamento](../../docs/pwt-balanceamento.md) e [encontros especiais](../../docs/encontros-especiais-e-formas.md).

# Estado da integração

A entrega contém quatro ROMs GBA: Gen 1–4 Normal/Hard e Gen 1–9 Normal/Hard. Todas usam a mesma integração de Kanto, Hoenn, Sevii e do capítulo Galactic. As diferenças binárias permitidas são somente o registro de geração/IVs, o título e seu checksum. O manifesto verifica os hashes das ROMs e dos relatórios nativos.

## Implementado nesta entrega

- Ecologia por família e por geração, sem duplicação entre locais; filtros aquáticos, probabilidades de raridade e AREA da Pokédex integrada.
- Missões obrigatórias separadas por região e requisito de 16 insígnias mais capítulo Galactic para ambas as Ligas.
- Doze encontros obrigatórios de Eren/Luffy, contadores independentes e três celas de energia na prisão Galactic. As grades abrem no desfecho; Dialga, Palkia e Giratina só ficam disponíveis nas cavernas depois da missão.
- Presença de Steven conforme sua etapa e retirada de Giovanni da Silph após sua derrota, antes de aparecer como aliado em Hoenn.
- Escolha independente de Red, Leaf, Brendan ou May; confirmação da cidade e retorno à região. Cartão com oito insígnias de cada região em páginas alternadas por L/R/Select.
- Fornecedores de Mega Stones e itens de evolução, tutores de condições regionais e Dragon Ascent, e alternativas por nível para métodos especiais.
- Builds competitivas para oponentes importantes. Normal usa IVs aleatórios; Hard usa 31. Ambas usam EVs com orçamento 510, nature, habilidade e golpes legais conforme o nível.
- Bag com espaço para todos os tipos atuais de item, menus com índices de 16 bits, pilhas de até 999 e TMs reutilizáveis. Exige save novo.
- Somente Surf, Dive, Waterfall e Fly são HMs; os obstáculos terrestres foram removidos e os túneis são iluminados.
- Seleção das quatro edições no player estático de GitHub Pages, com verificação do download e saves separados pelo nome da edição.
- Índices em `docs/` e DOCX das 768 equipes geradas para os 16 líderes, ordens e quatro edições.

- PWT com torneios por geração, Copa global, líderes compartilhados separados, 162 retratos e conjuntos de caminhada, arena própria e builds temporárias com restauração integral da equipe.

## Escopo desta atualização

Esta atualização valida o PWT e os problemas de Disable, Encore, Torment e PP solicitados em seguida. O manifesto declara `validation_scope: pwt-update`; `validated` confirma esse escopo e a integridade das quatro ROMs, sem declarar uma validação completa das campanhas. Os relatórios adicionais concluídos antes dessa mudança de escopo permanecem identificados pela ROM testada. Uma tentativa de replay da Liga de Hoenn terminou em derrota da equipe de teste contra Phoebe e não foi usada como aprovação; ela não foi repetida após o pedido de limitar a validação ao PWT.

## O que as evidências comprovam

Os relatórios atuais em `versions/evidence/` identificam o alvo exato para PWT e regressões de golpes. Os relatórios históricos, mantidos nos diretórios de cada módulo e identificados por sua ROM, usam mGBA e incluem equipes dos ginásios, limites de geração, habitats aquáticos, interfaces de início/mapa/Pokédex/cartão, transporte, missões, capítulo Galactic, Ligas, Mega/reversão, atributos e save/Continue. A reprodução compara os arquivos finais das 109 camadas com uma árvore limpa proveniente dos 30.038 arquivos verificados do upstream.

As batalhas de missão usam deslocamento/progresso anterior preparados e, em alguns testes, atributos do jogador aumentados na memória do emulador. Os adversários, resultados e flags de vitória são nativos. Esses aumentos não alteram a ROM nem seus base stats. As equipes dos ginásios no DOCX são extrações do gerador nativo, sem esses aumentos.

A auditoria de habilidades e itens verifica registros, slots e referências válidas. Os testes específicos de Hidden Abilities, herança e Battle Bond exercitam efeitos reais. Isso não equivale a testar individualmente todas as interações possíveis das 318 habilidades e dos 870 itens.

Além dos alvos e requisitos de evolução, foram executadas pelos menus reais as animações de Pikachu → Raichu/Raichu de Alola, Kadabra → Alakazam, Onix → Steelix, Pawmo → Pawmot e Gimmighoul → Gholdengo. Esses cenários verificam consumo da pedra ou Rare Candy, consumo do Metal Coat carregado, nível resultante e preservação no save. Uma única TM Thunderbolt foi ensinada a dois Pokémon sem consumo, e os golpes foram preservados após salvar/recarregar. Os Pokémon, itens e local iniciais desses cenários são preparados; o uso pelo menu e as animações não são simulados.

Os trechos iniciais de Kanto e Hoenn também foram percorridos desde New Game somente com controles, sem escrever na RAM, forçar resultados ou aumentar atributos. Em Kanto, o tutorial do rival permite vitória ou derrota, como no original; o teste exige sua conclusão e a saída normal do laboratório. Em Hoenn, o resgate de Birch termina com uma vitória real. Esses relatórios cobrem a abertura, não a campanha completa.

## Limites restantes

A suíte de [interações de batalha](../../docs/interacoes-de-batalha.md) aprovou 684 cenários por edição (2.736 verificações). Ela corrigiu a previsão da IA para Spikes/Toxic Spikes com Heavy-Duty Boots ativas e conferiu o efeito de Magic Room/Klutz. Os casos incluem Trick Room, imunidades, dano, itens, terrenos, PP e efeitos em duplas. A cobertura não é exaustiva; animações e consumo dos itens não são reproduzidos nessa suíte.

Não foi feita uma campanha humana contínua desde New Game até os créditos nas quatro edições. As Ligas foram vencidas e os saves retomados com progresso anterior preparado. As missões e as interfaces possuem verificações próprias, mas isso não comprova todas as combinações de ordem, diálogos e balanceamento em uma campanha completa. Relate a edição, o local e um save ao encontrar um problema.

Saves antigos não são compatíveis com a Bag ampliada. A ROM mantém o formato histórico de metadados Game Freak; seu campo de um byte para o tamanho do bolso de itens é limitado a 255 para ferramentas externas. O motor e a Bag usam a capacidade real de 620; um editor externo deve conhecer este formato de save.

A alpha anterior de 64 camadas permanece preservada em `playable/`, com suas próprias evidências. Seus relatórios não são apresentados como testes das novas ROMs.

O PWT atual passou por inspeção das 446 equipes elegíveis nas quatro edições, instanciação das 162 identidades na arena e oito torneios Gen 1–4 completos (57 batalhas) e torneios completos nas gerações 6 e 9. Foram aprovados 65 cenários de histórico, restrições e PP, mais cinco de Encore; a auditoria de atributos atual conferiu as 91 Megas da referência, incluindo Mega Dimension. A apresentação é adaptada à GBA. A auditoria de todos os times canônicos de personagens modernos ainda está pendente; veja o documento do PWT.

## Porto de Fuchsia / Rota 19

Terminal de Slateport sobre a água no oeste, barco médio junto à ponte e um único barqueiro interno com o navio grande. A camada `fuchsia-harbor` sucede `lavender-harbor`. Os outros portos, atlas e treinadores permanecem inalterados. Validação física de portas, menus, viagem a Pallet, colisões e save/continue na base e nas quatro edições; reprodução independente da camada e conferência de 31.051 arquivos não alterados. Evidências anteriores permanecem históricas, com seus hashes originais. [Imagens](../../docs/porto-fuchsia.md).

## Cinnabar, Cerulean e Petalburg

A camada `three-harbor-terminals` sucede `fuchsia-harbor`. Fachadas nos limites pedidos: Cinnabar `(4,11)..(10,14)`, Cerulean `(61,6)..(67,9)` e Petalburg `(13,47)..(19,50)`. A porta de Petalburg está centralizada em `(16,50)`, com o evento do rival alinhado. A ponte de Cerulean avança quatro tiles para baixo nas duas colunas finais. Cada porto tem navio grande, um capitão interno e barco médio exterior. Vermilion, Pacifidlog, outros portos e atlas preservados. Os serviços locais do Mr. Briney continuam pela sala nativa. [Imagens, acessos e validação](../../docs/portos-cinnabar-cerulean-petalburg.md).

## Oceano integrado e seis ligações anotadas

As camadas `continuous-ocean`, `annotated-world-links` e `surf-cave-coasts` sucedem o PR #90 (`mossdeep-harbor` e `dewford-island-harbor`). Cinco novas passagens de Surf e o acesso existente Seven Island–Tanoby aparecem no atlas e no zoom; duas junções adicionais mantêm o mar conectado. Pedras fecham as bordas sem saída em 65 trechos. As 15 cavernas têm ramais visíveis; a entrada de Dimensões foi corrigida. Nove trechos vazios receberam ilhas de areia com treinadores. Água, animação e iluminação são comuns a Hoenn/Kanto/Sevii. Os eventos e os terminais aprovados são preservados. [Mapa, vídeo, ligações e alcance da validação](../../docs/oceano-integrado.md).

## Cavernas anotadas e ROM de inspeção

A camada `surf-review` sucede o PR #91. Oito cavernas de Surf usam o mesmo modelo externo completo e oito salas distintas; seus lendários vêm das cavernas mais cheias, preservando espécies e flags de captura. Artisan Cave ganha um terceiro acesso, por Surf. Pedras completas e com colisão delimitam 88 rotas e os oito acessos novos, com aberturas nas conexões reais. As quatro ROMs normais e a ROM de teste compartilham geografia. O modo de teste possui identificação própria e desativa encontros aleatórios e abordagem automática por um registro de ROM, separado das regras normais. [Arquivos, imagens e alcance da validação](../../docs/revisao-surf-cavernas.md).
