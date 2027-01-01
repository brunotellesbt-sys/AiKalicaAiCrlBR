# Rota 129 e o caminho inferior

A [retificação do autor](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/403#issuecomment-8272109445) prevalece sobre a interpretação geral do aviso #403. O #404 reabriu por engano o atalho superior retirado no #357. Para chegar à 90 e à 91, saia pelo sul da 130 e siga para leste. A 129 continua ligada à 128, à 130 e ao Dive. Em Vermilion continuam abertas a entrada da Rota 6 e as duas faixas sob o terminal.

## Normal

À esquerda, #401. À direita, canal único. O GPS da 129 volta à junção com a 128. Abaixo do mapa, o limite leste, o limite sul e a outra margem da antiga passagem. Capturas do mGBA na mesma posição, ampliadas 2× sem suavização.

![Big Map e recifes na Normal](Normal.png)

## Hard

A mesma sequência na Hard, com os caminhos inferiores preservados.

![Big Map e recifes na Hard](Hard.png)

## Integração com Fallarbor

A base é o #401, integrado à main em `4f8ee457`. Nas duas edições, a 114 mantém a saída oeste para Cinnabar e a saída sul para a 115. A comparação das ROMs confirmou que todos os 1.270 bytes alterados pelo #401 foram preservados. Em cada edição, o percurso de ida e volta no mGBA somou 604 passos pelo oeste e 262 pelo sul. A [galeria do #401](../passagem-fallarbor/README.md) registra as bordas da base.

## Verificação

| Edição | ROM | Capturas, saves e percursos |
| --- | --- | --- |
| Normal | [35e942b4](../../../roms/Pokemon-Journey-Gen1-4-Normal.gba?raw=1) | [Normal.zip](../../../mods/hoenn/gen1-4-canal-unico/Normal.zip) |
| Hard | [988971df](../../../roms/Pokemon-Journey-Gen1-4-Hard.gba?raw=1) | [Hard.zip](../../../mods/hoenn/gen1-4-canal-unico/Hard.zip) |

Em cada edição, o GPS passou de (125,96) para (128,96) nas duas escalas. Os comandos de ida e volta cobriram 135 passos por sentido desde a 130, 82 sob o cais de Vermilion e a conexão com a Rota 6. A preparação posiciona o jogador, ativa Repel e usa o comando do jogo para simular o nadador da 90 já derrotado. Após a preparação, o percurso usa os controles do mGBA.

As nove baterias de cada edição foram gravadas no #401. Depois do primeiro Continue na ROM nova, o teste salva pelo menu, reinicia, compara as 210 células da câmera, dá um passo e volta. As posições válidas permanecem no lugar. As demais voltam à água dentro do mesmo mapa.

[Montagem e migração](../../../mods/hoenn/gen1-4-canal-unico/README.md) · [Registro vigente](../../../tools/stability/decisoes.json) · [Mapa exportado](../../../mods/hoenn/gen1-4-canal-unico/atlas.png) · [SHA-256](../../../roms/SHA256SUMS)
