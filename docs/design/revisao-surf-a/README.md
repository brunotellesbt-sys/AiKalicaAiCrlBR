# IA A · Mapas, portos e Surf

**Registro histórico do #367.** A [revisão seguinte](../orla14/README.md) corrigiu a diferença de uma fileira e reuniu as novas provas de Kanto e Sevii. O inventário de divisas é cumulativo.

[Lista com as 26 verificações](../../AVISO-REVISAO-PORYMAP-SURF.md) · [Aviso #363](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/363) · [Provas e reprodução](../../../Aqui/revisao-surf-a/README.md)

**9 linhas comprovadas, 17 em aberto.** A base é o [#364](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/pull/364), após o #362. A única diferença de perspectiva reproduzida nesta sessão é a já registrada no [#360](../limites-costa/README.md). Não houve bloqueio novo nos percursos. O projeto Porymap e as duas ROMs permanecem iguais.

| Grupo | Verificadas das que faltavam | O que ainda falta documentar |
|---|---:|---|
| Critérios gerais | 0/3 | Passagens, margens e terra firme dependem dos trechos ainda abertos. |
| Kanto | 2/5 | Coast 27, volta ao redor de Cinnabar pela 20 e canal completo da 21. |
| Sevii | 2/6 | Sul de Treasure Beach, tablado de Three, cerca e escada de Six, contornos de Birth e Navel. |
| Hoenn | 2/7 | Slateport, entradas de Mossdeep, recifes entre 126 e 129, passarelas de Pacifidlog e quina de Ever Grande. |
| Atlas | 3/5 | Bordas de mar aberto e contornos das ilhotas. |

A comparação mostra quatro exemplos da lista na base e após o cruzamento das provas. [Antes](antes.png) · [Depois](depois.png)

![Lista do #364 à esquerda, lista revisada à direita](lista.png)

## Rotas 13 e 14

**Como ver a diferença.** Em Surf em JourneyAtlasSea080 (90.80), parta de (1,1) e dê um passo para leste. Ao entrar em JourneyAtlasCoast26 (90.89), em (0,0), observe a mata a noroeste. Ela desce uma fileira. Volte para oeste e ela sobe. A vista a pé da Rota 14 (37.32), em (19,56) olhando para sul, mostra as bases na última linha da mata. O deslocamento da conexão é de uma linha. As casas que coincidem com os troncos na projeção da outra câmera são **(0,0) e (1,0) de Sea080**. As duas aceitam Surf, inclusive depois da travessia. Tentar avançar mais uma casa ao norte mantém o jogador no lugar.

Antes e depois **do passo**, na mesma ROM. A primeira linha vai para leste e a segunda volta para oeste. Cada saída parte de um SAVE reaberto pelo Continue. A câmera acompanha o personagem. Nenhuma árvore foi movida.

![Normal, ida e volta](Normal.png)

![Hard, ida e volta](Hard.png)

Os dois pontos navegáveis, da esquerda para a direita. A faixa de pedras continua ao sul. Cobrir a linha com os troncos da outra câmera esconderia água que o jogador usa.

![Sea080 em (0,0) e (1,0)](agua.png)

**Canal de Sea091 (95.48).** O teste cobre x=0–23 em y=0 nos dois sentidos. Os seis vizinhos abaixo foram alcançados e houve retorno por todos. Em seguida, o teste sobe de Sea092 em (24,0), contorna Coast25 pela linha y=1 sob o recife da Rota 13, vai a Sea081 e volta. A vista de terra da 13 (37.31) parte de (35,13), olhando para sul. As telas de terra usam partidas posicionadas na margem, separadas do trajeto contínuo de Surf.

| Rumo a partir de Sea091 | Vizinho | Posição do lado do vizinho |
|---|---|---|
| Norte | Sea080 | (0,8) na ida para norte e (1,8) na primeira chegada pelo norte |
| Norte | Coast26 | (0,7) |
| Norte | Sea085 | (0,7) |
| Sul | Scene016 | (69,0) |
| Sul | Sea094 | (0,0) |
| Leste | Sea092 | (0,0) |

[Normal, 48 PNGs e duas baterias](../../../Aqui/revisao-surf-a/Normal.zip) · [Hard, 48 PNGs e duas baterias](../../../Aqui/revisao-surf-a/Hard.zip)

## Casos do alerta 234

A tabela liga cada [relato original](../../../Aqui/alerta-visual-234/README.md) ao trecho da lista e à prova de campo nas duas edições. Os testes abaixo pertencem às entregas indicadas. A cobertura de uma foto não valida toda a rota. A marcação da lista considera o restante da costa separadamente.

| Caso | Mapa, posição e direção da vista ou do movimento | Resultado registrado e limite da prova |
|---|---|---|
| 01 · Fachada | Fallarbor 0.13 (17,19), sul pela lateral direita do ginásio até a porta (14,22) | [Calçada de duas casas, copas e retorno](../../../Aqui/provas-ia2-gen1-4/fallarbor-234/README.md). A [vista após o museu](../../../Aqui/ia5-camaras-e-treino/wally/README.md) substitui a fachada antiga. Só a parte externa pertence à IA A. |
| 02 · Barranco | Fallarbor (2,23) ↓ (2,24), virar para norte e percorrer y=25 nos dois sentidos | [A mata começa depois do piso transitável](../../../Aqui/provas-ia2-gen1-4/fallarbor-234/README.md). [Margem vista da 114 e retorno](../../../Aqui/ia6-kanto/margens/README.md). |
| 03 · Pedra | Rota 115, 0.30 (10,40), olhar a sudoeste e cruzar x=6–8 em y=42 e 43 | [Rocha inteira e passagem de volta](../../../Aqui/provas-ia2-gen1-4/alerta-234/README.md). A [vista do canal](../../../Aqui/ia5-camaras-e-treino/wally/README.md) cobre a praia a norte. |
| 04 · Mata | Rota 104, 0.19 (38,15), olhar a leste do píer | [A mata continua fora da grade, PP Up coletado uma vez, retorno após Continue](../../../Aqui/provas-ia2-gen1-4/recuo/README.md). A [saída em y=45–49](../../../Aqui/provas-gen1-4/ia3/saida-104/README.md) fica separada. |
| 05 · Passarela | Pallet 37.0 (17,25) → (18,25), olhar para norte | A [primeira correção de sobreposição](../../../Aqui/provas-ia2-gen1-4/alerta-234/README.md) antecede a [ponte do #293](../../../Aqui/ia6-kanto/portos-vara/README.md). Hoje ocorre desembarque no piso central pelos dois lados. [Porta e volta](../../../Aqui/ia6-kanto/pallet-lago/README.md). |
| 06 · Terminal | Cinnabar 37.8 (7,15), olhar para oeste até x=4 e voltar ao barco | [Apoio recuado para x=5](../../../Aqui/provas-ia2-gen1-4/recuo/README.md), [duas alturas após Continue](../../../Aqui/provas-gen1-4/ia3/cinnabar-268/README.md) e [caminho superior a pé](../passagens-l2/README.md). A antiga referência x=4 do #254 foi substituída. |
| 07 · TM48 | Rota 12, 37.30 (19,36), leste para x=20 | [Volta em Surf, desembarque e coleta única](../../../Aqui/provas-ia2-gen1-4/costa-234/README.md). É a ilha na rota, a oeste do estaleiro 76.17. |
| 08 · Tablados | 37.30 (19,57), olhar a leste e acompanhar x=16–19, y=56–59 | [Contorno e acesso pelas duas passarelas](../../../mods/hoenn/gen1-4-costa-234/README.md). [Saves e imagens](../../../Aqui/provas-ia2-gen1-4/costa-234/README.md). |
| 09 · Casa azul | 37.30 (16,86), leste para a cerca e oeste até a porta (12,86) | [Margem, passarelas e retorno pela casa](../../../Aqui/provas-ia2-gen1-4/costa-234/README.md). [Duas saídas da rota](../../../Aqui/ia6-kanto/costa-lavender/README.md). |
| 10 · Cachoeira | Rota 114, 0.29 (12,13) na queda. De (0,16), descer a y=17–18 e virar a oeste | [Foz 96.7, canal 96.8 e quatro saídas em 92.69 com e sem Waterfall](../../../Aqui/provas-ia2-gen1-4/foz/README.md). [Ramos marítimos até Cinnabar (9,18) e 115 (5,35)](../../../Aqui/provas-gen1-4/ia3/rota114/README.md) têm percursos anteriores separados. Não há uma gravação única atual de ponta a ponta. |
| 12 · Passo sul | Pallet 37.0 (13,26) ↓ (13,27) e volta para norte | [Ida e volta, limite dos troncos e lateral leste](../../../Aqui/ia6-kanto/pallet-lago/README.md). [Teste das copas e beirais](../../../Aqui/provas-ia2-gen1-4/telhados/README.md). |
| 13 · Treinador | Rota 10, 37.28 (11,43), olhar a sudeste para o NPC 5 em (13,44) | [Sprite, interação, aproximação e retomada em 17 ocorrências de 12 mapas](../../../Aqui/alerta-visual-234/ia1/README.md). Evidência de objetos e camadas do critério terra firme. |

## Atlas

A [planilha de divisas](../../../Aqui/revisao-surf-a/divisas.tsv) separa ligação, colisão, exemplo histórico e passo atual. A comparação dos projetos do [#297](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/commit/da0071306b3c5740ac735b178e091753f64a63a8) e do #364 encontrou **392 → 388** mapas JourneyAtlasSea com conexões. Só saíram Sea455 (95.96), Sea456, Sea457 e Sea458 (94.56–58), da [antiga Rota 42](../../../mods/hoenn/gen1-4-sul-hoenn/README.md). Nenhum entrou. Os 15 pontos de colisão de [H, J e K](../../../mods/hoenn/atlas-route-pruning/evidence/navigation.json) continuam fechados.

| Origem | Sentidos na grade | Com par de coordenadas do #154 | Com passo nesta sessão |
|---|---:|---:|---:|
| Sea | 999 | 950 | 14 |
| Coast | 100 | 91 | 5 |
| Scene | 288 | 271 | 1 |
| Cave | 39 | 38 | 0 |
| Dive | 10 | 8 | 0 |
| **Total** | **1.436** | **1.358** | **20** |

Os sentidos contam cada origem separadamente. As duas últimas colunas podem coincidir. Um par do [#154](../../../Aqui/provas-gen1-4/ia3/fechamento/README.md) só indica que as coordenadas ainda se alinham. Não garante que o terreno ou o acesso de hoje seja igual. Sea040 tem seis pares, Sea334 tem sete. Ainda faltam os contornos completos, inclusive os trechos além desses recortes. Os [97 trechos de grama do #336](../ilhotas-surf/README.md) e [as orlas e os pescadores do #344](../circuit-inicio/README.md) também não cobrem todas as faces das 83 Scenes.

**Fachadas.** O [registro das 18 ilhas](../../../Aqui/provas-gen1-4/ia4/fachadas/README.md) cobre panoramas, desembarque, caminhada, entrada, saída e retorno à água nas duas edições. Os [cantos de espuma](../../../Aqui/provas-gen1-4/ia4/curvas/README.md) receberam uma segunda revisão. Na grade atual conferi a água inicial, o acesso a pé e a reciprocidade de cada porta. A entrada de Cave13 (92.36, 20,17) leva à sala de Shaymin em 98.44. Para Moon-Dream vale o [trajeto por Lavender](../../../mods/hoenn/gen1-4-lavender-lunar/README.md). A [Artisan Cave](../rota90/README.md) usa a porta (16,17) em 94.88.

## Mergulho

Em cada retângulo, o teste de superfície passou pelos 15 pontos em x=9–13 e y=9–11, tentou avançar pelo meio das quatro faces e voltou ao centro. A entrada por norte começa em (11,8), a entrada por sul em (11,12).

| Mapa | Entrada do teste | Lados livres no meio da borda | Recife no meio da borda |
|---|---|---|---|
| Mares 92.14 | Sul | Sul | Norte, oeste, leste |
| Origens 93.67 | Norte | Norte | Sul, oeste, leste |
| Dimensões 93.79 | Sul | Todos | Nenhum |
| Profundezas 94.26 | Sul | Sul | Norte, oeste, leste |
| Abismo 94.55 | Sul | Todos | Nenhum |

Antes e depois de entrar na água profunda. Mares na Normal em cima e Origens na Hard embaixo. [30 capturas da Normal](../../../Aqui/revisao-surf-a/mergulho/Normal.zip) · [30 da Hard](../../../Aqui/revisao-surf-a/mergulho/Hard.zip) · [Mergulho, portal e retorno já demonstrados pela IA 3](../../../Aqui/provas-gen1-4/ia3/README.md#cinco-mergulhos-do-atlas).

![O jogador entra por sul em Mares e por norte em Origens](mergulho.png)
