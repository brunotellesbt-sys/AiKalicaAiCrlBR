# IA B · Mirage Tower e habitats nas duas edições Gen 1–4

[493 espécies por fase](especies.tsv) · [Indicações alternativas para revisar](revisao.tsv) · [Prova Normal](Normal.zip) · [Prova Hard](Hard.zip) · [Repetir o teste](../../../tools/stability/README.md) · [Aviso #385](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/385)

Base `a1b9a097` após o #388. As duas ROMs são as do #387. Este lote altera os testes e a documentação. Os mapas, a distribuição de espécies e os arquivos jogáveis permanecem iguais.

| Edição | SHA-256 da ROM usada no mGBA |
|---|---|
| Normal | `a8d264d82d431a97f06a706cc325b1c6ca474558c41da6f090ff4d9cb052de70` |
| Hard | `df8927e0c3009df6fd669bb39e94b8815bfe1c2629982cb27962aa3fe86f82a3` |

## O que o jogador pode encontrar

Na **Seafloor Cavern**, siga pela porta norte da entrada até a primeira sala. A coordenada da Pokédex identifica a entrada 24.27. A pista da [tela AREA](../../IA5-ACESSO-E-POKEDEX.md) indica a sala 24.28. Em cada edição o teste saiu de (10,2), atravessou a porta a pé e encontrou **Chikorita, Bayleef e Meganium** em batalhas selvagens separadas com 0, 6 e 12 insígnias. A prova usou passos sem Repel, sem definir o adversário. Outro percurso conferiu a volta à entrada.

A [planilha](especies.tsv) usa o número da Pokédex, o ID e nome do mapa, a coordenada inicial e a direção do passo. L indica leste, N norte e S sul. Cada célula preenchida nas três faixas tem um sorteio do jogo e uma prova de movimento local no mapa correspondente nas duas ROMs. Um traço significa que não há prova comum nessa fase.

| Evidência por edição | Resultado |
|---|---:|
| Contagens de AREA conferidas com o próprio jogo | 493 espécies, 2.374 marcações |
| Espécies com movimento local e sorteio de terra ou Surf | 438 |
| Espécies com indicação especial em AREA | 54 |
| Espécie de ovo sem marcador de mapa | 1, [Phione de Manaphy com Ditto](../../IA5-PHIONE-E-ECOLOGIA.md) |
| Combinações de espécie e fase observadas | 853, sendo 200 com 0–5, 377 com 6–11 e 276 com 12–16 insígnias |
| Percursos com retorno e controle recuperado | 108 em 102 mapas, sendo 79 de terra, 27 de Surf e 2 controles |

Os sorteios usam a rotina nativa da ROM para o ID e o método do marcador. Foram 8.970 chamadas por edição. As insígnias foram preparadas em RAM nos limites inferiores das três faixas. O teste confere o dono da tabela, o cabeçalho de encontros, as famílias e os estágios elegíveis, inclusive as formas aquáticas. A contagem de AREA veio de chamadas nativas, sem abrir manualmente as 493 telas.

Os percursos usam uma sessão separada com texto rápido, um ponto inicial preparado e Repel para isolar o movimento. Conferem ida e volta por botões, modo de deslocamento e liberação dos buffers. Isso comprova a passagem local. O acesso desde o começo de uma campanha com o número exato de insígnias, a captura de cada espécie e os requisitos de todos os eventos especiais ainda exigem outras provas. Consulte também o [registro de acessos do #388](../../mapas-385/README.md).

## Os 12 alertas do #234

Os trajetos abaixo passaram na Normal e na Hard. Cada um inclui a volta ao ponto inicial. Os dois controles não têm cabeçalho ativo nem piso de encontro comum. Em Vermilion o jogo usa a água, mesmo havendo uma tabela de terra. Em Pallet o teste acompanha o canal vertical.

| ID | Mapa | Terra ou controle | Surf |
|---|---|---|---|
| 0.13 | Fallarbor Town | (9,13) L · controle | — |
| 0.19 | Route 104 | (2,7) L | (14,15) L |
| 0.29 | Route 114 | (18,42) L | (1,16) L |
| 0.30 | Route 115 | (4,6) L | (7,40) L |
| 37.0 | Pallet Town | — | (10,23) S |
| 37.5 | Vermilion City | — | (26,32) L |
| 37.8 | Cinnabar Island | — | (4,16) L |
| 37.13 | Two Island | — | (12,11) L |
| 37.30 | Route 12 | (8,114) L | (20,57) L |
| 37.46 | Treasure Beach | (18,33) L | (30,6) L |
| 76.17 | Route 12 Shipyard | — | (20,42) L |
| 87.3 | Fallarbor Gym | (27,32) L · controle | — |

**O que ainda merece revisão.** A [lista de triagem](revisao.tsv) identifica 119 marcações alternativas de 56 espécies em 45 mapas. Todas as 56 tiveram prova comum em outro ponto. A triagem é conservadora. Em 54 casos faltou um par de casas internas padrão, em 22 faltou o gatilho padrão e em 43 faltou uma combinação comum de cabeçalho e família. Conferir margens estreitas, pesca a partir da costa, Dive, terreno temporário, mapas redirecionados e eventos antes de editar os marcadores. A lista não mede defeitos confirmados. Os demais pontos alternativos também não foram todos percorridos.

## Memória da Mirage Tower

A [investigação do #386](../../apoio-a-fechamento-376/README.md) explicou por que comparar a Rota 111 com e sem a torre gerava um falso alerta. O efeito usa um bloco de 200 bytes e um cabeçalho de 16. O Game Stability agora verifica a flag, a tarefa, o ponteiro e o anel de memória em cada travessia, preservando os valores brutos.

Cada edição fez duas séries de 30 travessias pelo contato sul entre as rotas 112 e 111. A semente inicial foi fixada antes da série para repetir as duas ordens de alocação, com esperas de 0 e 17 quadros. Na Rota 111 houve 16 visitas com o efeito ativo e 14 sem ele. Em cada volta final, após 360 quadros, ficaram **104.224 bytes livres em um bloco**, sem tarefa ou ponteiro retido e sem buffers pendentes. Uma perda de 216 bytes fora dessa situação continua reprovando o teste.

Os ZIPs contêm os roteiros, sorteios e batalhas em `habitats.json`, as amostras de memória em `travel.json`, `draws.json` e `cave-*.json`, a regressão de `374.json`, as 20 outras divisas e a sessão combinada em `final.json` e as duas séries em `final/tower-*/`. A CI confere o registro arquivado sobre a camada do #387 e executa as rotinas na candidata do PR.
