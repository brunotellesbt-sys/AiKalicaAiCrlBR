# IA 6 · Acesso e retorno dos interiores da Gen 1–4

**165 de 166 IDs (99,4%) com percurso nas duas edições**, somando 163 na composição de interiores e AREA do #187, a oficina após o reparo e o caminhão em duas aberturas. A contagem mede o acesso testado na fila da IA 6. Uma porta visitada não comprova todas as entradas, missões ou fases do mapa.

[Índice dos 166 IDs](matriz.tsv) · [Normal](Normal.zip) · [Hard](Hard.zip) · [BPS e reprodução da oficina](../../../mods/hoenn/gen1-4-lavender-workshop/README.md)

| Grupo | IDs por edição | Evidência |
| --- | ---: | --- |
| Salas com SAVE | 103 | Entrada a partir de outro mapa, SAVE pelo menu, reinício do emulador, Continue e saída de volta ao mapa de origem. |
| Salas de estar e quartos | 58 | 29 percursos de cidade a quarto e de volta. Cada percurso cruza a sala nos dois sentidos e grava no quarto. |
| Hall da Fama de Kanto | 1 | Vitória sobre o campeão 1475, cena com Oak, gravação automática e Continue no quarto em Pallet. |
| Tenda de Verdanturf | 1 | Inscrição de três membros da equipe, entrada na arena, desistência pelo menu de batalha, retorno à cidade, SAVE e Continue. |
| Oficina em Lavender | 1 | Acesso desde a rua, SAVE na oficina, reinício, passagem pelo segundo andar da torre e retorno à rua. Também recuperamos o save preso no patamar. |
| Caminhão | 1 | Quatro partidas novas, uma por região em cada edição, da tela de título até a chegada à residência. |
| Casa de Briney na Rota 104 | 1 fora da contagem | O save preparado dentro da casa permite sair. A tentativa de entrar pela porta da rua leva ao porto de Petalburg. |

## Abertura e portas substituídas após o #195

| Pallet na Normal | Littleroot na Hard | Saída em Mossdeep na Hard |
| --- | --- | --- |
| ![Escolha de Pallet](pallet.png) | ![Escolha de Littleroot](littleroot.png) | ![Fachada do porto de Mossdeep](mossdeep.png) |

[Quatro partidas novas, quatro baterias de teste, controles e capturas](abertura-e-portos.zip)

O caminhão 25.40 usa uma transição de abertura. Na candidata do #195 sobre a base dos PRs #192 e #193, iniciei cada jogo com uma bateria vazia, escolhi FAST em OPTION e segui pelo menu NEW GAME. O avanço rápido permaneceu ligado. Nas duas edições, confirmei Littleroot em Hoenn. Em outra partida usei B para reabrir a escolha de região e confirmei Pallet em Kanto. O jogador saiu pela direita e chegou à residência escolhida sem insígnias ou equipe. Essas aberturas foram feitas só com os controles. [Preparação da abertura](../../../tools/hoenn/prepare_birth.py)

A [adaptação histórica para Mossdeep](../../../tools/hoenn/prepare_briney_mossdeep.py) reaproveitava o interior da casa 17.0 com o ID 76.30. Os dois mapas conservam a mesma planta e saídas diferentes. Na candidata atual não encontrei porta fixa que leve para dentro de nenhum deles. Em cada edição, posicionei o jogador dentro de cada casa em (5, 7), salvei pelo menu, reiniciei o emulador e saí a pé. Depois entrei pela fachada e voltei à rua.

| Pasta por edição | Saída do save | Destino ao voltar pela porta |
| --- | --- | --- |
| `rota` · 17.0 | Rota 104 (16, 51) | Porto de Petalburg (11, 14) |
| `ilha` · 76.30 | Mossdeep (5, 31) | Porto de Mossdeep (11, 14) |

**Limite da contagem.** A casa 17.0 é o único ID da fila sem entrada jogável comprovada. A prova confirma a saída de um save preparado. O segundo ID, 76.30, serve de comparação e fica fora da fila. Não alteramos portas nem removemos mapas. A equipe de integração ainda precisa repetir o trajeto da oficina na montagem pública.

## A escada da oficina

| Volta antes do reparo | Mesmo ponto com saída livre | Continue na oficina |
| --- | --- | --- |
| ![Patamar isolado](antes.png) | ![Escada e caminho inferior](depois.png) | ![Interior da oficina](oficina.png) |

As capturas são da Normal, sobre o #192. A primeira mostra o problema reproduzido nessa base. A segunda vem de um save anterior do #187, reaberto na candidata corrigida. A escada para a oficina fica à direita da escada original. Aproxime-se por baixo e pressione direita no patamar. Na volta, desça para alcançar o corredor.

Em cada arquivo ZIP, a pasta `torre/base/antes` contém a bateria antiga do #187. Em `torre/v11`, `torre/eon`, `torre/birth` e `torre/recovery`, a pasta `antes` reproduz o defeito na base indicada. A pasta `novo` registra o percurso desde a cidade. A pasta `antigo` abre a bateria antiga, sai a pé, salva na rua e faz outro Continue. O ensaio antigo começa na oficina para reproduzir a saída sem pressupor acesso pela torre.

A pasta `legado` registra a abertura das [baterias de Cresselia, Darkrai e Shaymin](../../provas-gen1-4/ia4/camaras/antes-de-lavender/README.md) na candidata com a correção sobre o #190. O teste conferiu mapa e posição. As capturas originais continuam como evidência da IA 4.

## Como ler as provas

A [matriz original](../primeira-rodada/interiores.tsv) fixa os grupos, números e hashes das grades. O ID desta planilha é a posição da linha a partir de zero. A coluna `pasta` identifica as provas. Há **149 baterias por edição** (147 no arquivo principal e duas no complemento de abertura e portos), incluindo reproduções de falha e testes de migração. Duas linhas de uma casa usam a mesma bateria. Há registros separados para a tenda, o porto e a Liga.

O lote de 163 IDs usa [a composição de interiores e AREA do #187](../../../mods/hoenn/gen1-4-wishstar-clue/interiores-area/validation.json), Normal `cd7dc795` e Hard `aa8a01e5`. O verificador de ROM também conferiu as 166 grades, dimensões e contagens de portas nas bases dos quatro patches. Os percursos gerais pertencem à composição em que foram executados. Só a oficina teve o percurso completo repetido nas quatro variantes.

Usei RetroArch com núcleo mGBA, avanço rápido nativo e texto FAST. Nos percursos com bateria preparada, usei cópias do [save histórico de Kanto com 24 insígnias](../saves/normal-campeao-kanto-e-hoenn.sav) nas duas edições. Essa bateria registra o protagonista 3 e origem 1. O teste compara a equipe, as insígnias e os marcadores com os dados da própria partida. A preparação posiciona o personagem no mapa de partida. Depois, o percurso usa os controles. São testes dirigidos de acesso.

- Preparei a residência e a região nas variáveis `0x40f7` e `0x40fd`. A sala usa o ID da casa original em memória. A combinação de residência, passagem ao quarto correto e retorno à cidade distingue as salas.
- As variáveis da coluna de notas isolam a fase de Birch, a do Centro Espacial, as salas 1, 3 e 4 da Trick House e o estado de Scott no S.S. Tidal. Na Trick House, testei a entrada e o retorno pela porta inicial. A solução dos enigmas fica fora desse ensaio.
- O oitavo andar da Silph foi alcançado pelo segundo. Um teletransporte dentro do próprio oitavo andar ficou fora da contagem. As duas cabines do S.S. Anne exigiram vitórias sobre os treinadores 1176 e 903.
- A Liga cura a equipe ao registrar o título. A bateria gravada no Hall da Fama conserva a equipe curada, e o Continue leva a Pallet. Na Hard, o primeiro combate terminou em derrota. A prova registra a vitória na nova tentativa. Na tenda, a atendente grava a inscrição antes da partida. O SAVE na rua é a geração seguinte.

Execute `python3 -B Aqui/ia6-kanto/interiores/conferir.py` na raiz do repositório. O programa lê as baterias, os registros e os arquivos de referência, sem executar o emulador. Verifica setores, gerações, dados da equipe, controles, posições e relações entre entradas e retornos. Cada tripla de controles guarda o primeiro quadro, a duração e a tecla. Os códigos são 0 para espera, 1 para B, 8 para Start, 16 para cima, 32 para baixo, 64 para esquerda, 128 para direita e 256 para A. Os registros com posição preparada começam no quadro 1900. Os reinícios começam no quadro zero.
