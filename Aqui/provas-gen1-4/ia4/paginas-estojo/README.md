# Como trocar de página no cartão

Abra o menu com **Start** e escolha seu nome. A faixa BADGES mostra o número da página entre as setas. Use **R** ou **Select** para avançar e **L** para voltar. A contagem ao lado da região vai até oito e TOTAL vai até 24.

| Edição | Antes, no #264 | Hoenn após Continue | Kanto após Continue | Extras após Continue |
| --- | --- | --- | --- | --- |
| [Normal](Normal/resultado.json) | ![Antes](Normal/antes-hoenn.png) | ![Página 1](Normal/continue-hoenn.png) | ![Página 2](Normal/continue-kanto.png) | ![Página 3](Normal/continue-extras.png) |
| [Hard](Hard/resultado.json) | ![Antes](Hard/antes-hoenn.png) | ![Página 1](Hard/continue-hoenn.png) | ![Página 2](Hard/continue-kanto.png) | ![Página 3](Hard/continue-extras.png) |

## Integração com a câmera da Rota 114

O par integrado inclui a câmera do #265 antes das páginas. As capturas e os arquivos de resultado abaixo são do ensaio da IA 4 em `ca16be62`, com o cartão aplicado diretamente sobre o #264. A verificação refaz esse ensaio em memória até conferir os dois hashes registrados. Em cada edição, a única diferença entre a ROM das capturas e a integrada fica nos intervalos da câmera, `[0x151786, 0x15178A)` e `[0x4F3B50, 0x4F3B90)`. O [teste dos intervalos](../../../../tools/hoenn/test_gen1_4_paginas_estojo.py) compara todos os bytes e exige o BPS novo sobre a base correta. Mantivemos os registros originais sem revisitar o cenário da foto 11.

### Cartão na saída do canal com o par integrado

| Edição | Após reiniciar | Hoenn | Kanto | Extras | Bateria |
| --- | --- | --- | --- | --- | --- |
| [Normal](canal/Normal/registro.json) | ![Canal](canal/Normal/continue.png) | ![Página 1](canal/Normal/continue-hoenn.png) | ![Página 2](canal/Normal/continue-kanto.png) | ![Página 3](canal/Normal/continue-extras.png) | [SAVE](canal/Normal/canal.sav) |
| [Hard](canal/Hard/registro.json) | ![Canal](canal/Hard/continue.png) | ![Página 1](canal/Hard/continue-hoenn.png) | ![Página 2](canal/Hard/continue-kanto.png) | ![Página 3](canal/Hard/continue-extras.png) | [SAVE](canal/Hard/canal.sav) |

As duas partidas usaram uma cópia da bateria de `oeste/107-00` do #264. O jogador ficou em Surf em 96.8 (2,30), na saída editada. Em cada edição, R, L e Select fizeram uma volta completa cada um. O ensaio repetiu os nove comandos após SAVE, reinício e Continue. As 36 transições mantiveram os recortes das três páginas, as 24 insígnias e a posição. O teste compara as flags de progresso de cada bateria e os pixels das faixas com as capturas anteriores.

O teste visual confere também a fileira de cinco recifes à esquerda e os 80 × 56 pixels de água abaixo dela, na entrada e após Continue. A referência é outra faixa de água na mesma tela, para que a animação das ondas não cause diferença falsa. A [captura antiga do canal](../../ia3/rota114/divisas/README.md) conserva a fileira, mas falha na comparação da água nas duas edições.

## Conferência anterior no mGBA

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

Para revisar uma mudança nesta área, execute os comandos abaixo na raiz com Pillow e libmgba. Para apenas ler os registros, execute a última linha. As capturas e os saves de teste vão para a pasta temporária.

```bash
set -eu
tmp=$(mktemp -d)
cc -O2 -shared -fPIC tools/rom_hacks/mgba_bridge.c -lmgba -o "$tmp/bridge.so"
python3 Aqui/provas-gen1-4/ia4/paginas-estojo/canal.py "$tmp/bridge.so" "$tmp/telas"
python3 -m unittest discover -s tools/hoenn -p test_gen1_4_paginas_estojo.py -v
```
