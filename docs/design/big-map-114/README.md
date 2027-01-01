# Fallarbor e a curva do Big Map

Na saída oeste da Rota 114, abra o Big Map, feche, dê um passo para a esquerda e abra de novo. O nome muda para Rota 36 e o marcador permanece no encontro dos dois trechos. Volte um passo para conferir a 114. O caminho para Cinnabar e a saída antiga para a 115 continuam abertos.

## Antes à esquerda e depois à direita

A primeira linha mostra o último passo na 114. A segunda mostra o primeiro na 36. Na Normal, o marcador passava de (13,65) para (13,70). Agora a travessia mantém (13,65) nos dois lados.

![Big Map na Normal antes e após o passo para oeste](comparacao.png)

Na Hard em 2×, a câmera do Big Map também acompanha o ponto correto na entrada da 36.

![Entrada da Rota 36 na Hard com zoom](zoom.png)

## Como conferir

- [Normal](Normal.zip) e [Hard](Hard.zip) contêm as capturas originais, as posições registradas e os percursos do mGBA. A base é `bf5d6987`. [Montagem e limites da projeção](../../../mods/hoenn/gen1-4-big-map-114/README.md).
- Cada edição passou pelas oito linhas de acesso nos dois sentidos. O teste abre o mapa em ambas as escalas, verifica a continuação ao norte e acompanha a progressão ao sul até 95.72. O par anterior reprova na primeira entrada.
- Em cada edição foram 302 passos de ida até Cinnabar e 131 até a Rota 115, mais os retornos. Os 866 passos coincidem com a base. O teste de deslocamento usa Repel e o nadador 1533 já vencido. As comparações abrangem os dois trajetos e as transições do porto.
- O projeto do Porymap permanece idêntico, com 11.799 arquivos. A correção altera apenas o cálculo do marcador na ROM. A curva do Big Map representa várias casas de Surf e a posição volta a avançar ao seguir pela linha horizontal para leste.
