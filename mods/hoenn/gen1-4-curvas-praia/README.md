# Gen 1–4 · Curvas de areia no norte de nove ilhas

A espuma da água agora acompanha os três degraus de cada curva noroeste e nordeste nas ilhas Cave00 a Cave07 e Cave14. As outras nove já usavam as peças de canto. A entrada da Moon-Dream continua em Five Island, com areia atrás da montanha.

| Edição | SHA-256 do arquivo em roms/ nesta entrega |
| --- | --- |
| [Normal](../../../roms/Pokemon-Journey-Gen1-4-Normal.gba?raw=1) | `90b10dc5dec4d005ecf5e4bc2e92ea5e1eee2c65980094cebf9ae653ca1b8e39` |
| [Hard](../../../roms/Pokemon-Journey-Gen1-4-Hard.gba?raw=1) | `4f4f4a1af79825d09c214c1e579a54a464ba4ddb2f55fb5c8dc4d02356e92087` |

## Reproduzir a montagem

Use uma cópia da distribuição do #226, com os nomes dos arquivos mantidos. A pasta indicada por `BASE` deve conter as duas ROMs de entrada. Os [dois BPS](manifest.json) são específicos de cada edição. Quem baixar os jogos desta revisão já recebe a mudança.

```sh
set -eu
mod=mods/hoenn/gen1-4-curvas-praia
out=$(mktemp -d)
python3 "$mod/curvas.py" "$BASE" "$out"
cmp "$mod/manifest.json" "$out/manifest.json"
for ed in Normal Hard; do
    cmp "$mod/$ed.bps" "$out/$ed.bps"
    nome=Pokemon-Journey-Gen1-4-$ed.gba
    cmp "$out/$nome" "roms/$nome"
done
python3 tools/hoenn/gen1_4_downloads.py
python3 -m unittest discover -s tools/hoenn -p test_gen1_4_curvas.py -v
```

O [montador do player](../../../tools/hoenn/verify_gen1_4_atlas_campaign.py) aplica a mudança depois da progressão dos rivais. Verifica a origem, o BPS, o resultado e a igualdade byte a byte com a transformação de terreno. Cada edição muda 54 bytes. O teste independente recompõe o arquivo anterior com as 54 peças lisas e exige o hash do #226.

Os três blocos FRLG `0x3115`, `0x3125` e `0x3126` têm altura 3, colisão livre e o mesmo atributo de 32 bits `0x21`. A peça nova corresponde à única diagonal norte que toca a água. As inclinações ao sul usam outro atributo e ficam fora do ajuste. São preservados os scripts, os blocos de água, as saídas, a montanha e os bancos gráficos.

[Provas da IA 4](../../../Aqui/provas-gen1-4/ia4/curvas/README.md) · [Orientação de entrega do #225](../../../roms/README.md#entrega-de-cada-pr)
