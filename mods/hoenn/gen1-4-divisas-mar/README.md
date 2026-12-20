# Divisas de Surf e costa da Ilha 5 · Gen 1–4

**[Prova na Normal](provas/Normal.zip) · [Prova na Hard](provas/Hard.zip) · [Arquivos e SHA-256](manifest.json)**

A terceira imagem corresponde a **Five Isle Meadow**, em (0,35) no mapa 37.52. A margem oeste já impedia avançar. A água desenhada fora da grade escondia o limite entre os dois rochedos brancos.

O Porymap 6.3.1 atualizou os dois arquivos de borda da enseada, J650 (Five Isle Meadow) e J651 (Memorial Pillar). Ambos usam a borda de recife da Ilha 5. O filtro de mar aberto mostra pedras pequenas só junto à água acessível sem continuação. Os quatro rochedos da foto, o piso navegável e as conexões foram preservados.

## Divisas

Ao sair de uma área larga para um canal estreito, a câmera perdia as pontas da fileira horizontal. Vários canais têm o desenho das duas primeiras fotos. O percurso usado para reproduzir o caso foi de 91.99 (3,1) para 91.64 (16,27) e de volta.

| Vista | Antes | Agora |
| --- | --- | --- |
| Canal | `....#......#...` | `#####......####` |
| Área ao norte | `#####......####` | `#####......####` |
| Retorno ao canal | `....#......#...` | `#####......####` |

Cada ponto representa uma casa de água e cada `#` uma pedra. As seis casas do meio ficam abertas. [O cálculo](faixas.py) usa o deslocamento das conexões recíprocas, ignora o fundo do Atlas e descarta casas ocupadas por outros mapas. A tabela inclui 422 posições externas em 50 mapas. A chamada em `0x151786` só consulta a tabela para posições sem bloco na grade virtual. As demais seguem para a leitura da Rota 114 em `0x4F3B50`. Reserva de `0x479A00` até antes de `0x47A200`.

## Reprodução

[O teste de campo](provar.py) carrega um save do #315 na ROM nova, atravessa o canal nos dois sentidos e compara a fileira de pedras no mGBA. Na Ilha 5, verifica o limite oeste, o movimento pela água e o Continue na mesma posição. [O teste da montagem](../../../tools/hoenn/test_gen1_4_divisas_mar.py) confere também os pontos externos e os patches nos dois sentidos.

Use as ROMs e SHA256SUMS do [#315](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/pull/315) em BASE, uma pasta nova em OUT e a biblioteca de teste do mGBA em LIB. A montagem usa a cadeia GNU arm-none-eabi.
```sh
python3 tools/porymap/instalar.py
export PATH="$HOME/.local/bin:$PATH"
M=mods/hoenn/gen1-4-divisas-mar
python3 "$M/montar.py" "$BASE" "$OUT"
for ed in Normal Hard
do
  python3 "$M/provar.py" "$LIB" "$BASE" "$OUT/roms" "$OUT/provas" "$ed"
done
PYTHONPATH=tools/hoenn python3 -m unittest tools/hoenn/test_gen1_4_divisas_mar.py
python3 tools/porymap/migrar.py conferir
python3 tools/hoenn/gen1_4_downloads.py
```
