# IA 3 · Surf nas Rotas 130 e 131

A IA 3 revisa costas, rotas de Surf, portos, treinadores, rochas, mergulho e entradas vistas do mar em Pokémon Journey Gen 1–4 Normal e Hard. O primeiro lote cobre a triagem das 944 entradas e um piloto jogável de velocidade em Hoenn. A base da branch é `4037467729fa85b9c874db672a09b169393efe98`. As duas revisões posteriores à base do inventário `88334274` alteraram documentação e provas. Os arquivos das ROMs, patches e mapas usados pelo piloto coincidem nas duas revisões. [Comparação das bases](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/compare/88334274...40374677) · [Plano da equipe](../../PLANO-SEIS-IAS-GEN1-4.md)

## O que ganhou com o fast-forward

O piloto usou o núcleo mGBA do emulador distribuído com o jogo, executado no Chromium. Cada viagem saiu da Rota 130 em (2, 22), seguiu para oeste e voltou por controles. A viagem curta fez a volta em (0, 22) da própria rota. A segunda atravessou até (59, 22) da Rota 131. Em ambas foram aguardados 45 quadros na outra ponta e 45 após o retorno. A medição inclui essas esperas e termina com a leitura da posição final. Valores em segundos de relógio, mediana de três repetições de cada velocidade na primeira execução.

| Edição | Rota 130 a 1× | Rota 130 a 4× | Rota 130 ↔ 131 a 1× | Rota 130 ↔ 131 a 4× |
| --- | ---: | ---: | ---: | ---: |
| Normal | 2,0663 | 0,5289 | 2,5163 | 0,6437 |
| Hard | 2,0657 | 0,5311 | 2,5168 | 0,6440 |

A redução foi de 74,3% a 74,4% nos percursos medidos. As 24 tentativas atingiram as coordenadas esperadas nos dois extremos. O piloto leu a posição a cada poucos milissegundos para soltar o direcional. A variação resultante foi de 124 a 126 quadros dentro da rota e de 151 a 153 com a divisa. Os resultados brutos preservam quadros e segundos por repetição. [Primeira execução](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/actions/runs/46503812415) · [Medições](medicoes.json)

**Texto rápido.** Em cada edição, a IA abriu OPTION pelos controles, selecionou TEXT SPEED → FAST e verificou a palavra FAST destacada antes de voltar ao campo. O ganho medido acima é do avanço rápido com o texto já em FAST nas duas velocidades. A comparação anterior da IA 5 mediu a fala da Titan Cave em 229 quadros com MID e 61 com FAST. [Ensaio da Titan Cave](../../IA5-VELOCIDADE-E-TEXTO.md)

**Estado inicial.** Cada ROM foi reconstituída em diretório temporário com os seis patches até a correção da arena. A IA usou uma cópia da bateria histórica de Surf, reiniciou o jogo, entrou por Continue e conferiu a posição em RAM. Em seguida guardou um estado próprio da edição e o restaurou antes de cada repetição. As leituras de posição não escrevem no jogo. O piloto dispensou cheats. O deslocamento até o início da Rota 130 fica fora do cronômetro. [Save de partida](../../../docs/design/neighbor-layout-camera-review/native-v7/Route130-Route131-controller-save.sav) · [Manifesto da versão](../../../mods/hoenn/pwt-arena-positions/validation.json)

| Arquivo usado | SHA-256 |
| --- | --- |
| ROM Normal | `a43b89a54f5905cf774c3b14210a524405dcce03f75e7e0b9e41f34b030ba217` |
| ROM Hard | `cdbe7d577e0239722542bd0ccbe2cc164f0dcf5fac12e3834d965d0c95901bda` |
| Bateria inicial | `9126e7558396ee3a6c3554ddcf2b9290a7018b43db185aaff8e6bbaf377123a9` |

## A mesma rocha nas duas câmeras

Na Rota 130, o jogador em (2, 22) já consegue ver a rocha que ocupa quatro casas da Rota 131. Na Rota 131, o jogador em (59, 22) vê a mesma rocha de mais perto. Com o emulador a 1×, conferimos 205 pixels de seis tons do objeto antes da travessia, após a entrada e no retorno. Foram três capturas por posição em cada edição, espaçadas por pelo menos 24 quadros. As coordenadas dos seis conjuntos de pixels conferiram em todas as 18 imagens, inclusive com a paleta noturna. A comparação cobre a parte visível da rocha. Colisão, estados da Mirage Island e as demais divisas têm testes próprios pendentes.

As galerias mostram, em ordem de leitura, a opção FAST, a vista inicial da Rota 130, a entrada na Rota 131 e o retorno à Rota 130. [Galeria Normal](galeria-normal.png) · [Galeria Hard](galeria-hard.png) · [Captura histórica de referência](../../../docs/design/neighbor-layout-camera-review/native-v7/Route130-Route131-after-entry-phase0.png)

A primeira tentativa de conferir as câmeras encontrou uma batalha selvagem na Normal. Na Hard, um filtro por cor confundiu a água noturna com a rocha. A comparação corrigida confere a posição de cada um dos seis tons do relevo e permite que a iluminação mude. Na execução final, a Normal teve nove tentativas interrompidas, registradas com a coordenada e uma captura no artefato. Cada repetição começou novamente do estado de partida. A Hard completou as viagens sem interrupções nessa execução. Os tempos da tabela acima vêm do primeiro ensaio, no qual as 24 tentativas completaram o percurso. A economia informada vale para viagens sem batalha. [Diagnóstico intermediário](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/actions/runs/46504644305) · [Execução final e capturas](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/actions/runs/46506143988) · [Código do piloto](piloto/medir.py)

## Triagem das 944 entradas

A [planilha TSV](triagem-mapas.tsv) conserva uma linha por `map_id`. Conferimos os IDs, categoria, layout e efeito direto ou indireto com o inventário. Há 885 rotas marítimas, 40 mapas classificados como portos e 19 subaquáticos. Dos 944, 926 têm efeito direto e 18 dependem de recursos compartilhados. [Fila original](../../mapas-seis-ias-gen1-4.tsv) · [Inventário de mapas](../../../docs/design/revisao-integral-2026-11-26/inventario-mapas.json.gz)

| Classificação na planilha | IDs | Motivo |
| --- | ---: | --- |
| `malha_antiga` | 273 | Mapas identificados por nome na lista de aposentados. Manter na revisão de migrações e referências históricas. |
| `reserva_2x2` | 74 | Nomes da primeira versão do Atlas preservados no registro. Todos conferem com a lista de IDs inativos e têm layout 2 × 2, zero conexões e zero warps no inventário. |
| `prototipo_desativado` | 1 | A travessia antiga `JourneyHoennCrossing` está documentada como desativada. |
| `amostra_aquatica_duas_edicoes` | 209 | Os relatórios HJK das duas edições registram consulta nativa de espécie com coordenada de gatilho. A identificação inicial de mapa era preparada. A travessia por controles ainda exige prova própria. |
| `ligacao_ou_warp` | 386 | O cabeçalho tem conexão ou warp. Esta etapa localizou onde testar o acesso pela campanha. As duas rotas do piloto pertencem a este grupo. |
| `acesso_por_evento` | 1 | O capitão leva o jogador à missão `JourneySootopolisRescue` após Rayquaza. A ausência de conexões e warps no cabeçalho da área é compatível com essa entrada por evento. |

Isso deixa **596 mapas candidatos à revisão jogável** e **348 IDs históricos ou desativados**. As amostras da camada HJK orientam a fila. As evidências novas da compilação atual cobrem os dois percursos acima. Nas colunas de amostras, os quatro números representam área, fase, x e y de um registro da edição. Uma célula vazia indica ausência de amostra correspondente nesse cruzamento. [Censo com lista de aposentados](../../../docs/design/atlas-functional-review-2026-11-23/functional-habitats/graph-bounded.json.gz) · [Lista das 74 reservas](../../../docs/design/atlas-surf-layout/native-chart-connected-review/source/review.json) · [Protótipo desativado](../../../docs/navegacao-e-pendencias-finais.md) · [Censos HJK por edição](../../../mods/hoenn/atlas-route-pruning/evidence/) · [Entrada pelo capitão](../../../mods/hoenn/sootopolis-rescue/README.md)

Há conexões da IA 3 com **22 mapas distintos do lote da IA 4**, entre eles Pacifidlog, Mossdeep e One Island. A próxima divisa oeste da Rota 131 termina em Pacifidlog, na fila da IA 4. A entrega à IA 1 deve apontar os dois lados caso se identifique uma correção. A verificação de todas as divisas, dos portos, dos mergulhos, da colisão das rochas e das migrações continua aberta. [Guia de divisas](../../SKILL-DIVISAS-E-CAMERAS.md)
