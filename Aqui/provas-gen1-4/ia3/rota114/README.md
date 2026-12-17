# Rota 114 · Saída pelo recife

**17/12 · [Correção da câmera na saída sul](divisas/README.md).** Normal `e9588068` e Hard `50f35691`. As imagens distinguem a fileira de recifes do bloco indevido que aparecia abaixo dela. Para jogar, use os [downloads](../../../../roms/README.md) e Continue com o save de bateria.

> **Atualização após o #262.** A [foz integrada](../../../provas-ia2-gen1-4/foz/README.md) usa os mapas 96.7 e 96.8 e o recife de 92.69. Os ensaios anteriores da Rota 114 abaixo ficam como histórico, com as respectivas bases originais.

17/12 · [Caso 10 · Conferência do #264](braco/README.md). O Pages publicou Normal `cf732c4d` e Hard `73610dd5`. O #265 verifica as quatro saídas pelo recife 92.69 e guarda o braço de 92.74 como ensaio separado. As duas soluções usam o mapa 96.7 e a entrada do Continue em `0x4F3900`. Não empilhar os patches nem trocar os saves de teste.

## Histórico

**Escopo anterior da IA 3 · [teste local da foz](piloto/README.md).** Usar `piloto/local.py` e retornar na primeira casa editada da Rota 115. As viagens longas abaixo pertencem ao histórico. Preservar os registros sem repetir visitas a lugares prontos.

**[Conferência restrita após o #259](../../../provas-ia2-gen1-4/piloto-rio-114/FAIXA.md).** A tabela por casa e as capturas cobrem só a faixa alterada de 95.67. Em 162 casas por edição o marcador sai do azul nos dois zooms. Conservar os trajetos anteriores como histórico sem refazê-los em locais concluídos.

**Continuação da IA 2** · [Piloto após o #258](../../../provas-ia2-gen1-4/piloto-rio-114/README.md). As três faixas foram atravessadas com os saves do rio e do mar. Manter o bloqueio como controle da ROM publicada até o aceite do corredor.

**Caso 10 do [alerta #234](../../../alerta-visual-234/README.md) em aberto.** No par Gen 1–4 do [#253](../../../../mods/hoenn/gen1-4-nicolas/manifest.json), dá para entrar no lago inferior pela margem leste, subir a cachoeira com Waterfall e descer de volta. A oeste, o jogador fica parado na última casa de água. Pelo lado de fora há um recife. Para chegar a Cinnabar ou à Rota 115 foi preciso começar uma segunda partida no mar.

| Margem oeste da Rota 114 | Corredor marítimo, de frente para o recife |
| --- | --- |
| ![Surf na borda oeste após 60 quadros](com-oeste-depois.png) | ![Recife à direita do jogador](mar-recife-depois.png) |
| ![Atlas do rio em 2×](com-rio-atlas-2x.png) | ![Atlas do mar em 2×](mar-mar-atlas-2x.png) |

## Prova nas duas edições

Gravei no mGBA **12 saves por edição**, cada um com SAVE pelo menu, encerramento do núcleo e Continue. O [arquivo de provas](provas.zip) guarda as 24 baterias, seis registros de percurso e 332 imagens. Oito são panoramas dos quatro mapas nas duas edições. As outras 324 são capturas de 240 × 160. As imagens desta página são cópias da Normal. A Hard tem pasta própria.

| Sem Waterfall | Com Waterfall | Continue acima da queda |
| --- | --- | --- |
| ![A parede de água impede a subida](sem-queda.png) | ![Pergunta para usar Waterfall](com-queda.png) | ![Retomada no lago superior](com-alto-continue.png) |

1. **Rio, zero insígnias nos três grupos.** Usei cópias da [partida de Pallet](../../../integracao-ia1-pos-210/provas/saves.zip) com Squirtle nível 5. Preparei Surf nas duas cópias e Waterfall em apenas uma. A partida começa a pé em (13,16) na Rota 114, mapa 0.29. O diálogo de Surf permite entrar em (12,16). Em (10,13), de frente para norte, A abre a pergunta de Waterfall apenas com o golpe. Insistir para cima pode virar o personagem para sul pela corrente. Sem o golpe, o jogador permaneceu embaixo. Com ele, passou por y=12, 11 e 10 até (10,9), salvou e desceu após Continue.
2. **Saída oeste.** Nas quatro partidas, com e sem o golpe, o jogador alcançou (0,16). Segurar ← por 60 quadros, salvar, reiniciar e repetir deixou o personagem na mesma posição, ainda em Surf. Foi possível regressar a pé à margem inicial. A árvore e a encosta na extremidade da água continuam cortadas na câmera.
3. **Mar, 24 insígnias.** Usei as baterias de Lilycove do [balcão da IA 2](../../../provas-ia2-gen1-4/crise-sootopolis/ilhas-228/balcao/). Partindo de (6,17) em Sea211, segurar → por 60 quadros confirmou o bloqueio. A partir desse mesmo save, as duas viagens abaixo ocorreram em sequência, inclusive os dois retornos. As chamadas do PokéNav foram fechadas pelos botões. Não há passagem direta de Scene041 para Coast15 no percurso observado. O jogador passa por Sea264, Scene044 e Sea271.

| Destino a partir de Sea211 | Ida | Volta | Divisas por sentido | Após Continue |
| --- | ---: | ---: | ---: | --- |
| Sul de Cinnabar, mapa 37.8, (9,18) | 223 | 223 | 10 | ![Surf em Cinnabar](mar-cinnabar-continue.png) |
| Água da Rota 115, mapa 0.30, (5,35) | 89 | 89 | 7 | ![Surf na Rota 115](mar-rota115-continue.png) |

Cada edição registra 624 passos marítimos e 34 travessias de divisa, com imagens antes, durante e depois. Os registros do rio acrescentam 30 passos de Surf por partida, além da entrada, saída e movimento da queda. A equipe permaneceu igual em cada reinício. Entre salvamentos no mar, alguns membros ganharam amizade. O [teste independente](../../../../tools/hoenn/test_route114_surf.py) compara os dois blocos de cada bateria, a cópia da gravação anterior, o jogador, a equipe, as insígnias, os comandos e as divisas.

## Onde falta a ligação

O [leitor dos mapas compilados](costa.py) encontrou a palavra livre `0x1189` em (0,16). A única conexão para oeste de 0.29 começa em y=40 e aponta para a Rota 115. Em y=17 e 18, a borda x=0 tem `0x15F9`. Retirar essas duas pedras ainda deixaria o rio sem vizinho.

Tomando o canto da Rota 114 como (0,0) e acumulando os deslocamentos recíprocos **pelo trajeto sul**, a casa navegável (6,17) de Sea211 fica em (−65,16). O recife de (7,17) fica em (−64,16). A distância entre as bordas é de **63 colunas**, de −63 a −1. É uma medição local. Falta conferir a ocupação, os bancos e as câmeras antes de escolher a geometria.

| Posição | Marcador no Atlas em 1× e 2× |
| --- | --- |
| Rota 114, água inferior | (17,76) |
| Sea211, defronte ao recife | (13,70) |
| Cinnabar, junto ao porto | (33,62) |
| Rota 115, próximo a Meteor Falls | (18,77) |

Os dois pontos na mesma linha física têm **seis pixels de diferença na vertical** no Atlas. Um canal reto de 63 colunas sem rever a projeção poderia deslocar o marcador. A IA 2 é responsável pelos exteriores de 0.29 e 0.30. Ao integrar a saída, a IA 3 deve verificar o encaixe com a malha marítima, o retorno, os dois níveis de zoom e as câmeras nos dois sentidos. A IA 5 confere encontros e AREA. Preservar o mapa aprovado e os registros históricos retirados de circulação. A diferença observada exige conferir a projeção antes de propor qualquer edição da arte.

## Limites

As posições iniciais, os golpes do teste do rio e o contador de Repel foram preparados em cópias antes do primeiro SAVE de cada cenário. Depois dele, apenas comandos e leituras. Os panoramas usam posicionamento assistido em execução separada. Esta prova não cobre a obtenção dos golpes, o trajeto desde Pallet ou Lilycove, a entrada em Meteor Falls, a ecologia, todas as fases de animação nem a campanha inteira. O controle negativo do oeste continua obrigatório até existir a ligação.

## Repetição local

Use o par de `roms/` de [3b9e2682](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/tree/3b9e26828471497b084c94d1c4ccfa86ecbf0f68), Python com Pillow e a biblioteca mGBA de [Water Path](../water-path/README.md#repetição-local). Execute da raiz com `BRIDGE` apontando para a biblioteca e diretórios novos. Os arquivos de prova são de teste. Mantenha suas partidas pessoais separadas.

```bash
export PYTHONPATH="$PWD/tools/hoenn"
case10=Aqui/provas-gen1-4/ia3/rota114
python3 "$case10/travessias.py" "$BRIDGE" /tmp/rota114-base
python3 "$case10/visao.py" "$BRIDGE" /tmp/rota114-base
python3 -m unittest discover -s tools/hoenn -p test_route114_surf.py -v
```

Para uma candidata, use o [teste da ligação](ligacao.py) com as ROMs da candidata na pasta indicada. Ele abre diretamente os quatro saves antigos do rio, sem reposicionar o personagem. Exige saída oeste, caminhos recíprocos em água de altura 1 e percurso real de ida e volta pelos controles, com SAVE e Continue nos destinos e regressos. A busca por terreno é só o planejamento. A inspeção visual do GPS e das divisas continua necessária.

```bash
python3 "$case10/ligacao.py" "$BRIDGE" roms /tmp/rota114-ligacao
```

**No #253 esse último comando termina com código 1** nas quatro partidas por falta de conexão. Os testes da base histórica passam justamente quando preservam a evidência do defeito. As duas ROMs, o Atlas e os patches permanecem inalterados.

| Arquivo | SHA-256 |
| --- | --- |
| Normal | `669a6326f5c3e851e04442cf2ba703f5dfbe0858af4b70545e99e076532e0158` |
| Hard | `699ee8e295302d05d05c252e080ae8f2dc1f89b3f189f42d105ce40a12087edd` |
| [Atlas Gen 1–4](../../../../mods/hoenn/gen1-4-lavender-lunar/mapa.png) | `b906f34776341fe62d6e68da4d12ee7ba4a743a94a00213d919d5f3cd06a30c5` |
| provas.zip | `c9235edca4fbeefafb6696fc510e32b619cb06c4d572ffac8ecf88a775c1d95f` |

## Comparação independente com o #254 da IA 2

A [candidata c3bd0be9](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/pull/254) muda o cais de Cinnabar. Abri **as 24 baterias anteriores** nas duas ROMs correspondentes dessa candidata. Cada uma preservou posição, modo, altura e terreno. O save do mar voltou a percorrer os 624 passos e 34 divisas em cada edição. O GPS e a posição de chegada sob o cais permaneceram iguais. O conjunto produziu **32 novos saves** com reinício, incluindo os dois destinos e os dois regressos por edição. A saída oeste do rio continuou reprovada nas quatro partidas.

[Comparação, comandos, baterias, manifesto e capturas](costa-254.zip) · [Leitor das duas gravações de cada bateria](test_retomadas.py) · [Teste em mGBA](retomar.py). A candidata foi lida em pasta separada, sem substituir os downloads do projeto.

| Candidata do #254 | SHA-256 |
| --- | --- |
| Normal | `318566bf4b0aa8067c58d0f79d7294f17d7a2ea36beddb2a674df630ee73ce86` |
| Hard | `79d0515ecb4591748bba4e2f99c1d00609a158a2fcc82c368c6a15a011a4ace3` |
| costa-254.zip | `fe40d524b2d5e31242e2cfabd5fbadef4afc9029a3b50f70cb5aa53d9d7167f8` |

Para repetir, aponte `COSTA` para a raiz da revisão c3bd0be9 e mantenha as variáveis do exemplo anterior.

```bash
python3 "$case10/retomar.py" "$BRIDGE" "$COSTA/roms" "$COSTA/mods/hoenn/gen1-4-costa-234/manifest.json" /tmp/rota114-254
python3 -m unittest discover -s "$case10" -v
python3 "$case10/ligacao.py" "$BRIDGE" "$COSTA/roms" /tmp/rota114-ligacao-254
```

## Conferência do site em 16/12/2026

O [teste no endereço público](pages-253.json) abriu as cinco edições no Chromium. Os arquivos baixados da Normal e Hard e o manifesto `games/versions.json` coincidiram byte a byte com a montagem local. O [mapa específico da Gen 1–4](https://brunotellesbt-sys.github.io/AiKalicaAiCrlBR/atlas-gen1-4.png) também coincidiu com `mapa.png`. O site mantém `atlas-atual.png` para o mapa geral. Esta rodada não fez publicação.
