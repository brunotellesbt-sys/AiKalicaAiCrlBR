# Cartão do treinador · Gen 1–4 Normal e Hard

As insígnias agora ficam dentro dos oito quadros numerados. A contagem de cada página e o total ficam ao lado de **BADGES**. Abra o cartão pelo menu do treinador. **R** e **Select** avançam uma página. **L** volta uma página.

## Antes e depois do Continue

As capturas mostram a mesma bateria de teste com as 24 insígnias. Na versão anterior, os ícones cobriam parte do tempo de jogo e do título. O contador atravessava a borda inferior. Na coluna direita, a partida foi salva pelo menu e reaberta em um novo núcleo do mGBA.

| Edição e página | Antes, par do #257 | Depois de salvar e reiniciar |
| --- | --- | --- |
| Normal · Hoenn | ![Hoenn antes](Normal/antes-hoenn.png) | ![Hoenn após Continue](Normal/continue-hoenn.png) |
| Normal · Kanto | ![Kanto antes](Normal/antes-kanto.png) | ![Kanto após Continue](Normal/continue-kanto.png) |
| Normal · Extras | ![Extras antes](Normal/antes-extras.png) | ![Extras após Continue](Normal/continue-extras.png) |
| Hard · Hoenn | ![Hoenn antes](Hard/antes-hoenn.png) | ![Hoenn após Continue](Hard/continue-hoenn.png) |
| Hard · Kanto | ![Kanto antes](Hard/antes-kanto.png) | ![Kanto após Continue](Hard/continue-kanto.png) |
| Hard · Extras | ![Extras antes](Hard/antes-extras.png) | ![Extras após Continue](Hard/continue-extras.png) |

## Conferência de posições

O teste antigo aceitava três páginas diferentes e a volta pelos botões mesmo com os oito quadros vazios. O [teste atual](../../../../tools/hoenn/test_gen1_4_estojo.py) compara cada quadro de 16 × 16 com o estado vazio e o completo. Também verifica o contador, a moldura e a faixa de tempo. As imagens antigas reproduzem a falha nas seis combinações de página e edição.

| Controle de cinco insígnias | Hoenn · 1 e 8 | Kanto · 4 e 7 | Extras · 2 |
| --- | --- | --- | --- |
| Normal | ![Duas de Hoenn](Normal/parcial-hoenn.png) | ![Duas de Kanto](Normal/parcial-kanto.png) | ![Uma extra](Normal/parcial-extras.png) |
| Hard | ![Duas de Hoenn](Hard/parcial-hoenn.png) | ![Duas de Kanto](Hard/parcial-kanto.png) | ![Uma extra](Hard/parcial-extras.png) |

Usei cópias de `lados/foto11.sav` das [provas do #235](../plantas-235/provas.zip). O jogador ficou em (22,52) do interior editado 87.3 durante todo o ensaio. Usei apenas o menu. A bateria com 24 insígnias passou por SAVE, reinício e Continue. Os controles com cinco e zero foram preparados em memória e descartados sem salvar. O relógio pode avançar entre as leituras.

[Normal](Normal/resultado.json) e [Hard](Hard/resultado.json) registram os hashes das ROMs e das baterias. Cada sequência contém a abertura em Hoenn, três toques de R, L e Select. Cada linha registra o botão, a página e a soma da faixa inferior. Os arquivos `cartao.sav` são cópias de teste.

O [teste local do player](../../../../mods/hoenn/versions-validation/browser-gen1-4-atlas-campaign/browser-versions.json) confirmou que Jogar e Baixar usam os mesmos arquivos da pasta [roms](../../../../roms/SHA256SUMS). O Pages acompanha a publicação da main.

## Repetir na raiz do repositório

Usar Python 3 com Pillow, GCC e libmgba. O gravador aceita o par do #263, o do [#264](../../../../mods/hoenn/gen1-4-foz/README.md), o da [câmera da foz](../../../../mods/hoenn/gen1-4-camera-114/README.md) e o [cartão com as setas](../paginas-estojo/README.md). Ele desfaz na cópia de teste as camadas que vieram depois do cartão e confere os hashes do #263 e do #257 antes de abrir o mGBA. As ROMs e os saves de entrada ficam intactos.

```bash
set -eu
tmp=$(mktemp -d)
gcc -O2 -shared -fPIC tools/rom_hacks/mgba_bridge.c -lmgba -o "$tmp/bridge.so"
python3 Aqui/provas-gen1-4/ia4/estojo-alinhado/gravar.py "$tmp/bridge.so" roms "$tmp/provas"
python3 -m unittest discover -s tools/hoenn -p test_gen1_4_estojo.py -v
```
