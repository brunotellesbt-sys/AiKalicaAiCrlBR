# Six Island e Water Path no mGBA

[Normal](Normal.zip) · [Hard](Hard.zip) · [Comparações lado a lado](../../../docs/design/water-path-original/README.md)

Cada ZIP contém quatro baterias, os PNGs originais e `campo.json` com as somas das duas ROMs, os passos, as posições do Big Map e a retomada pelo Continue. A base do #324 ainda continha a ponte do #317.

- A trilha foi percorrida a pé. Na água, o teste verifica o limite do porto e da encosta.
- Em Water Path, o percurso segue em Surf pela linha 43 e cruza a divisa leste até a Rota 72. A volta usa a mesma passagem. O Big Map acompanha o jogador de (198,97) até (203,97) em 1× e 2×.
- Quatro saves de teste por edição foram gravados na base e reabertos na versão restaurada. O jogador que estava ao sul do cais retorna a (15,28). Quem estava surfando sob a ponte ou no canal volta a (13,78). A pé, o jogador continua em (7,78). Cada retomada inclui um passo para verificar o controle.

## Reprodução

O [roteiro](campo.py) usa uma cópia de um save preparado, posiciona o personagem no início de cada trecho e marca o treinador 0x524 como vencido na sessão de teste. Os passos e menus usam os controles do emulador. As capturas documentam esses trechos, sem uma campanha completa.

Com a biblioteca de [mgba_bridge.c](../../../tools/rom_hacks/mgba_bridge.c) em `LIB` e as duas ROMs do #324 na pasta `BASE324`, execute a partir da raiz do projeto.

```sh
python3 -B Aqui/ia6-kanto/water-path-original/campo.py "$LIB" BASE324 roms OUT Normal
python3 -B Aqui/ia6-kanto/water-path-original/campo.py "$LIB" BASE324 roms OUT Hard
```
