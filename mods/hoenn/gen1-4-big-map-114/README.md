# Big Map entre a Rota 114 e a Rota 36

Aplicar depois de [canal-unico](../gen1-4-canal-unico/README.md), sobre o par do #405. [Comparação no mGBA](../../../docs/design/big-map-114/README.md) e [hashes completos](manifest.json).

## Projeção

A foz 96.7 e o canal 95.67 têm origens diferentes na grade usada pela câmera. A saída oeste da 114 em x=0, y=8…15 conecta a x=7, y=17…24 da 36. A projeção espacial antiga colocava o jogador na coluna correta, mas cinco ou seis linhas ao sul. O desenho do Big Map tem uma só curva em (13,65).

O código em [marcador.s](marcador.s) usa essa curva para as oito entradas e o braço que segue para o norte até a virada a leste em 92.0. Nesse trecho, várias casas jogáveis compartilham o mesmo ponto do mapa. A partir de x=8 de 92.0 volta a valer a projeção horizontal anterior. No sentido sul de 95.67, as linhas 25…31 percorrem a coluna 13 até a linha 72, onde começa 95.72. O terreno, a câmera, as conexões, os encontros, os saves e os fundos dos dois zooms permanecem iguais.

A chamada Thumb em `0x46E010` entra em `[0x4F1FC0,0x4F1FF4)`, após a tabela do #401. Os demais casos seguem para `0x4EBD00`. A montagem verifica a base, o destino anterior e o espaço livre. Os BPS verificam os hashes de entrada, do patch e de saída.

## Reproduzir

A partir da raiz, com Python, Pillow, as dependências do [Porymap](../../../tools/porymap/README.md) e binutils para ARM. O diretório de entrada reúne os dois arquivos Gen 1–4 de `roms/`, `SHA256SUMS` e `Porymap/Journey-Gen1-4.zip` do commit `bf5d6987`. A saída precisa ser um caminho novo.

```sh
python3 mods/hoenn/gen1-4-big-map-114/montar.py entrada saida
cmp saida/roms/Pokemon-Journey-Gen1-4-Normal.gba roms/Pokemon-Journey-Gen1-4-Normal.gba
cmp saida/roms/Pokemon-Journey-Gen1-4-Hard.gba roms/Pokemon-Journey-Gen1-4-Hard.gba
cmp saida/Porymap/Journey-Gen1-4.zip Porymap/Journey-Gen1-4.zip
python3 tools/porymap/migrar.py conferir
python3 tools/stability/decisoes.py
python3 -m unittest tools/stability/test_decisoes.py
```

A [rotina de campo](../../../tools/stability/campo_decisoes.py) usa o mGBA para cruzar as oito passagens, abrir o Big Map em 1× e 2× e voltar. Confira os comandos em [Game Stability](../../../tools/stability/README.md).
