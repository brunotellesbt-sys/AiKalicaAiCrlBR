# Fuchsia e Seafoam

A camada parte do par da [costa da Rota 36](../gen1-4-costa-36/README.md) do #407. [Comparações e percursos no mGBA](../../../docs/design/fuchsia-seafoam/README.md).

## Conexões

| Mapa de cima | Mapa de baixo | Colunas acima | Colunas abaixo | Deslocamento para sul |
| --- | --- | --- | --- | --- |
| 37.37, Rota 19 | 91.12, Sea112 | 9 a 14 | 1 a 6 | 8 |
| 37.38, Rota 20 | 91.53, Sea153 | 58 a 63 | 17 a 22 | 41 |

Cada volta usa o deslocamento oposto. A montagem conserva a ordem das conexões existentes e acrescenta uma entrada em cada lista. O [registro dos blocos](grade.tsv) inclui colisão e altura. No canal, o bloco 112B tem altura 1 e colisão livre. O recife 1643 delimita as laterais. A Rota 20 mantém as pedras inteiras em cada lado do novo desembarque. Na 19, a pedra que ocupava as duas colunas da direita saiu por inteiro.

O GPS usa a continuação em 0x4EBD68 depois dos casos da 36 e da 129. As demais áreas voltam a 0x0851FE51. Dos 656 bytes devolvidos pela grade do #405 em 0x126A000, os primeiros 168 guardam as conexões e o código começa em 0x126A0A8. A camada conserva o tamanho de cada ROM, os eventos, as dimensões dos mapas, as duas imagens do atlas e a memória de trabalho do jogo.

## Reprodução

Em `entrada`, usar os dois arquivos GBA e o ZIP Journey-Gen1-4 do commit `12c6f066`. A montagem requer o Porymap 6.3.1 do projeto e GNU binutils para ARM. Usar diretórios de saída novos.

```sh
mod=mods/hoenn/gen1-4-fuchsia-seafoam
python3 "$mod/montar.py" entrada saida
cc -O2 -shared -fPIC tools/rom_hacks/mgba_bridge.c -lmgba -o /tmp/mgba.so
python3 "$mod/provar.py" /tmp/mgba.so entrada saida/roms provas
python3 tools/porymap/migrar.py conferir
python3 tools/hoenn/gen1_4_downloads.py
python3 tools/stability/decisoes.py
python3 -m unittest tools/stability/test_decisoes.py
```

O [manifesto](manifest.json) identifica o par de origem, o resultado e os patches BPS de ida e volta. Cada patch exige a edição correspondente.
