# Ponte de Vermilion · Gen 1–4

[Galeria e provas de campo](../../../docs/design/ponte-vermilion/README.md) · [Grade](grade.tsv) · [Hashes](manifest.json)

Partir do par de `gen1-4-fuchsia-seafoam` (#408) e do ZIP do Porymap dessa mesma revisão. A pasta BASE deve conter os dois arquivos GBA, SHA256SUMS e Journey-Gen1-4.zip. Usar uma pasta de saída nova. O editor do projeto é o Porymap 6.3.1.

```sh
python3 mods/hoenn/gen1-4-ponte-vermilion/montar.py BASE SAIDA
python3 mods/hoenn/gen1-4-ponte-vermilion/provar.py /tmp/mgba.so BASE PROVAS
```

O primeiro comando compara o projeto com as duas ROMs, restaura no editor os blocos do trecho sul de J486 e confere a exportação. A montagem também recupera as duas instruções da rotina do #308 em `0x51ED88`. O Continue verifica a altura do jogador ao sul dos faróis antes de recolocar um nadador na linha 32, mesmo quando a posição antiga virou piso da ponte. O segundo comando usa as ROMs instaladas em `roms/` como destino dos saves da base. Os patches de ida e volta de cada edição exigem os hashes declarados.
