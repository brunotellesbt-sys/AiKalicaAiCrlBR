# Cerulean Port · Rota 25 (37.44)

[Antes e depois](../../../docs/design/cerulean-cais/README.md) · [223 células alteradas desde o #330](grade.tsv) · [SHA-256 das ROMs e dos BPS](manifest.json) · [Provas no mGBA](../../../Aqui/ia6-kanto/cerulean-cais/README.md)

A montagem parte da dupla Gen 1–4 do #330. O Porymap registra a grade J516, o evento em Route25_Frlg e três arquivos do banco secundário `s10b8960x10b8900` (gráficos, blocos e atributos). A grade mantém 72 × 20, as conexões, a casa, o cais e a porta em (64,9). As coordenadas começam em zero.

- A face leste termina em (71,7). A água do porto usa a mesma animação até a borda. A fileira de pedras vem da encosta oeste, passa pelo sul do cais e sobe à direita. A coluna 71 está bloqueada para Surf. Em y=12 e 13, só a água aparece diante da proa. O jogador alcança o cais pela linha y=14 até x=69.
- Em (41,17) e (71,8), os metatiles 2EA e 2EB combinam a pedra com a borda lateral e a horizontal. A montagem ocupa sete quadrantes vazios (340 a 343 para as pedras e 344 a 346 para as curvas, em hexadecimal), mantém a animação da água e grava os gráficos comprimidos em `0x1549000`. A verificação rejeita blocos ou gráficos em uso nos seis mapas desse banco. O canto de (72,8) usa a curva 323.
- O trecho atrás do telhado, a borda da montanha e a margem junto à cerca usam os quatro quadrantes de água de 12B. A paleta 6 criava uma faixa escura no encontro com a paleta 4 do mar. Os blocos 31F a 326 preservam a animação e os atributos de água. O bloco 327 arredonda a grama sob a ponta da cerca. Os dois lagos do jardim mantêm os blocos de origem.
- A montagem copia os 159 blocos do banco de Cerulean e seus atributos para `0x154A000` e `0x154AB00` e acrescenta os nove blocos ao final. A grade usa o último deles desde a preparação para que o Porymap reconheça toda a tabela realocada. As 45 posições alteradas em relação a `902aa67` mantêm altura e colisão.
- O evento local 14 continua em (68,13) e usa a orientação nativa para a direita. O casco mantém colisão. Os outros barcos conservam seus gráficos e orientações.
- `vista.c` prolonga o mar fora da grade onde a câmera antes repetia a montanha. A leitura em `0x151786` passa por `0x47A400` e conserva o tratamento anterior para as outras áreas. A abertura fica na borda do mapa atual, sem ligação com outra rota.
- `continuar.c` atualiza a orientação e descarta a imagem antiga da margem ao carregar o save do porto. Se a posição salva passou a coincidir com o recife, o casco ou a água bloqueada atrás das pedras, o jogador volta à água livre. A chamada em `0x46E036` passa por `0x47A600` e preserva a rotina do #321 em `0x47AA00`.

## Reproduzir

Use a pasta `roms` do #330 como `BASE330`, com as somas originais. A montagem usa Porymap e a cadeia de ferramentas arm-none-eabi. Cada BPS de volta recupera a ROM anterior da mesma edição.

```sh
python3 -B mods/hoenn/gen1-4-cerulean-cais/montar.py BASE330 SAIDA
python3 -B tools/porymap/migrar.py conferir
python3 -B tools/porymap/revisar_tiles.py conferir 37.44 --area 41 0 71 19 --faixa 66 14 69 14 --faixa 66 15 70 15 --projeto Porymap/Journey-Gen1-4.zip --saida REVISAO
python3 -B -m unittest discover -s tools/hoenn -p 'test_gen1_4_cerulean_cais.py'
```
