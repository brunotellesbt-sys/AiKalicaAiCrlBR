# Entrega única de Old Rod e Super Rod

Aplicar o BPS da edição **depois da [paginação da AREA do #202](../gen1-4-area-paginas/README.md)**. O [manifesto](manifest.json) identifica os dois GBAs de entrada e saída por SHA-256. Cada patch tem 263 bytes. A distribuição no Pages fica com a IA 1.

O [montador](build.py) redireciona cinco bytes em cada uma das quatro entradas dos pescadores. Os eventos em `0x1FE7F10…0x1FE7FCF` preservam a consulta ao registro local e conferem também a bolsa e o PC antes de oferecer a vara. Se o jogo já a entregou, o pescador segue o diálogo existente. O próprio jogo continua cuidando da escolha, do espaço, da entrega e da gravação do registro de sucesso. Os mapas, a Good Rod, as tabelas de encontros e o formato de save ficam intactos.

## Reprodução

Use Python 3.10 ou posterior com as asserções habilitadas, Pillow, compilador C e libmgba-dev. As provas usaram mGBA 0.10.5. Em `CAMPANHA202`, forneça as duas bases já com a paginação, nomeadas `Normal.gba` e `Hard.gba`.

```bash
set -eu
tmp=$(mktemp -d)
mod=mods/hoenn/gen1-4-varas
provas=Aqui/ia5-camaras-e-treino/varas
python3 "$mod/build.py" "$CAMPANHA202" "$tmp/patches"
cmp "$mod/manifest.json" "$tmp/patches/manifest.json"
cc -O2 -fPIC -shared tools/rom_hacks/mgba_bridge.c -o "$tmp/mgba.so" -lmgba
for ed in Normal Hard; do
    cmp "$mod/$ed.bps" "$tmp/patches/$ed.bps"
    python3 "$provas/testar_varas.py" "$tmp/mgba.so" "$ed" "$CAMPANHA202/$ed.gba" "$tmp/provas"
done
python3 "$provas/conferir.py"
```

A última linha confere as [provas arquivadas](../../../Aqui/ia5-camaras-e-treino/varas/README.md). Os novos resultados e saves ficam em `$tmp/provas`. O número de lançamentos e o conteúdo de uma bateria nova podem variar entre execuções.
