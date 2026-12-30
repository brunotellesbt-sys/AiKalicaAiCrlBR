# Surf em Hoenn após o #373

[Mapa e fotos](../../../docs/design/apoio-surf-b/README.md) · [Percursos](../../../Aqui/apoio-surf-b/LEITURA.md) · [SHA-256 e bases](manifest.json)

Esta é a camada publicada de Gen 1–4. A [montagem da Coast04 sobre #371](../gen1-4-coast04/README.md) reproduz o primeiro ensaio e fornece a projeção norte. A entrega parte diretamente do quarto golpe de #373. Aplique apenas o BPS desta pasta sobre essa base.

| Grade | Alteração |
|---|---|
| [J9](J9.json) | 14 casas de Surf em Ever Grande. Coluna 39 de y=56 a 68 e pé da encosta em (38,70). |
| [J1525](J1525.json) | 48 casas na altura 1. As seis da coluna leste já estavam corretas. |
| [J7](J7.json) e [J43](J43.json) | A câmera de Coast10 via a metade superior de uma rocha que só terminava na Rota 127. As duas faces agora terminam em seus próprios mapas. Cinco blocos em cada mapa, x=73 a 77, sem mudar colisão ou altura. |

O Porymap 6.3.1 grava os blocos pela API. A migração integra as quatro grades e preserva eventos, ligações e arquivos de borda. O leitor do #360 completa as vistas de Sea412, 312, 313, 331, 332, 334, 447 e 448. O recorte da Rota 132 usa o banco primário comum. O índice de 45 câmeras após #369 passa a 53 com sentinela nula. A montagem desloca as estampas íntegras antes de estender o índice, confere as referências e exige espaços livres. O teste resolve todos os padrões antigos e compara as 45 vistas.

## Reprodução

Na raiz, use a base do PR #373, com os dois arquivos GBA, SHA256SUMS e o ZIP do mesmo commit. O exemplo gera a saída em pasta temporária e compara os bytes.

```sh
set -eu
t=$(mktemp -d)
base=d88fa028254ce3acb3b26ba6632681766bbe2ea4
mkdir "$t/base"
for f in Pokemon-Journey-Gen1-4-Normal.gba Pokemon-Journey-Gen1-4-Hard.gba SHA256SUMS; do
    git show "$base:roms/$f" > "$t/base/$f"
done
git show "$base:Porymap/Journey-Gen1-4.zip" > "$t/base.zip"
unzip -q "$t/base.zip" -d "$t/projeto"
p=mods/hoenn/gen1-4-curvas-surf
python3 mods/hoenn/gen1-4-coast04/editar_altura.py "$t/projeto"
python3 "$p/pontas.py" "$t/projeto"
python3 tools/porymap/migrar.py --roms "$t/base" --zip "$t/base.zip" montar "$t/projeto" "$t/migracao"
python3 "$p/montar.py" "$t/base" "$t/migracao" "$t/final"
for ed in Normal Hard; do
    cmp "$t/final/Pokemon-Journey-Gen1-4-$ed.gba" "roms/Pokemon-Journey-Gen1-4-$ed.gba"
done
python3 tools/porymap/migrar.py conferir
python3 tools/hoenn/gen1_4_downloads.py
PYTHONPATH=tools/hoenn python3 -m unittest test_gen1_4_coast04 test_gen1_4_orla14 test_gen1_4_quarto_golpe
```
