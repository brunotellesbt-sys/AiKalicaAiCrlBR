# Divisas das 34 entradas costeiras do Atlas

Nas candidatas Gen 1–4 Normal e Hard com o patch de Phione, as 34 entradas permitiram navegar da costa até a rota externa, salvar, fechar o emulador e voltar à casa de origem depois de **Continue**. Em cinco das 68 divisas físicas, a mesma parte do cenário mudou de desenho durante a travessia em ambas as edições. Os pontos e a direção para reproduzir cada caso constam abaixo.

| Resultado no trecho de câmera observado | Normal | Hard |
| --- | ---: | ---: |
| Mesmos pixels em oito fases da água, nos quatro pontos de observação | 59 | 59 |
| Mesmo desenho em oito fases, com mudança de cores entre a ida e a partida reaberta | 4 | 4 |
| Mudança de desenho na travessia, reproduzida nos dois sentidos | 5 | 5 |
| **Total de divisas físicas por edição** | **68** | **68** |

Cada entrada tem duas divisas. A primeira liga o mapa de origem à passagem costeira e a segunda liga a passagem à rota externa. Para conferir uma linha, localize a passagem na planilha e use as posições das colunas de partida e chegada. [Planilha por edição e divisa](divisas.tsv) · [Exemplos com os recortes marcados](amostras.png)

## Cinco mudanças de desenho reproduzidas

| Entrada | Passo de ida | Canto do recorte no destino | Mínimo de pixels diferentes em 32 × 32 |
| --- | --- | --- | ---: |
| Cinnabar, Coast02 | Coast02 (7, 0) → Sea160 (0, 1) | (2, 0) | 96 |
| Ever Grande, Coast03 | Coast03 (4, 7) → Sea461 (4, 0) | (6, 0) | 76 |
| Rota 129, Coast21 | Coast21 (7, 7) → Sea474 (7, 0) | (9, 0) | 76 |
| Rota 12 de Kanto, Coast23 | Route12_Frlg (23, 58) → Coast23 (0, 3) | (2, 4) | 96 |
| Rota 13 de Kanto, Coast25 | Coast25 (7, 0) → Sea081 (0, 1) | (2, 0) | 96 |

Na Rota 12, por exemplo, o recorte exibe água antes da entrada. A fileira de recifes aparece quando a câmera passa para Coast23 e deixa de aparecer na volta. Em cada uma das cinco linhas, comparamos todas as fases amostradas aos pares. Mesmo escolhendo as fases mais próximas e permitindo uma troca de cores de um para um, restaram 76 ou 96 pixels diferentes. Obtivemos o mesmo mínimo na ida e na volta em Normal e Hard. [Quatro capturas por divisa na Normal](divergencias.png) · [Observações completas das duas edições](observacoes.json.gz)

A leitura dos cabeçalhos das duas ROMs ajuda a localizar a causa. Nas divisas 02 e 23, a passagem e o vizinho declaram o mesmo par de bancos gráficos. Nas divisas 03, 21 e 25, os pares diferem. A correção ainda precisa identificar como a grade carregada escolhe os blocos do vizinho em cada caso. O reteste deve usar as coordenadas acima e preservar a passagem em Surf nos dois sentidos.

As quatro diferenças exclusivas de cor ocorreram nas duas divisas de Birth Island Harbor (Coast01) e nas duas de Navel Rock Harbor (Coast11). Cada travessia individual teve oito fases idênticas de um lado para o outro. A diferença apareceu ao comparar a ida com a volta depois de reabrir a partida. A causa da mudança de cor continua em investigação.

## Como foi feito o teste

- Reconstruímos as candidatas com a camada `phione-egg` do commit `be22dde8af98d1566c212aa9ad20f351a4ef7e18`. O SHA-256 da Normal foi `de0eb73114e2eb0abbe11f1b6bf471fbc85155b45457e877b22579037e517584` e o da Hard foi `ebc020b0347d55bc6989a781bbade6aa897f95a0d0c1ff2b2e42df97f6310881`. Ambos correspondem ao manifesto. A candidata independente de acesso à Frontier usa outra combinação de patches. [Manifesto das ROMs testadas](../../../../mods/hoenn/phione-egg/validation.json)
- Usamos RetroArch 1.20.0 e mGBA 0.10.5. Em uma cópia do save da edição, preparamos Surf junto à borda, 250 passos de Repel e o nível de campo do primeiro Pokémon em 100. Selecionamos **TEXT SPEED → FAST** pelo menu. O fast-forward nativo acelerou o percurso. Depois do Continue inicial, movimento e gravação usaram os botões do jogo. Na rota externa, o contador de SAVE passou de 1 para 2. Um novo processo do emulador leu a bateria salva, e a volta começou na mesma coordenada.
- Lemos as conexões recíprocas e seus deslocamentos na tabela da ROM em `0x1516A30`. Antes de coletar os quadros, escolhemos no destino um recorte de 32 × 32 pixels que coubesse nas duas câmeras, fora do personagem. Priorizamos regiões com mais tipos de bloco. Nas duas rotas externas com apenas uma coluna, usamos 16 × 16. Ao mudar de mapa, deslocamos o recorte de tela em uma casa na direção inversa ao movimento para acompanhar o mesmo terreno.
- Em cada uma das oito paradas por percurso, aguardamos a estabilização e examinamos 27 quadros espaçados por sete quadros de jogo. Comparamos os pixels RGB e também a disposição das cores. Para esta segunda comparação, cada cor recebe um índice pela ordem em que aparece no recorte. Duas imagens com os mesmos índices têm o mesmo desenho sob uma correspondência de cores de um para um.
- Repetimos as sete entradas que apresentaram diferenças nas duas edições, em um total de 14 percursos adicionais. Com 29 quadros extras antes de sair, obtivemos a mesma classificação e a mesma quantidade de fases em cada divisa. A cobertura visual corresponde aos recortes identificados na planilha. [Registros das repetições](repeticoes.json.gz)

## Capturas e conferência

Os quatro arquivos de telas contêm 544 PNGs originais, uma imagem por parada de cada percurso principal. O JSON identifica o quadro de cada tela e o retângulo que deve ser recortado. O arquivo de recortes guarda cada sequência distinta de pixels uma vez, com o SHA-256 dos pixels RGB no nome. As caixas amarelas aparecem apenas nas figuras de comparação. [Telas Coast00–08](telas-00-08.zip) · [Telas Coast09–17](telas-09-17.zip) · [Telas Coast18–25](telas-18-25.zip) · [Telas Coast26–33](telas-26-33.zip) · [Recortes das fases](recortes.zip)
