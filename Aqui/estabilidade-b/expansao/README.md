# IA B · Travessias e eventos depois do #381

[Normal](Normal.zip) · [Hard](Hard.zip) · [Como repetir](../../../tools/stability/README.md) · [Aviso #376](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/376)

Base `8c5e2e3b`. Essas provas usam os arquivos jogáveis e o projeto Porymap do #381 sem alterar seus bytes.

| Edição | SHA-256 da ROM |
|---|---|
| Normal | `4fcd2d34d0ce7759fa136a13cb22acfa981e72b3a5ab4b212942f9eedb03c9ba` |
| Hard | `ce377ee38c3d4971ae7f445b0fc4a659b71dc61bdcac7be7e5fcbd8008eff98f` |

## Correções do catálogo

A [execução da main](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/actions/runs/52856355561) falhou em dois testes. O teste de Celadon ainda cobrava as posições anteriores ao #380. No canal 96.9, os nadadores 4, 6 e 7 passaram de (42,61), (28,31) e (23,44) para (42,60), (28,32) e (25,44). O teste confere posição, direção e alcance dos oito nadadores no ZIP do Porymap e compara os eventos completos com as duas ROMs. A prova da construção original continua separada.

Habitats executa a regressão isolada com `python3 -BS`. A leitura da camada #381 importava o exportador do Porymap, que carregava Pillow e interrompia o teste com `ModuleNotFoundError`. A importação passou para a construção do projeto. O teste continua isolado e os dez controles negativos foram recusados. Os oito testes dos dois módulos passaram.

A comparação histórica de Habitats sinaliza mudanças em 12 mapas desde o #230, entre eles Fallarbor, rotas 104, 114 e 115, Pallet, Vermilion e Cinnabar. Essas mensagens pedem revisão em campo. A conferência das tabelas de encontros não certifica o visual desses mapas.

## Medição no mGBA

| Operação ou medida | Normal | Hard |
|---|---:|---:|
| Falhas reproduzidas na versão do #374 | 5 | 5 |
| Telas de alocação entre essas falhas históricas | 2 | 2 |
| Divisas na ROM atual | 20 | 20 |
| Travessias alternadas, 15 idas e 15 voltas por divisa | 600 | 600 |
| Travessias adicionais na sessão combinada | 4 | 4 |
| Aberturas e fechamentos do menu inicial | 30 | 30 |
| Entradas e saídas do porto com cancelamento da viagem | 20 | 20 |
| Batalhas vencidas com retorno ao campo | 10 | 10 |
| Ciclos de SAVE, reinício e Continue | 5 | 5 |
| Amostras nas séries atuais e sessão combinada | 21.671 | 21.748 |
| Pico observado de memória ocupada, em bytes | 87.844 | 87.844 |
| Mínimo observado de memória livre, em bytes | 27.260 | 27.260 |
| Máximo de buffers pendentes durante a operação | 2 | 2 |
| Buffers pendentes nas conferências em campo | 0 | 0 |
| Telas de erro de alocação na ROM atual | 0 | 0 |

As oito divisas do #375 foram mantidas. As 12 novas séries estão em `final/` nos dois arquivos. O nome indica o par e o primeiro bloco de cada linha abaixo identifica a rota de partida.

| Rota | Divisa | Origem e destino em coordenadas locais |
|---|---|---|
| 26 | Celadon–Vermilion | 96.9 (51,61) ↔ 37.5 (0,21) |
| 26 | Celadon–Cycling | 96.9 (18,69) ↔ 96.12 (66,0) |
| 66 | Sea224–Four Island | 92.24 (4,0) ↔ 37.15 (12,39) |
| 92 | Sea417–Ever Grande | 94.17 (0,5) ↔ 0.8 (39,74) |
| 90 | Sea425–Sea452 | 94.25 (0,19) ↔ 94.52 (0,4) |
| 90 | Scene074–Sea451 | 94.27 (0,14) ↔ 94.51 (2,4) |
| 28 | Sea006–Sea005 | 90.6 (0,4) ↔ 95.33 (13,4) |
| 51 | Sea022–Scene004 | 90.22 (19,5) ↔ 90.26 (0,5) |
| 56 | Scene014–Three Island | 90.66 (3,0) ↔ 37.49 (13,26) |
| 31 | Sea081–Coast25 | 90.81 (0,5) ↔ 90.91 (7,4) |
| 48 | Cave08–Sea124 | 90.95 (14,35) ↔ 91.24 (18,0) |
| 32 | Scene016–Sea115 | 90.98 (20,27) ↔ 91.15 (8,0) |

Em Four Island, a primeira chamada bloqueia o controle e desloca o jogador para (11,39). O teste exige o evento, termina o diálogo com B e volta a (12,39) antes de regressar à Rota 66. No porto, o teste entra pela porta em 96.9, vai a pé até (15,12) em 96.10, abre os destinos e cancela. Depois de cada saída, retorna a (22,15) com controle, progresso preservado e 104.224 bytes livres.

O monitor usa cópias de baterias, texto rápido e execução acelerada. Um warp prepara o ponto inicial de cada série, do porto e das lutas. Os passos, diálogos e batalhas usam os controles do jogo. Em `374/` ficam os casos históricos com falha esperada. Em `final/` ficam as leituras atuais. Compare o espaço livre e o maior bloco contíguo ao voltar ao mesmo lado depois de estabilizar. Os resultados se limitam a esses percursos e às amostras registradas.

## Integração

O GitHub recusou a criação da regra obrigatória com HTTP 403 para a integração disponível. Até a [ativação administrativa](../../../tools/stability/README.md#proteção-de-main) e uma prova de bloqueio, confira o resultado de Game Stability em cada PR antes de integrar.
