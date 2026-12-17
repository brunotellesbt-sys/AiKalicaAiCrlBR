# Câmera da saída sul da Rota 114 · Gen 1–4

Etapa entre a [foz do #264](../gen1-4-foz/README.md) e as [páginas do cartão](../gen1-4-paginas-estojo/README.md). Os [downloads](../../../roms/README.md) e a montagem do navegador usam a mesma transformação. A [comparação no mGBA](../../../Aqui/provas-gen1-4/ia3/rota114/divisas/README.md) registra a diferença no canto inferior esquerdo.

| Edição | Entrada do #264 | SHA-256 da ROM após a correção | Retorno ao #264 |
| --- | --- | --- | --- |
| [Normal](Normal.bps) | `cf732c4d` | `e95880685fe3a2f9578a1a96f0fc38d4096b3e1c27ff968f07887aff9b492360` | [Inverso](Normal-volta.bps) |
| [Hard](Hard.bps) | `73610dd5` | `50f35691054d87e42a6d52acb3ee09db1898027871fc8542868d9a7a1f07695a` | [Inverso](Hard-volta.bps) |

## Origem dos pixels

A consulta de cantos da câmera procura terreno até o segundo vizinho. Na saída de 96.8 para 92.69, a oeste fica 92.71, de uma única coluna. A água seguinte já pertence a 92.74. Vista do canal, a câmera repetia o recife de borda de 92.69. Vista do mar, encontrava a água correta. O problema se invertia na volta.

[O desvio Thumb](canto.s) atua na consulta de desenho em `0x151786`, depois da comparação com `MAPGRID_UNDEFINED`. A rotina ocupa 64 bytes em `[0x4F3B50,0x4F3B90)`. Para o layout ativo de 96.8, as coordenadas locais de x = −7…−3 e y = 32…37 correspondem a x = 26…30 e y = 0…5 de 92.74. Ela lê o bloco original, usa a máscara e o retorno do motor. Nos demais casos executa as duas instruções substituídas e prossegue na busca existente. O [montador](montar.py) confere os três deslocamentos, as dimensões, os bancos, as 30 palavras de água, o código anterior e o espaço livre.

O desvio não grava na grade de movimento, na VRAM nem no save. O jogador não ganha uma saída a oeste. Terreno, portas, conexões, posições, encontros, Atlas, Continue v13, cartão e demais sistemas mantêm os bytes do #264. As provas de pesca e de encontros da IA 2 continuam associadas ao #264. A montagem histórica pode ser recuperada em uma pasta separada com o BPS inverso.

## Verificação e reconstrução

Na raiz do repositório, com Python 3 e binutils para ARM, recuperar o par anterior em uma pasta temporária e reconstruir a partir do código-fonte. Os BPS e [hashes](manifest.json) também são conferidos na ida e na volta.

```bash
set -eu
m=mods/hoenn/gen1-4-camera-114
tmp=$(mktemp -d)
mkdir "$tmp/base" "$tmp/camera"
PYTHONPATH=tools/hoenn python3 - "$tmp" <<'PYTHON'
from pathlib import Path
from gen1_4_downloads import rom_at_layer
import sys
for ed in ('Normal', 'Hard'):
    name = f'Pokemon-Journey-Gen1-4-{ed}.gba'
    for folder, layer in [('base', 'gen1-4-foz'), ('camera', 'gen1-4-camera-114')]:
        data = rom_at_layer(Path.cwd(), ed, layer)
        (Path(sys.argv[1]) / folder / name).write_bytes(data)
PYTHON
python3 "$m/montar.py" "$tmp/base" "$tmp/out"
for f in "$tmp/out/"*; do
    case "$f" in
        *.gba) cmp "$f" "$tmp/camera/$(basename "$f")" ;;
        *) cmp "$f" "$m/$(basename "$f")" ;;
    esac
done
(cd "$m" && sha256sum -c SHA256SUMS)
python3 tools/hoenn/gen1_4_downloads.py
python3 -m unittest discover -s tools/hoenn -p test_foz_114_cameras.py -v
```

Para reproduzir as capturas e a pesca do #264, usar a cópia em `$tmp/base` no lugar das ROMs atuais. Para reconstruir o #264 pelo procedimento daquela versão, comparar seu resultado com essa cópia.
