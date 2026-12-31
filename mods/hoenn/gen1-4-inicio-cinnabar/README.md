# Cinnabar como origem de Kanto

Aplique esta camada sobre [area-385](../gen1-4-area-385/README.md). A [galeria](../../../docs/design/inicio-cinnabar/README.md) traz o teste de partida nova e os hashes. Os 32 índices de família anteriores mantêm a ordem. A última linha da grade contém Cinnabar e Back. O índice local 10 só é convertido na origem 33 em Kanto. A confirmação de Circuit usa o nome curto, como a lista.

O caminhão chega a 37.8. A família usa a casa 96.53, com porta em (14,4). Para essa origem, o mecanismo da família carrega o cabeçalho 96.110 e usa 96.111 como quarto. A sala conserva o controle da revanche de Blaine e a moradora. Os demais inícios mantêm a casa anterior. A cura inicial aponta para o Centro de Cinnabar, entrada 31.

Os dois cabeçalhos reutilizam as plantas de Viridian. A tabela de famílias cabe no fim da reserva de Circuit. Os dados da casa ocupam o espaço da tabela anterior. Os ponteiros novos ficam nas duas posições seguintes do grupo 96. Não há alocação nova de RAM nem alteração de formato do save.

## Reconstrução

Na raiz, use os dois arquivos produzidos por area-385 em uma pasta chamada `$base` e uma pasta de saída vazia. O exportador usa o par final, incluindo os dois eventos de interior no projeto.

```sh
python3 mods/hoenn/gen1-4-inicio-cinnabar/montar.py "$base" "$out"
PYTHONPATH=tools/porymap python3 - "$out" <<'PY'
import migrar, sys
from pathlib import Path
root = Path(sys.argv[1])
maps = root / "editor"
migrar.export(maps, {ed: (root / migrar.filename(ed)).read_bytes() for ed in migrar.EDITS})
migrar.pack(maps, root / "Journey-Gen1-4.zip")
PY
cmp "$out/Journey-Gen1-4.zip" Porymap/Journey-Gen1-4.zip
python3 tools/porymap/migrar.py conferir
```
