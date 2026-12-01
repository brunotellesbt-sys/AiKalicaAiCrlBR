# Treinadores de Surf e balsas de Sevii

Os 96 treinadores de Surf do Atlas iniciaram batalha ao avistar o jogador nas duas ROMs Gen 1–4. Nas 192 lutas individuais, o jogo conservou a vitória depois de **SAVE**, encerramento do emulador e **Continue**. Nas sete ilhas de Sevii, as duas edições também completaram a viagem até Pallet e a volta ao cais de partida.

| Verificação no mGBA | Normal | Hard |
| --- | ---: | ---: |
| Treinadores avistaram o jogador, lutaram e conservaram a vitória | 96/96 | 96/96 |
| Treinadores revisitados que exibiram a fala pós-vitória | 5/5 | 5/5 |
| Vitórias acumuladas na mesma partida preparada | 3/3 | 3/3 |
| Ilhas com viagem de ida e volta a Pallet | 7/7 | 7/7 |

## Como os treinadores foram testados

Cada caso individual começou com uma cópia do save de treinadores da respectiva edição. Na preparação, posicionamos o jogador a quatro casas do treinador, limpamos as 96 marcações de vitória desse grupo e reforçamos os atributos de combate dos três Pokémon da equipe. Depois de carregar a partida, usamos os botões para entrar no campo de visão, confirmar o diálogo, escolher o ataque e salvar pelo menu. O teste cobre o gatilho e a persistência de cada batalha. O reforço da equipe impede usar esses tempos para avaliar a dificuldade de uma campanha.

Em cada luta, conferimos o ID do adversário ativo em `0x0200081A` com o ID no script do treinador nas duas ROMs. A marcação de vitória passou de zero para um, as outras 95 continuaram apagadas e a marcação de sistema correspondente a `0x500 + ID` conservou o valor inicial. O contador do save subiu de 1 para 2. Encerramos o processo, abrimos outro com a bateria gravada pelo jogo e, depois de **Continue**, conferimos novamente o mapa, as coordenadas e as marcações. A leitura de memória serviu para observar o resultado.

Os IDs testados vão de 1807 a 1902. O treinador 1846, em `JourneyAtlasSea326`, fica em (10, 2), voltado para sul. Nas duas edições, sair de (10, 6) em direção a ele acionou o encontro. As capturas cobrem uma batalha e um retorno por treinador e por edição. A tabela identifica mapa, posição, direção, alcance, marcação e hash do save.

[Planilha dos 96 treinadores](treinadores.tsv) · [192 resultados detalhados em JSON compactado](treinadores.json.gz)

[Amostra Normal](treinadores-Normal.png) · [Amostra Hard](treinadores-Hard.png) · [192 capturas da Normal](capturas-Normal.zip) · [192 capturas da Hard](capturas-Hard.zip)

### Reencontros e vitórias acumuladas

Reabrimos os saves dos treinadores 1807, 1808, 1809, 1810 e 1846 em ambas as edições. Os cinco cobrem as quatro direções de avistamento. Ao voltar até cada treinador e apertar A, lemos a fala “Follow the open channels between the reefs.” Após fechar a conversa, o personagem permaneceu no mapa e a vitória continuou registrada. [Dez reencontros](revisitas.json) · [Fala do treinador 1846](fala-apos-vitoria.png)

Também partimos do save da vitória sobre o treinador 1807 e enfrentamos 1846 e 1902 em sequência. Entre lutas, reposicionamos o jogador e reforçamos novamente a equipe em uma cópia do último save. Preservamos todas as marcações já conquistadas. Em cada edição, o contador de gravações avançou de 2 para 3 e depois para 4. Ao reabrir a última bateria, as três vitórias estavam registradas, e as outras 93 marcações continuavam apagadas. Os hashes ligam cada etapa ao save da luta anterior. [Sequência nas duas edições](sequencia.json)

## Sete ilhas até Pallet e de volta

Em One, Two, Three, Four, Five, Six e Seven Island, carregamos o save de cais do projeto e seguimos a pé até o terminal. Escolhemos Kanto e Pallet no menu da balsa. Depois de chegar, escolhemos Sevii e a ilha de origem. Nas 14 idas e voltas, vimos a embarcação nos dois sentidos, chegamos a (16, 13) em ambos os terminais e caminhamos até a coordenada de partida no cais. Cada percurso registra nove observações com mapa, posição, quadro e hash da imagem. A cobertura dos bilhetes e dos desbloqueios de campanha continua pendente.

[14 percursos e 28 viagens](balsas.json) · [Capturas Normal](balsas-Normal.png) · [Capturas Hard](balsas-Hard.png)

## Ganho do fast-forward em batalha

Comparamos a luta contra o treinador 1807 com o mesmo save, a mesma sequência de botões e o texto em **FAST**. Em todas as oito execuções, a primeira verificação que encontrou a marcação de vitória ocorreu após 2.224 quadros. O relógio mediu o intervalo desde o primeiro movimento até essa verificação. Cada célula representa uma execução.

| Carga de trabalho | Normal 1× | Normal 4× | Hard 1× | Hard 4× |
| --- | ---: | ---: | ---: | ---: |
| Um emulador | 37,2358 s | 9,3090 s | 37,2365 s | 9,3102 s |
| Com mais dois emuladores trabalhando | 37,2603 s | 13,1498 s | 37,2748 s | 13,1112 s |

A opção 4× poupou cerca de **75%** do tempo com um emulador e **65%** com outros dois em execução. No lote completo, usamos o fast-forward nativo sem limite do RetroArch 1.20.0 com núcleo mGBA 0.10.5. Configuramos **START → OPTION → TEXT SPEED → FAST**, **BATTLE SCENE → OFF** e **BATTLE STYLE → SET**. A comparação acima mede o ganho de 4× mantendo essas opções iguais. [Medições e hashes dos saves iniciais](velocidade.json)

## Edições e cobertura

Foram usadas as mesmas ROMs com os seis patches da rodada anterior. O SHA-256 final da Normal é `a43b89a54f5905cf774c3b14210a524405dcce03f75e7e0b9e41f34b030ba217` e o da Hard é `cdbe7d577e0239722542bd0ccbe2cc164f0dcf5fac12e3834d965d0c95901bda`. A base de montagem foi `4037467`. Os arquivos das duas edições, seus patches e o manifesto final coincidem com os de `main` em `3e7faa8`. [Montagem das ROMs e resultados da primeira rodada](../README.md)

A planilha marítima agora vincula provas de jogo a **117 dos 944 mapas**. Cada vínculo identifica o evento ou percurso conferido. As demais pedras, colisões, divisas e entradas vistas do mar seguem na fila da IA 3. [Planilha marítima](../triagem.tsv)
