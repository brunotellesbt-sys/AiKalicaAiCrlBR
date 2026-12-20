# Ilhotas do Atlas · Normal e Hard

As seis praias menores dos mapas 90.60, 90.62, 90.66, 92.50, 94.10 e 94.11 ficaram livres de grama alta. As ilhas principais têm areia para desembarcar e uma faixa de relva baixa contornando as moitas. Quem procura Natu ainda pode encontrá-lo na ilha ao sul de Three Isle Port, em 90.66.

## Antes e depois

Capturas do mGBA na Normal. O #302 está à esquerda e a revisão à direita. As linhas mostram a ilhota menor em 90.60, a de Natu em 90.66, a de Spoink em 90.64 e a passagem de areia em 92.52.

![Praia menor, ilha de Natu, ilha de Spoink e caminho na ilha maior](comparacao.png)

Em 93.20, 91.63 e 91.32, compare a espuma nas pontas de areia. A última linha mostra o caminho em 93.21. Para comparar a curva da onda, as duas colunas usam a mesma sequência de entrada e espera no mGBA.

![A espuma acompanha as curvas e a areia separa as duas moitas](pontas.png)

## Continue na ilha de Spoink

Em 90.64, a única faixa de grama tinha três casas. A ilha ganhou 11 casas de praia ao norte e agora comporta uma moita de nove casas. Se o save antigo estiver em Surf sobre uma dessas 11 casas, o Continue pelo menu do jogo retoma na água na mesma coluna, uma a três casas ao norte. Quem salvou a pé na nova área mantém a posição.

Na Hard, a linha de cima mostra o save em Surf no #302, a retomada e o desembarque. A linha de baixo mostra a caminhada na grama, o novo Continue e a volta ao mar.

![Sequência de Surf e caminhada na Hard](surf.png)

## Evidências

- [Arquivo de campo](provas.zip) com PNGs e dois registros campo.json. Cada registro inclui os hashes das ROMs, a grade lida no mGBA e os 33 trajetos curtos de ida e volta. As linhas da grade contêm x, y, bloco anterior e bloco final.
- [Mapas completos e coordenadas](../../../docs/design/ilhotas/README.md) e [montagem](../../../mods/hoenn/gen1-4-praias-ilhotas/README.md).
- [Roteiro de campo](campo.py). O teste prepara a posição inicial por mapa, ativa Repel para caminhar e usa os controles para os passos, Surf e salvamento. Lê os 379 blocos em cada edição e consulta a regra de encontros da grama e da areia nas sete áreas do #302. Verifica também um save antigo na grama removida em 90.60 (13,12). Os trajetos são locais e não cobrem todas as conexões do Atlas.
