# Gen 1–4 · Canal único

Aplicar depois de [surf-403](../gen1-4-surf-403/README.md). A [decisão específica do autor](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/403#issuecomment-8272109445) mantém o canal inferior. A montagem autentica o #404, recupera a geometria do #402 pelo BPS inverso e conserva integralmente J486, o acesso à Rota 6, a colisão do terminal e a atualização da câmera de Vermilion.

O Porymap 6.3.1 salva as [43 células dos recifes](grade.tsv) em J45 e J1546. J1583 volta a 8 × 8 e J1548 a 28 × 28 com as conexões, índices espaciais, GPS e Atlas das duas escalas recuperados. A reexportação compara o projeto com as duas ROMs. O [manifesto](manifest.json) lista os arquivos e as somas dos BPS de ida e volta.

O [Continue](retomar.s) aproveita a reserva anterior e mantém o código do cais. Em 94.62, conserva posições já válidas, desconta o deslocamento de 33 colunas na antiga ponta leste e leva quem ficou no trecho retirado para a coluna 6. Em 0.44, a recuperação da borda sul também alcança x=64–78. A rotina anterior trata as outras margens. A janela da câmera é renovada na curva e nas vizinhas. O formato de save permanece igual.

## Reprodução

Na raiz, com Python, Pillow, Porymap, binutils ARM e libmgba-dev, coloque as ROMs do #404, o SHA256SUMS correspondente e Journey-Gen1-4.zip juntos em uma pasta indicada por BASE. Use pastas diferentes para a montagem e as provas. A prova usa o par atual de roms/ como destino.

```sh
python3 tools/porymap/instalar.py
export PATH="$HOME/.local/bin:$PATH"
mod=mods/hoenn/gen1-4-canal-unico
python3 "$mod/montar.py" "$BASE" /tmp/montagem-canal
python3 tools/porymap/migrar.py conferir
python3 tools/stability/decisoes.py
cc -O2 -shared -fPIC tools/rom_hacks/mgba_bridge.c -lmgba -o /tmp/mgba.so
for ed in Normal Hard; do
  python3 "$mod/provar.py" /tmp/mgba.so "$BASE" /tmp/provas-canal "$ed"
done
```

[Normal](Normal.zip) · [Hard](Hard.zip) · [Comparação visual](../../../docs/design/canal-unico/README.md)
