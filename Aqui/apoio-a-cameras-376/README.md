# Apoio à IA A · Provas do estaleiro e dos dois canais

[Normal.zip](Normal.zip) · [Hard.zip](Hard.zip) · [Galeria](../../docs/design/apoio-a-cameras-376/README.md) · [Base e montagem](../../mods/hoenn/gen1-4-cameras-376/README.md)

Cada ZIP contém os PNG originais do mGBA, as posições e os saves descartáveis. A preparação usa a bateria de 24 insígnias, repelente e posicionamento inicial. Depois, cada passagem é feita com o direcional.

1. Em `antes/`, a versão do #377 salva na última casa da praia. Siga sete passos para o sul até Coast07 e volte para o norte.
2. Em `depois/`, o Continue carrega aquele mesmo `praia.sav` na ROM nova. Salve, reinicie e carregue no cais e no canal. Tente ir para oeste no recife de (0,5). O jogador permanece em (1,5) e pode voltar à praia.
3. Em `sobreposicoes/`, acompanhe os passos laterais, a entrada no porto e a volta. O último campo de cada linha registra o bloco lido no mapa ativo à esquerda da entrada. Água `0x112B` no mar coincide com `0x32F3` em Coast23 e `0x3116` em Coast01. Em Sea509 a posição de referência fica fora do mapa e o campo fica nulo.

O roteiro confere posição, Surf, controle, ponteiro do layout ativo e contador de gráficos temporários zerado. Em cada lado das duas divisas de Lavender há três quadros separados por 12 frames. O teste alinha os recortes por um passo de 16 pixels e compara os pixels das tábuas, excluindo as ondas animadas. São 1.344 pixels no trecho da praia e 3.608 no do estaleiro. Os testes também conferem as 53 câmeras anteriores e os registros de 30 travessias por trecho do #375.

## Repetir

Para ler os ZIPs, use `PYTHONPATH=tools/hoenn python3 -m unittest test_gen1_4_cameras_376`. Para repetir no mGBA com Pillow e libmgba 0.10, execute o bloco de montagem vinculado acima e, no mesmo terminal, rode o seguinte.

```sh
cc -O2 -shared -fPIC tools/rom_hacks/mgba_bridge.c -lmgba -o "$out/mgba.so"
for ed in Normal Hard; do
    python3 Aqui/apoio-a-cameras-376/provar.py "$out/mgba.so" "$out/base" "$out/final" "$out/provas" "$ed"
done
```
