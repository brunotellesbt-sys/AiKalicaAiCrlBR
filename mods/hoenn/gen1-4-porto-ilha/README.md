# Divisa do porto da Ilha 5 com Five Isle Meadow

[Antes e depois](../../../docs/design/porto-ilha5/README.md) · [Normal](provas/Normal.zip) · [Hard](provas/Hard.zip)

Ao entrar em Meadow (J650), a câmera ainda mostra o porto (J636). O banco secundário de Meadow acabava em `0x317`, antes das peças do prédio e do deque. J650 agora usa o banco secundário de J636, que também contém as peças de Meadow. Os outros mapas mantêm seus próprios bancos.

A fileira de pedrinhas passa abaixo do deque e dobra em (23, 20) no sistema de coordenadas do porto. Os dois lados projetam a mesma quina no limite externo do mapa. A coluna 0 de Meadow fica livre para seguir ao sul. As 17 alterações de terreno retiram a meia pedra da encosta e os obstáculos do canal. A rocha inteira perto do telhado fica no lugar.

O Continue em `0x47B900` descarta a cópia antiga dos blocos visíveis perto dessa divisa e chama o tratamento do #320. No mGBA, as duas edições atravessaram a praia e o canal nos dois sentidos, tentaram cruzar o contorno e retomaram um save do #320 no acesso sul.

## Reprodução

Use as ROMs do #320 em `BASE320`, uma pasta de saída e a biblioteca de campo do mGBA em `LIB`. O arquivo [manifest.json](manifest.json) identifica as bases e os patches BPS de ida e volta.

```sh
mod=mods/hoenn/gen1-4-porto-ilha
python3 "$mod/montar.py" "$BASE320" "$OUT"
for ed in Normal Hard; do
    python3 "$mod/provar.py" "$LIB" "$BASE320" "$OUT/roms" "$OUT/provas" "$ed"
done
```
