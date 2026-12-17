# Como trocar de página no cartão

Abra o menu com **Start** e escolha seu nome. A faixa BADGES mostra o número da página entre as setas. Use **R** ou **Select** para avançar e **L** para voltar. A contagem ao lado da região vai até oito e TOTAL vai até 24.

| Edição | Antes, no #264 | Hoenn após Continue | Kanto após Continue | Extras após Continue |
| --- | --- | --- | --- | --- |
| [Normal](Normal/resultado.json) | ![Antes](Normal/antes-hoenn.png) | ![Página 1](Normal/continue-hoenn.png) | ![Página 2](Normal/continue-kanto.png) | ![Página 3](Normal/continue-extras.png) |
| [Hard](Hard/resultado.json) | ![Antes](Hard/antes-hoenn.png) | ![Página 1](Hard/continue-hoenn.png) | ![Página 2](Hard/continue-kanto.png) | ![Página 3](Hard/continue-extras.png) |

## Conferência no mGBA

Usei uma cópia de `lados/foto11.sav` de cada edição nas [provas dos ginásios](../plantas-235/provas.zip). O jogador abriu o menu e voltou ao mesmo ponto, (22,52) de 87.3, sem dar passos. As partidas completas passaram por SAVE, reinício do núcleo e Continue. Os dados de progresso e a posição permaneceram iguais.

Em cada abertura, percorri as três páginas com R, voltei com L e repeti a volta completa com Select. Os arquivos de resultado identificam botão, página e hash da faixa a cada toque. Cada página repetida exibiu a mesma faixa. Os quadros e o tempo de jogo ficaram livres.

| Controle em memória | Normal | Hard |
| --- | --- | --- |
| Zero insígnias | [Hoenn](Normal/vazio-hoenn.png) | [Extras](Hard/vazio-extras.png) |
| Cinco insígnias em posições alternadas | [Kanto](Normal/parcial-kanto.png) | [Extras](Hard/parcial-extras.png) |
| Total de um dígito | [9/24](Normal/nove-hoenn.png) | [9/24](Hard/nove-hoenn.png) |
| Total de dois dígitos | [10/24](Normal/dez-extras.png) | [10/24](Hard/dez-extras.png) |

Essas quatro variações foram descartadas sem salvar. O [teste de regressão](../../../../tools/hoenn/test_gen1_4_paginas_estojo.py) compara a legenda com os recortes conferidos nas duas edições e confere a ocupação dos oito quadros. A [montagem](../../../../mods/hoenn/gen1-4-paginas-estojo/README.md) preserva a foz e a rotina de Continue do #264.

## Repetir apenas a prova de menu

Na raiz do repositório, com Pillow e libmgba, execute os comandos abaixo. As capturas e os saves de teste vão para a pasta temporária.

```bash
set -eu
tmp=$(mktemp -d)
cc -O2 -shared -fPIC tools/rom_hacks/mgba_bridge.c -lmgba -o "$tmp/bridge.so"
python3 Aqui/provas-gen1-4/ia4/estojo-alinhado/gravar.py --paginas "$tmp/bridge.so" roms "$tmp/telas"
python3 -m unittest discover -s tools/hoenn -p test_gen1_4_paginas_estojo.py -v
```
