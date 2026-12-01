# Colisão de Surf nos recifes do Atlas

O personagem parou diante do recife nos 34 pontos testados, tanto na Gen 1–4 Normal quanto na Hard. Em todas as 68 partidas, também foi possível navegar para uma casa de água livre e voltar à posição inicial.

Selecionamos um recife na rota externa de cada uma das 34 entradas costeiras listadas na prova original do Atlas, de `JourneyAtlasCoast00` a `JourneyAtlasCoast33`. A coluna `mapa_testado` identifica onde a colisão aconteceu. Nove desses mapas também têm testes de treinador. [Planilha com as coordenadas](recifes.tsv) · [Percursos costeiros de referência do projeto](../../../../mods/hoenn/versions/evidence/atlas-surf-layout/coasts/coast-faces-native.json.gz)

## Como repetir uma linha da planilha

1. Carregue a edição indicada no [relatório das ROMs](../README.md). Comece em Surf no mapa e na coordenada de origem da linha. Para cada caso, preparamos essa posição em uma cópia do save da edição e entramos pelo **Continue**.
2. Segure o direcional voltado para o recife durante 60 quadros. No teste, conferimos o mapa e as coordenadas a cada quatro quadros. O jogador permaneceu na origem em todas as 15 leituras de cada partida.
3. Solte o direcional, navegue até a casa de água livre indicada e volte à origem. Essa etapa verifica que o personagem ainda aceita comandos. As marcações de colisão da ROM também foram conferidas nas três casas.
4. Compare os quadros de bloqueio e de água livre com as capturas da edição. O registro completo inclui as quatro posições observadas e os hashes dos pixels e da partida preparada, além do valor hexadecimal de cada bloco de terreno.

Os testes usaram o fast-forward nativo do RetroArch com mGBA e a configuração de texto **FAST**. Depois do Continue, todos os movimentos usaram os botões do jogo. As provas cobrem a colisão local, o movimento adjacente e o retorno. As travessias entre os mapas e a continuidade visual de cada divisa ainda precisam de verificação própria.

[68 resultados em JSON](recifes.json) · [136 capturas originais](capturas.zip) · [Amostra Normal](recifes-Normal.png) · [Amostra Hard](recifes-Hard.png)
