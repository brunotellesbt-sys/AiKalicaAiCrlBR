# Divisas de mergulho e pontas de Surf

[Provas e reprodução](../../../Aqui/apoio-a-fechamento-376/README.md) · [Inventário lateral do #384](../divisas-376/README.md) · [Aviso #376](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/376) · [Divisão do #385](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/385)

**Normal e Hard Gen 1–4, base `ee8fda6`.** Os sete pares de mergulho têm ida e volta. Das nove pontas históricas, cinco permitem seguir, três terminam no recife e uma já saiu do Atlas e das conexões de jogo. Nenhum trecho deste lote exigiu modificar terreno, colisão ou ROM.

## O que o jogador vê

Nas duas edições, a primeira linha mostra a chuva na Rota 105 e a chegada ao fundo. A segunda mostra o Continue no fundo e a volta à mesma casa na superfície. A última mostra o trajeto da Rota 66 até Four Island. Cada linha compara dois momentos da mesma ROM.

### Normal

![Normal com a Rota 105, o retorno e Four Island](Normal.png)

### Hard

![Hard com a Rota 105, o retorno e Four Island](Hard.png)

## Mergulho nas duas edições

O #384 classificou 282 pares laterais, dos quais 268 têm passagem. Os sete pares abaixo são verticais e entram em conta separada. A leitura das grades e scripts das duas ROMs confirmou **3.048 casas permanentes e 96 temporárias** com piso de retorno. O mGBA percorreu 12 pontos por edição. As outras casas foram examinadas nos dados.

| Rota | Superfície ↔ fundo | Casas permanentes | Pontos do mGBA em x,y e estado climático |
|---|---|---:|---|
| 105 | 0.20 ↔ 0.55 | 0 | (11,29) estado 9 · (21,54) estado 10 |
| 124 | 0.39 ↔ 0.50 | 178 | (65,20) permanente |
| 125 | 0.40 ↔ 0.56 | 0 | (9,17) estado 11 · (54,19) estado 12 |
| 126 | 0.41 ↔ 0.51 | 1.349 | (45,66) permanente |
| 127 | 0.42 ↔ 0.52 | 1.030 | (30,40) permanente · (58,10) estado 13 · (62,31) estado 14 |
| 128 | 0.43 ↔ 0.53 | 491 | (38,27) permanente |
| 129 | 0.44 ↔ 0.54 | 0 | (17,15) estado 15 · (43,20) estado 16 |

Por edição, o primeiro ponto de cada linha passou por 15 idas e voltas consecutivas. São 210 cruzamentos. Os outros cinco pontos somam dez. Mais uma descida e uma subida em cada um dos 12 pontos, com SAVE, reinício e Continue debaixo d’água, completam **244 cruzamentos por edição**. Todas as chegadas estáveis recuperaram 104.224 bytes livres, controle, posição e modo de movimento. Nenhuma tela azul ou perda de progresso observada nos campos conferidos.

## As nove pontas da triagem v12

A [triagem original](../../../Aqui/provas-gen1-4/ia3/pilotos/README.md) descrevia nove fins de canal. Reconciliamos as duas escalas do Atlas com as grades, os vínculos atuais, as [saídas posteriores](../../../Aqui/ia5-camaras-e-treino/saidas-surf/README.md) e os percursos no mGBA. As coordenadas da primeira coluna são do Atlas. As da última são locais. Os oito percursos ativos voltaram à posição inicial nas duas edições.

| Atlas | Rota e mapa | Decisão e evidência |
|---|---|---|
| (23,97) | 38 · Sea430 | Manter o recife a leste. A aproximação ao sul de Petalburg termina em (30,4). Há um nadador no ramal e a saída volta por Sea429. Petalburg tem entradas pelas Rotas 104 e 102. |
| (57,101) | 40 · Sea479 | Manter a passagem para a Rota 109 junto a Slateport. A abertura oeste em y=34–39 da 109 permite chegar a (39,37) e voltar. |
| (91,98) | 41 · Sea448 | Manter a curva para a Rota 132. A saída norte leva a (61,39), a oeste de Pacifidlog. |
| (96,99) | antiga 42 · Sea455 | Manter retirada. Mar nas duas escalas, sem conexão de entrada ou saída. O [caminho superior e os IDs legados](../../../mods/hoenn/gen1-4-sul-hoenn/README.md) foram mantidos para a navegação e os saves antigos. |
| (114,85) | 89 · Sea323 | Manter o limite sul em (4,14). A margem não é uma entrada de Sootopolis. O canal segue ao norte por Sea294 até a Rota 124 e a leste por Sea324. |
| (141,39) | 51 · Sea014 | Manter a passagem oeste para Kindle Road. O teste chegou a (23,124) e voltou pelo mesmo canal. |
| (157,69) | 66 · Sea224 | Manter o canal entre Sea229 e Four Island. A travessia passa por Sea224 até (12,39) na ilha e volta após a chamada. |
| (168,106) | 77 · Sea491 | Manter o recife em (4,22). O canal abriga um nadador e volta por Sea492. Tanoby Ruins tem entradas próprias por Sevault Canyon e Coast29. Não abrir uma ligação pelas câmaras. |
| (169,43) | 54 · Sea025 | O símbolo de Two Island cobre o ponto antigo. Manter a saída em x=8–12. Partindo da ponta, o teste virou para norte em x=10 e chegou à ilha em (10,23). |

## Rotas 112 e 111 · Por que variavam 216 bytes

No contato sul, a saída em (39,47) na 112 leva a (0,67) na 111. A segunda chegada à 111 pode coincidir com outra fase da Torre Miragem. O [alerta original da Hard](../../../Aqui/divisas-376/sul-112/Hard.json) está preservado. Nas duas séries de 30 travessias por edição, o bloco da animação foi liberado em todas as 30 voltas à 112.

| Estado observado | Livres | Maior bloco | Cabeçalhos |
|---|---:|---:|---:|
| 112 antes da partida e após 360 quadros de repouso | 104.224 | 104.224 | 96 |
| Aviso da rota ativo, espaço livre contíguo | 103.248 | 103.248 | 112 |
| Aviso ativo, 200 bytes já livres antes dele | 103.232 | 103.032 | 128 |
| Aviso e animação ativos na 111 | 103.032 | 103.032 | 128 |

A janela do nome da rota ocupa 960 bytes. Quando a torre aparece, `sMirageTowerPulseBlend` em `0x02035BD4` aponta para 200 bytes de dados. O cabeçalho ocupa 16. A rotina usa a flag `0x14E` na 111 e o primeiro byte do bloco identifica a tarefa `UpdateMirageTowerPulseBlend` em `0x081995F1`. Se o bloco da torre veio antes da janela, ao liberá-lo restam duas áreas livres até a janela fechar. A flag isolada pode persistir na 112.

Para a IA B, o [teste local](../../../tools/hoenn/test_gen1_4_fechamento_376.py) cruza posição, flag, ponteiro, tarefa, tamanhos, cabeçalhos e retorno em repouso. Rejeita simulações com tarefa ausente, ponteiro inválido, flag incompatível ou bloco retido na 112. A variação não justifica tolerância global. O monitor compartilhado continua com a IA B.
