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

## Recompensas dos oito líderes extras

Com a Normal e a Hard do #266, o cartão leu **23/24 no meio de cada percurso e 24/24 na volta**. São oito revanches independentes por edição. Cada uma partiu da mesma bateria preparada para a versão do [#235](../plantas-235/README.md), com uma insígnia diferente retirada antes da entrada. Em todas elas, Hoenn e Kanto mantiveram 8/8. Na terceira página, somente o quadro do líder testado mudou.

| Quadro em Extras | Líder | Normal | Hard |
| --- | --- | --- | --- |
| 1 | Morty | 7/8 → 8/8 | 7/8 → 8/8 |
| 2 | Whitney | 7/8 → 8/8 | 7/8 → 8/8 |
| 3 | Steven | 7/8 → 8/8 | 7/8 → 8/8 |
| 4 | Bugsy | 7/8 → 8/8 | 7/8 → 8/8 |
| 5 | Candice | 7/8 → 8/8 | 7/8 → 8/8 |
| 6 | Clair | 7/8 → 8/8 | 7/8 → 8/8 |
| 7 | Karen | 7/8 → 8/8 | 7/8 → 8/8 |
| 8 | Oak | 7/8 → 8/8 | 7/8 → 8/8 |

O [teste automatizado](../../../../tools/hoenn/test_gen1_4_paginas_estojo.py) lê os arquivos `N-meio.sav` e `N-volta.sav` do [arquivo de provas](../plantas-235/provas.zip). Ele confere os setores dos dois registros de cada bateria, a continuidade entre eles, o mapa e as coordenadas do jogador. Entre os dois salvamentos, apenas cinco indicadores de progresso mudaram em cada caso. São o terceiro e o quarto treinador, o líder, a insígnia e a entrega da TM. Substituir a bateria final de Morty pela de Whitney faz o teste falhar mesmo com 24/24 nas duas.

O [teste de instruções](recompensas.py) usa Unicorn 2 para executar a leitura dos 24 quadros em `0x0822EF1E` e a montagem da legenda em `0x0822E8D0`. Ele pula a cópia da paleta e para antes do desenho. Além dos 16 salvamentos por edição, confere 71 combinações em memória. Elas cobrem todos os totais e cada insígnia como única presente ou única ausente. Inverter os dois primeiros identificadores de Extras na cópia de teste mantém 7/8 e 23/24, mas a conferência da posição detecta a troca.

Para repetir sem abrir mapas, rode na raiz com Python 3 e Pillow. A segunda linha requer `unicorn==2.1.4`.

```bash
python3 -m unittest discover -s tools/hoenn -p test_gen1_4_paginas_estojo.py -v
python3 Aqui/provas-gen1-4/ia4/paginas-estojo/recompensas.py
```

### Par publicado

Em 17/12, com a main em `faecea6f`, [Jogar e Baixar](https://brunotellesbt-sys.github.io/AiKalicaAiCrlBR/) entregaram os mesmos 33.554.432 bytes de cada edição. A [verificação no Chromium](pages-266.json) usou janelas de 1280 × 844 para Normal e 390 × 844 para Hard. O mGBA iniciou com identificadores de save distintos. A verificação cobre a abertura do player e os downloads. Os percursos e combates estão nas provas arquivadas.

## Repetir apenas a prova de menu

Para revisar uma mudança nesta área, execute os comandos abaixo na raiz com Pillow e libmgba. Para apenas ler os registros, execute a última linha. As capturas e os saves de teste vão para a pasta temporária.

```bash
set -eu
tmp=$(mktemp -d)
cc -O2 -shared -fPIC tools/rom_hacks/mgba_bridge.c -lmgba -o "$tmp/bridge.so"
python3 Aqui/provas-gen1-4/ia4/paginas-estojo/canal.py "$tmp/bridge.so" "$tmp/telas"
python3 -m unittest discover -s tools/hoenn -p test_gen1_4_paginas_estojo.py -v
```
