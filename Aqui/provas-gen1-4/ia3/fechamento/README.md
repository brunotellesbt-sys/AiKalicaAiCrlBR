# Fila marítima das ROMs Gen 1–4 Normal e Hard

Dos **944 registros** da IA 3, **596 têm percurso ou evento observado nas duas edições**. A fila tinha 192 com prova antes desta rodada. Os 404 acrescentados têm um caso identificado por nome na planilha. O emulador confirmou ainda 74 mapas sem uma única casa livre. [Fila com uma linha por mapa](fila.tsv) · [Triagem com grupos e coordenadas](../triagem.tsv)

| Resultado | Registros | Parcela dos 944 |
| --- | ---: | ---: |
| Percurso ou evento, incluindo pousadas antigas que aceitam Continue | 596 | 63,1% |
| Retirados do Atlas pelo projeto, mantidos no registro da ROM | 273 | 28,9% |
| Layout inteiramente bloqueado, testado pelas quatro direções | 74 | 7,8% |
| Protótipo marítimo desativado | 1 | 0,1% |

Em cada mapa sólido, lemos toda a grade carregada pelo mGBA e seguramos cada direcional por 48 quadros. O jogo manteve a posição nos quatro testes. No protótipo `JourneyHoennCrossing`, 880 casas estão livres, mas nenhum dos 2.047 mapas registrados oferece uma conexão ou saída fixa até ele. O código de ecologia identifica esse mapa como protótipo retirado. A verificação dos dez binários conferiu todos os terrenos, conexões e saídas fixas contra a respectiva base. [Auditoria reproduzível](auditar_rom.py) · [Resultados](auditoria.json) · [Regra do protótipo](../../../../tools/hoenn/coastal_ecology_encounters.py)

## O que mudou ao jogar

![A mesma rocha e o casco em Cinnabar vistos do mar e da cidade, antes e depois da correção.](antes-e-depois.png)

No #147, a mesma casa mudava de aparência em **29 das 709 divisas** percorridas em cada edição. Em 27, a câmera desenhava o recife com os gráficos do outro mapa. Nas outras duas, o recorte pegava uma embarcação que só aparecia após entrar em Cinnabar ou Five Island. As 709 travessias receberam controles de ida e volta. Para cada uma, acompanhamos os mesmos 16 × 16 pixels durante 128 quadros de cada lado e outros 128 na volta. O critério exige pelo menos uma fase visual idêntica nas três posições. Ele admite que a água continue animada. Cada amostra é uma casa identificada do cenário. [Composição e código dos reparos](../../../../mods/hoenn/atlas-reef-seams/README.md) · [Capturas nativas e quatro saves de teste](telas.zip)

A correção passou nas 709 divisas sobre o #147 e também sobre a base de protagonista, costa e pós-jogo do #154, tanto na Normal quanto na Hard. Sobre o #151 repetimos as 29 divisas que antes divergiam e os embarques de Lilycove e da Frontier. Em Cinnabar, Two, Four e Five Island, identificamos cinco cascos pela identidade do objeto da cidade. Nas candidatas sobre #147 e #154, os cinco tinham uma única instância desde a aproximação até o retorno.

| Base testada | Divisas, mapas, coordenadas e fases dos pixels | Recortes RGB565 de 16 × 16 dos três quadros arquivados | Outros percursos |
| --- | --- | --- | --- |
| #147, antes da correção | [709 pares](divisas-147-antes.json.gz) | [Recortes](recortes-147-antes.zip) | [Provas anteriores](../recifes-frontier/README.md) |
| #147 com a correção | [709 pares](divisas-147-corrigida.json.gz) | [Recortes](recortes-147-corrigida.zip) | [Controles e resultados](percursos-147-corrigida.json.gz) |
| #151 com a correção | [29 pares](divisas-151-corrigida.json.gz) | [Recortes](recortes-151-corrigida.zip) | [Duas viagens de ida e volta](percursos-151-corrigida.json.gz) |
| #154 com a correção | [709 pares](divisas-154-corrigida.json.gz) | [Recortes](recortes-154-corrigida.zip) | [Controles e resultados](percursos-154-corrigida.json.gz) |
| #155/#156 com a correção | [48 pares](divisas-156-corrigida.json.gz) | [Recortes](recortes-156-corrigida.zip) | [Barcos e embarques da Frontier](percursos-156-corrigida.json.gz) |
| #158 com a correção | [48 pares](divisas-158-corrigida.json.gz) | [Recortes](recortes-158-corrigida.zip) | [Barcos, Frontier, desvios e saves](percursos-158-corrigida.json.gz) |

Em 5 de dezembro, repetimos em ambas as edições as 29 divisas que apresentavam o defeito original e mais 19 próximas aos seis mapas alterados. Na candidata com Porygon e Arceus, os três intervalos do capítulo mantiveram os bytes da entrada. No Atlas público v10, os 27 blocos publicados pelo projeto mantiveram seus hashes, inclusive o terreno, as duas escalas do mapa e a tabela de migração. Em cada uma das quatro saídas, conferimos os cinco cascos e os sete cenários de bilhete.

No Atlas v10, pressionamos o direcional por 90 quadros em cada uma das nove barreiras A/B/E, percorremos os três desvios de ida e volta e desembarcamos no sul da ilha A. Em cada edição, abrimos as três baterias v9 originais, confirmamos a posição corrigida e a versão 10 na RAM, gravamos pelo menu e repetimos o Continue em outro processo. [Capturas do Atlas e das retomadas](atlas-v10-capturas.zip)

Os arquivos de recortes guardam uma cópia por conteúdo. O campo `captura_rgb565` identifica os pixels do último quadro capturado em cada posição. O campo `pixels` reúne os hashes das fases vistas durante os 128 quadros. Nos casos em que o letreiro ou o personagem ocultava a área mais próxima, escolhemos uma posição visível do outro lado. A coluna `owner` registra a qual mapa pertence a casa.

## Portos, correntes e mergulho

- **21 destinos de balsa.** Partimos de One Island, escolhemos a região e o destino pelos menus, desembarcamos e fizemos a volta com o capitão. Para testar One Island como destino, partimos de Pallet. Em Pacifidlog andamos até a casa do capitão. O serviço 13 da Rota 109 é um alias de Slateport na rede. Também testamos os terminais por suas portas, os dois andares do estaleiro e a volta ao cais pelas sete pousadas antigas.
- **Frontier.** O campeão de Hoenn com S.S. Ticket e encontro com Scott embarcou e voltou partindo de Sevii, Lavender e Dewford. O jogo recusou três partidas preparadas separadamente, uma só com o título de Kanto, uma sem o bilhete e uma sem Scott. A qualificatória com o save de 18 insígnias conservou o embarque próprio.
- **Água e cavernas.** Nas rotas 132, 133 e 134, cruzamos a divisa em água calma e, em outro trecho de cada rota, soltamos o direcional para observar a corrente. Nas rotas 124, 126, 127 e 128, Dive levou ao fundo e o jogador emergiu na mesma casa. Na Marine Cave entramos pelos fundos das rotas 105, 125, 127 e 129. Cada saída devolveu o jogador à origem correta. Nos cinco santuários do Atlas, atravessamos o portal e retornamos à superfície.
- **Resgate de Sootopolis.** Uma cópia do save da IA 2, com o estágio do resgate reposto em zero, permitiu repetir o embarque em (8, 12), o desembarque na areia, o encontro com Manaphy, a chegada aos náufragos e o sinal da jangada. O jogo encerrou a missão no porto em (8, 12), no estágio 4.
- **Colisões.** Em cada um de 534 mapas com um recife bloqueado junto de água testável, seguramos o direcional contra uma pedra, navegamos até uma casa livre ao lado e voltamos. O registro identifica a pedra e a casa de controle. Cada teste cobre um recife selecionado naquele mapa.
- **Saves antigos.** Em duas divisas que exibiam o defeito, gravamos pelo menu do jogo na base anterior, encerramos o processo e abrimos o mesmo arquivo na ROM corrigida. O contador, a posição e os dois sentidos da travessia conferiram nas duas dificuldades. Nas sete pousadas, usamos baterias antigas gravadas pelo jogo no #143 e retomamos o caminho até o terminal atual.

Em um lote separado sobre o #154, enfrentamos os 96 treinadores marítimos de cada edição. Conferimos o adversário pelo script e pela RAM, vencemos, gravamos pelo menu e retomamos cada bateria num processo novo. A vitória permaneceu registrada para o treinador correto. A equipe desse lote tinha atributos preparados para encurtar as batalhas. [Resultados dos 192 combates](treinadores-154.json.gz) · [Capturas e baterias das vitórias](treinadores-154.zip)

## Fast-forward e preparação da partida

Usamos RetroArch 1.20.0 com núcleo mGBA 0.10.5 e texto **FAST**. O lote usa o fast-forward nativo do emulador. Na medição comparável, limitamos o avanço rápido a 4× e repetimos três idas e voltas a 1× e três a 4× por edição. Na divisa Sea340 ↔ Sea346, cada percurso completou os mesmos 240 quadros e voltou à mesma casa. A tabela mostra medianas do relógio real sob a carga desta rodada. [Medições por repetição](velocidade.json)

| Edição sobre o #154 | A 1× | A 4× | Tempo poupado |
| --- | ---: | ---: | ---: |
| Normal | 4,7124 s | 1,4782 s | 68,6% |
| Hard | 4,7953 s | 1,3974 s | 70,9% |

Para chegar aos pontos de teste, usamos a coordenada de Continue e cópias de saves com progresso e equipe preparados. Na navegação, o primeiro Pokémon recebeu nível 100, o repelente recebeu 250 passos e os 96 treinadores do mar ficaram marcados como vencidos para que não interrompessem as medições. Os testes de bilhete e de resgate têm suas próprias condições iniciais. O roteiro de cada percurso usa controles a partir da partida. Uma retomada rápida do menu de Continue serviu para iniciar os casos em série. Os testes de compatibilidade de bateria usaram processos novos. [Baterias de partida e hashes](partidas.zip)

## Reproduzir

Monte a candidata da sua edição e execute os comandos abaixo na raiz do repositório. O primeiro confere os registros arquivados e os recortes. O segundo compara os dois binários locais. O terceiro gera uma bateria para repetir uma das travessias no mGBA. [Instruções para obter a candidata](../../../../mods/hoenn/atlas-reef-seams/README.md)

```sh
python Aqui/provas-gen1-4/ia3/fechamento/verificar.py
python Aqui/provas-gen1-4/ia3/fechamento/auditar_rom.py Candidata-Normal.gba Mar-Normal.gba
python Aqui/provas-gen1-4/ia3/fechamento/preparar_save.py Normal surf JourneyAtlasSea120 1 7 Mar-Normal.sav
```

Abra a ROM com essa cópia de save, escolha Continue, confirme **START → OPTION → TEXT SPEED → FAST** e ative o fast-forward. Nesse exemplo, um passo para baixo leva a Sea143 (1, 0) e um para cima volta a Sea120 (1, 7). Os campos `a`, `e` e `d` nos arquivos de divisas indicam a partida, a chegada e o direcional de cada teste.

A cobertura identifica pelo menos um percurso ou evento por mapa. Algumas entradas, como as pousadas antigas e os terminais históricos de Birth Island e Navel Rock, foram carregadas diretamente para testar a saída. A aquisição dos pré-requisitos em campanha contínua e a homologação de uma versão que reúna o capítulo e o Atlas v10 continuam no plano de integração da IA 1. Ho-Oh e Eon seguem em revisão com o autor. [Integração das duas edições](../../../IA1-INTEGRACAO-GEN1-4.md) · [Roteiros em revisão](../../../roteiros-gen1-4/README.md)
