# Gen 1–4 · Estojo de insígnias do cartão

[Normal e Hard prontas para jogar](../../../roms/README.md) · [Capturas e testes](../../../Aqui/provas-gen1-4/ia4/estojo-alinhado/README.md) · [Hashes completos](manifest.json)

| Edição | Entrada do #257 | Saída | Patch sobre o #257 |
| --- | --- | --- | --- |
| Normal | `29009035` | `e7c3529b` | [Normal.bps](Normal.bps) |
| Hard | `10b0f95a` | `44e00b19` | [Hard.bps](Hard.bps) |

Aplique esta etapa uma vez, após o [recuo de Cinnabar](../gen1-4-recuo/README.md). As ROMs em `roms/` já incluem a correção.

O [montador](montar.py) confere o SHA-256 da entrada e as instruções Thumb de `DrawStarsAndBadgesOnCard`. As 19 diferenças de bytes por edição ficam entre `0x22E868` e `0x22EA60`. As duas fileiras de cada insígnia passam a ocupar y=120–135 dentro dos quadros. A rotina mantém a limpeza anterior e desenha a contagem na faixa x=86–196 e y=111–119 em ambas as ramificações. A leitura das 24 insígnias, a ordem das páginas, o verso do cartão e o formato de save permanecem iguais. Nenhuma alteração no mapa ou no Continue.

## Reconstrução pela raiz do repositório

Em um clone com a base `f039cca6` do #262, que manteve as ROMs do #257, execute os comandos a seguir. A saída é o par intermediário do #263. Para comparar com a etapa do #264, o comando abaixo aplica a [foz da Rota 114](../gen1-4-foz/README.md) em memória. O instalador do player também compara as instruções aplicadas diretamente com o resultado dos patches.

```bash
set -eu
tmp=$(mktemp -d)
mkdir "$tmp/base"
for ed in Normal Hard; do
    n="Pokemon-Journey-Gen1-4-$ed.gba"
    git show "f039cca64e493d93d37dc230c6dbcdccc4d2751f:roms/$n" > "$tmp/base/$n"
done
p=mods/hoenn/gen1-4-estojo
python3 "$p/montar.py" "$tmp/base" "$tmp/saida"
for ed in Normal Hard; do
    cmp "$tmp/saida/$ed.bps" "$p/$ed.bps"
done
cmp "$tmp/saida/manifest.json" "$p/manifest.json"
PYTHONPATH=tools/hoenn python3 - "$tmp/saida" <<'PYTHON'
from pathlib import Path
from runpy import run_path
from gen1_4_downloads import rom_at_layer
import sys

foz = run_path("mods/hoenn/gen1-4-foz/montar.py")
for ed in ("Normal", "Hard"):
    name = f"Pokemon-Journey-Gen1-4-{ed}.gba"
    card = (Path(sys.argv[1]) / name).read_bytes()
    final = rom_at_layer(Path.cwd(), ed, "gen1-4-foz")
    if foz["install"](card, ed) != final or foz["parent"](final, ed) != card:
        raise SystemExit(f"Montagem divergente em {ed}")
PYTHON
python3 tools/hoenn/gen1_4_downloads.py
```
