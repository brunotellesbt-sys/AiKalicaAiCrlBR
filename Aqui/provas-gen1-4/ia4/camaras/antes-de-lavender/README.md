# Capturas anteriores à mudança de Lavender

Cada ZIP contém três baterias de 128 KiB da versão pública do #161. Os arquivos JSON registram o SHA-256 da ROM, da bateria inicial e de cada save. Cada teste partiu da cópia com 24 insígnias, na casa ao lado da porta. O jogador entrou, caminhou até a espécie e usou uma Master Ball fornecida na cópia de teste. A captura foi registrada pelo jogo. O teste salvou pelo menu e verificou a posição, a flag e a ausência da espécie após reiniciar o mGBA. A saída ocorreu pelos controles.

| Save | Posição após Continue | Saída na campanha de origem |
| --- | --- | --- |
| 488 · Cresselia | (4, 19) | Vestíbulo da Moon-Dream Cave (4, 4) |
| 491 · Darkrai | (15, 5) | Vestíbulo da Moon-Dream Cave (17, 16) |
| 492 · Shaymin | (12, 27) | Cerulean Cave 1F (5, 6) |

Na sala de Shaymin, o caminho chega à seta pela direita. O teste precisa soltar o direcional ao alcançar a seta e então pressionar no sentido da saída. A repetição da tecla para a esquerda ultrapassava o ponto de retorno.

[Normal](Normal.zip) · [Hashes Normal](Normal.json) · [Hard](Hard.zip) · [Hashes Hard](Hard.json) · [Gerador](../saves_lavender.py)

Para reproduzir com uma cópia do download público, use a biblioteca compilada conforme o [guia da IA 4](../../README.md). Troque Normal por Hard para a segunda edição.

```sh
python Aqui/provas-gen1-4/ia4/camaras/saves_lavender.py Normal Pokemon-Journey-Gen1-4-Normal.gba /tmp/ia4-mgba.so /tmp/saves-lavender
```
