# Cerulean Port · Rota 25 (37.44)

[Antes e depois](../../../docs/design/cerulean-cais/README.md) · [179 células alteradas](grade.tsv) · [SHA-256 das ROMs e dos BPS](manifest.json) · [Provas no mGBA](../../../Aqui/ia6-kanto/cerulean-cais/README.md)

A montagem parte da dupla Gen 1–4 do #330. O projeto completo do Porymap muda em dois arquivos, `data/layouts/J516/map.bin` e `data/maps/Route25_Frlg/map.json`. A grade mantém 72 × 20, as conexões, a casa, o cais e a porta em (64,9). As coordenadas começam em zero.

- A face leste termina em (71,7). A água do porto usa a mesma animação até a borda. A fileira de pedras vem da encosta oeste, passa pelo sul do cais e sobe à direita. A abertura fica em x=71, y=11 a 14. A linha y=14 liga a abertura ao cais.
- O evento local 14 continua em (68,13) e usa a orientação nativa para a direita. O casco mantém colisão. Os outros barcos conservam seus gráficos e orientações.
- `vista.c` prolonga o mar fora da grade onde a câmera antes repetia a montanha. A leitura em `0x151786` passa por `0x47A400` e conserva o tratamento anterior para as outras áreas. A abertura fica na borda do mapa atual, sem ligação com outra rota.
- `continuar.c` atualiza a orientação e descarta a imagem antiga da margem ao carregar o save do porto. Se a posição salva passou a coincidir com o recife, o casco ou a água bloqueada atrás das pedras, o jogador volta à água livre. A chamada em `0x46E036` passa por `0x47A600` e preserva a rotina do #321 em `0x47AA00`.

## Reproduzir

Use a pasta `roms` do #330 como `BASE330`, com as somas originais. A montagem usa Porymap e a cadeia de ferramentas arm-none-eabi. Cada BPS de volta recupera a ROM anterior da mesma edição.

```sh
python3 -B mods/hoenn/gen1-4-cerulean-cais/montar.py BASE330 SAIDA
python3 -B tools/porymap/migrar.py conferir
python3 -B tools/porymap/revisar_tiles.py conferir 37.44 --area 41 0 71 19 --faixa 71 11 71 14 --faixa 66 14 71 14 --projeto Porymap/Journey-Gen1-4.zip --saida REVISAO
python3 -B -m unittest discover -s tools/hoenn -p 'test_gen1_4_cerulean_cais.py'
```
