# IA 1 · Lavender, campanha e compatibilidade de saves

## Montagem sobre o #175

A IA 1 autenticou os dois downloads do #161 e montou as candidatas em `main` no commit `787918c`. Aplicou a costa do #169 e compôs a loja de Dewford do #170, o recorte de Lavender, a Good Rod já incluída no circuito do #174 e a primeira visita a Four Island do #175. O #173 acrescentou as provas da IA 4 para os oito ginásios e o estojo. Os testes da presente montagem constam por hash e por edição. [Patches e reprodução](../../mods/hoenn/gen1-4-lavender-campaign/README.md) · [Resultados](campanha-comum.json)

## Lavender em jogo

O terreno, a tabela usada no Dive/Emerge e os dois zooms do Atlas incorporam as 35 marcas de rota removidas. As 1.836 posições se distribuem por 19 mapas. A montagem preserva as demais grades e compara as conexões e as saídas fixas dos 2.047 mapas com a campanha pública. A IA 1 moveu os três nadadores com a identidade, o script, a orientação e o alcance originais. A checagem usa os mapas carregados pelo mGBA. [Montagem do terreno e eventos](lavender_campanha.py) · [Teste de campo](lavender_campo.py)

Na Normal e na Hard, o mGBA confirmou as três barreiras, a ida e a volta pelas entradas norte e sul do porto e os 336 passos do corredor principal entre as duas extremidades do recorte. Foram usados saves de Surf com a posição inicial preparada, encontros aleatórios suprimidos e controles do jogo para as travessias. Também passaram os cinco barcos, três viagens à Frontier, as rotas A/B/E, os saves de geometria v9 e o reparo de Matt. O teste de Four Island entrou pela costa oeste e por terra, fez SAVE/Continue e voltou. [Portos](portos.py) · [Four Island e 2.047 mapas](mapas_e_ilha.py) · [Mapa e Pokédex nos dois zooms](atlas_nativo.py)

## Porygon e o terceiro rival

No #174, o capítulo e o circuito gravavam em `0x4083`. Em ambas as edições, começamos Porygon, vencemos o primeiro rival pelos controles e observamos a mudança de `1` para `0x6d41` na etapa do capítulo. A candidata comum preserva `0x4083` para Porygon e grava as vitórias em dois bytes reservados do perfil, `SaveBlock2 + 0x9a`. No binário Gen 1–4, o protagonista e sua confirmação ocupam `0x98` e `0x99`. O Continue também converte as vitórias de um save antigo do circuito. Quando a etapa anterior de Porygon já foi destruída pelo #174, o capítulo reabre no início. [Rotinas de save](circuito-save.s) · [Reserva original do perfil](../../tools/hoenn/prepare_persistent_avatar.py)

Nas duas edições, começamos o capítulo, vencemos os quatro rivais, salvamos, reabrimos e avançamos Porygon para a etapa 2. O segundo Continue preservou a etapa e as quatro vitórias. Para isolar a gravação, os duelos usaram o primeiro Pokémon com golpes, PP e atributos preparados. A loja de Dewford também passou no percurso do porto, no estoque, na compra, nos limites de EV e no SAVE/Continue. Em Pallet, o pai entregou uma Good Rod, a bolsa preservou o item e as duas flags dos pescadores continuaram ativas após o Continue. [Reprodução da campanha e dos saves antigos](campanha_nativa.py)

## Integração seguinte

A IA 3 cuida dos saves nas três faixas retiradas em Lavender. A IA 5 confere as indicações AREA com a nova geografia. As provas desta etapa verificam a renderização da Pokédex e o terreno pelo qual o jogador pode navegar. A homologação da rodada ainda inclui as posições antigas de Surf, os habitats e os lotes novos de campanha.

O #176 veio depois desta montagem. A revisão `third_rival_gates.c` consultada ainda lia as vitórias de `0x4083`. Ao compor essas travas sobre a candidata comum, elas precisam consultar o novo registro. A rotina que retorna a palavra das vitórias está em `0x084e9801` (Thumb). Os quatro bits baixos indicam os portos concluídos quando a tag superior é `0x6d40`. [Travas propostas no #176](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/pull/176)
