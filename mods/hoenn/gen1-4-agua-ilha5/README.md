# Água na entrada da Rota 69

[Antes e depois](../../../docs/design/agua-ilha5/README.md) · [Normal](provas/Normal.zip) · [Hard](provas/Hard.zip)

A câmera de Sea 300 desenha parte da Ilha 5 usando os números dos blocos da ilha. O bloco `0x1D9` usa a paleta 4 na ilha e a paleta 6 em Sea 300. O bloco `0x12B` usa a paleta 4 nos dois mapas.

No Porymap 6.3.1, a alteração se limita a J636, coluna 0, linhas 16 a 19. Os quatro blocos passam de `0x11D9` para `0x112B`. O barco, as pedras, a colisão e os encontros continuam iguais. O campo de água segue navegável.

## Reprodução

Use as ROMs do #322 em `BASE322`, a biblioteca de campo do mGBA em `LIB` e uma pasta de saída nova em `OUT`.

```sh
mod=mods/hoenn/gen1-4-agua-ilha5
python3 "$mod/montar.py" "$BASE322" "$OUT"
for ed in Normal Hard; do
    python3 "$mod/provar.py" "$LIB" "$BASE322" "$OUT/roms" "$OUT/provas" "$ed"
done
```

O percurso cruza de Coast 05 (6, 7) para Sea 300 (17, 0), desce um passo e volta. O teste compara os pixels da faixa com os da coluna de água vizinha na mesma captura. Também verifica o Continue com o save anterior e com um novo save na divisa.
