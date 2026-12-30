# Travamento ao repetir travessias de Surf

Na versão do #374, alternar entre dois mapas podia esgotar a memória temporária. Em cinco divisas a primeira ida e volta funcionava. Na quinta travessia, duas exibiram a tela azul de falta de memória e três perderam a posição correta do jogador. A ocorrência se repetiu em Normal e Hard.

A correção mantém o personagem em Surf no mapa certo. Em cada uma das oito divisas testadas, as duas edições completaram 30 travessias consecutivas sem acumular buffers de gráficos. Foram 240 por edição, mais uma rodada separada de salvar e recarregar pelo menu.

## Antes e depois

À esquerda, o #374. À direita, o mesmo comando na nova versão. De cima para baixo, Sea120 → Sea124, Sea440 → Sea441 e Sea472 → Coast28. Na última linha, observe a posição relativa do personagem, das pedras e do Poké Mart de Seven Island. O cenário da esquerda nunca chega à posição esperada, mesmo após mais 300 quadros.

### Normal

![Falta de memória e posição incorreta em Normal](Normal.png)

### Hard

![Falta de memória e posição incorreta em Hard](Hard.png)

## Reprodução

Comece em Surf na posição da primeira coluna. Use a direção indicada, volte pela direção oposta e repita sem mudar de mapa por voo ou teletransporte.

| Origem | Ida | Chegada esperada | Resultado anterior na quinta passagem | SAVE e Continue nos dois lados |
|---|---|---|---|---|
| Sea472 (22,13) | Sul | Coast28 (7,0) | Posição incorreta | Sim |
| Sea482 (14,1) | Leste | Coast28 (0,1) | Posição incorreta | — |
| Sea040 (31,9) | Leste | Sea046 (0,1) | Posição incorreta | — |
| Sea120 (2,6) | Leste | Sea124 (0,3) | Falha ao reservar 16.384 bytes | Sim |
| Sea440 (14,1) | Leste | Sea441 (0,1) | Falha ao reservar 12.288 bytes | Sim |
| Sea495 (1,25) | Sul | Coast01 (0,0) | Normal | — |
| Sea000 (1,5) | Sul | Coast07 (0,0) | Normal | — |
| Sea040 (9,9) | Sul | Coast23 (0,0) | Normal | — |

As três últimas travessias servem de controle. A saída de Sea040 para o sul funciona mesmo na versão anterior, enquanto a saída leste falhava. A posição, a leitura de comandos, o estado de Surf e o contador de memória foram registrados a cada passo.

[Registros, fotos e baterias](../../../Aqui/passagem-segura/README.md) · [Montagem e diagnóstico](../../../mods/hoenn/gen1-4-passagem-segura/README.md) · [Normal](../../../roms/Pokemon-Journey-Gen1-4-Normal.gba?raw=1) · [Hard](../../../roms/Pokemon-Journey-Gen1-4-Hard.gba?raw=1)

As mudanças visuais de câmera apontadas no [#374](../apoio-surf-b/README.md#pendências) têm outra causa. Esta rodada testou estabilidade e navegação local. A campanha inteira e as demais divisas continuam fora dessa amostra.
