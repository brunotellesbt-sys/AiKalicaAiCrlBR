# Gen 1–4 · Curvas de areia no norte de nove ilhas

A espuma da água agora acompanha os três degraus de cada curva noroeste e nordeste nas ilhas Cave00 a Cave07 e Cave14. As outras nove já usavam as peças de canto. A entrada da Moon-Dream continua em Five Island, com areia atrás da montanha.

| Edição | SHA-256 no #232 |
| --- | --- |
| [Normal](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/blob/4aca5b6637331ff7e07ef29be1fd74815b31f6ef/roms/Pokemon-Journey-Gen1-4-Normal.gba?raw=1) | `fe1a2fa3641aad8a27632594ff3a2e2fea229ef579995ac41dccecbe6289be32` |
| [Hard](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/blob/4aca5b6637331ff7e07ef29be1fd74815b31f6ef/roms/Pokemon-Journey-Gen1-4-Hard.gba?raw=1) | `0d06695c3bc52a4614373cc3bcd9c09432dc291cc2b6d25105efe45aa65480ef` |

## Reproduzir a montagem

Esta etapa fornece o par do #232 para os [golpes dos treinadores](../gen1-4-golpes-manuais/README.md). Defina `base232` conforme aquele guia para comparar com as ROMs da época.

Use uma cópia da distribuição do #228, com os nomes dos arquivos mantidos. A pasta indicada por `BASE` deve conter as duas ROMs de entrada. Os [dois BPS](manifest.json) são específicos de cada edição. Quem baixar os jogos desta revisão já recebe a mudança.

```sh
set -eu
mod=mods/hoenn/gen1-4-curvas-praia
out=$(mktemp -d)
python3 "$mod/curvas.py" "$BASE" "$out"
cmp "$mod/manifest.json" "$out/manifest.json"
for ed in Normal Hard; do
    cmp "$mod/$ed.bps" "$out/$ed.bps"
    nome=Pokemon-Journey-Gen1-4-$ed.gba
    cmp "$out/$nome" "$base232/$nome"
done
python3 tools/hoenn/gen1_4_downloads.py
python3 -m unittest discover -s tools/hoenn -p test_gen1_4_curvas.py -v
```

O [montador do player](../../../tools/hoenn/verify_gen1_4_atlas_campaign.py) aplica a mudança depois dos golpes iniciais do #228, que já incluem a progressão dos rivais. Verifica a origem, o BPS, o resultado e a igualdade byte a byte com a transformação de terreno. Cada edição muda 54 bytes. O teste independente recompõe o arquivo anterior com as 54 peças lisas e exige o hash do #228.

Os três blocos FRLG `0x3115`, `0x3125` e `0x3126` têm altura 3, colisão livre e o mesmo atributo de 32 bits `0x21`. A peça nova corresponde à única diagonal norte que toca a água. As inclinações ao sul usam outro atributo e ficam fora do ajuste. São preservados os scripts, os blocos de água, as saídas, a montanha e os bancos gráficos.

[Provas da IA 4](../../../Aqui/provas-gen1-4/ia4/curvas/README.md) · [Orientação de entrega do #225](../../../roms/README.md#entrega-de-cada-pr)
