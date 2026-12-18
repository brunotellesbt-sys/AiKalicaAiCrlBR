# Margens da Gen 1–4

[Antes e depois no mGBA](../../../Aqui/ia6-kanto/margens/README.md) · [Projeto do Porymap](../../../Porymap/README.md) · [Manifesto](manifest.json) · [Células](grade.tsv)

A entrada é o par do porto de Celadon com a balsa no commit `acc0d6b2` do #282. Os arquivos BPS de ida e volta são específicos de cada edição. A montagem do player chama `install` após `gen1-4-porto-celadon`. As provas anteriores recuperam o par do porto com `parent`. As duas operações conferem origem, patch e resultado.

## Reprodução a partir dos mapas

Usar Python 3.11+, Pillow e GNU Arm Embedded 12.2.1. Na raiz do repositório, com o commit do #282 disponível, execute em uma pasta temporária nova.

```sh
set -eu
tmp=$(mktemp -d)
pack=mods/hoenn/gen1-4-margens
base=acc0d6b26bdf6c4341744133cf1a1b90de275768
mkdir "$tmp/base"
for ed in Normal Hard; do
    file="Pokemon-Journey-Gen1-4-$ed.gba"
    git show "$base:roms/$file" > "$tmp/base/$file"
done
python3 "$pack/montar.py" "$tmp/base" Porymap/Journey-Gen1-4.zip "$tmp/par"
for ed in Normal Hard; do
    file="Pokemon-Journey-Gen1-4-$ed.gba"
    cmp "roms/$file" "$tmp/par/roms/$file"
done
python3 tools/porymap/migrar.py conferir
python3 tools/hoenn/gen1_4_downloads.py
python3 -B -m unittest discover -s tools/hoenn -p 'test_gen1_4_margens.py'
```

Para reproduzir também a edição no [Porymap 6.3.1](../../../tools/porymap/README.md), continue com as mesmas variáveis. O script abre os sete mapas, verifica o valor original, aplica `map.setBlock` e lê de volta cada valor do editor. Depois grava a grade e reposiciona o nadador local 4 no JSON do projeto. A exportação compara o resultado nas duas edições.

```sh
git show "$base:Porymap/Journey-Gen1-4.zip" > "$tmp/base.zip"
unzip -q "$tmp/base.zip" -d "$tmp/editor"
python3 "$pack/oficina.py" "$tmp/editor"
python3 tools/porymap/migrar.py montar "$tmp/editor" "$tmp/edicao"
cmp "$tmp/edicao/Porymap/Journey-Gen1-4.zip" Porymap/Journey-Gen1-4.zip
```

## Continue e espaço reservado

As 345 células internas de `grade.tsv` mudam o terreno. As outras 106 representam as mesmas bordas vistas nas janelas de mapas vizinhos. Só entram no Continue. A rotina compara cada valor antigo antes de substituí-lo, para conservar alterações de eventos. Quando a posição antiga se tornou inacessível, ajusta o jogador e invalida a janela salva para que o jogo leia o terreno novo. O nadador só muda de posição se ainda estiver na coordenada anterior da ilha.

| Região da ROM, fim exclusivo | Uso |
| --- | --- |
| `0x151292…0x151296` | Chamada da nova rotina, que prossegue na do porto em `0x4E6C00` |
| `0x4EF900…0x4F0000` | Entrada Thumb e atualização do Continue |
| `0x4E7920…0x4E8000` | Tabela do grupo 0 |
| `0x4ECA40…0x4ED000` | Tabela dos demais grupos |

A montagem recusa um destino anterior diferente, tabelas maiores que a reserva ou bytes ocupados onde gravaria código ou dados. Não muda o formato do save. Para jogar, guarde uma cópia da bateria, salve pelo menu e use **Continue**. Um estado instantâneo do emulador pode restaurar o terreno antigo.
