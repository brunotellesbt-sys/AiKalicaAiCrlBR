# Porto de Celadon e canal de Surf

[Imagens e testes no mGBA](../../../Aqui/ia5-camaras-e-treino/porto-celadon/README.md) · [Projeto Porymap](../../../Porymap/README.md) · [Manifesto e intervalos gravados](manifest.json)

A montagem parte do guia de insígnias do #276 presente na base 4a6628c3. Os BPS de ida e volta verificam o SHA-256 da entrada, do patch e da saída. O player aplica esta etapa após o guia e compara o resultado com os dois downloads Gen 1–4.

| Edição | Entrada | Saída |
| --- | --- | --- |
| Normal | 78a573e4 | 7962403f42144aa7bc77c663b6468f6229e6bfb2dd67684de9bb365778b3ece9 |
| Hard | 0e728a35 | b300d425ecb5d03cbdd3a0b1c523bb9806d9e2105dd12cb34bf7babeeeae6f64 |

## Dados ativos

- O grupo 96 mantém as entradas 0 a 8. O canal 96.9 usa o novo layout J1836 de 52 × 70. A origem é (32, 40) em relação a Celadon. A conexão leste encontra Vermilion na linha 40 do canal. Não há warp na travessia marítima.
- O terminal 96.10 compartilha o piso J870 com o de Pallet. Tem objetos e saídas próprios. A fachada usa as seis linhas do terminal da Rota 12. O banco privativo combina as peças do farol e da casa sem substituir os bancos das cidades. As praias usam os cantos e as faces do banco primário de Kanto.
- A antiga cópia da tabela de layouts recebe a nova grade. Os metatiles ficam na cópia desativada da tabela do Atlas, após a grade da foz. A montagem compara os bytes com as tabelas ativas antes de usar esses intervalos. O leitor de versão foi deslocado para acomodar os dois novos pontos do Atlas.
- O marcador acompanha as duas pernas do L. Fora do canal o desvio retorna ao código da foz. O Continue atualiza o entorno das duas margens e sincroniza as duas cópias do jogador se um novo recife ocupar a posição salva.

## Reprodução

Use Python 3, Pillow, Porymap 6.3.1, binutils para ARM e arm-none-eabi-gcc 14.2.1. Execute na raiz com uma pasta temporária vazia. O par anterior precisa conter o arquivo SHA256SUMS da mesma revisão.

```bash
set -e
tmp=$(mktemp -d)
pack=mods/hoenn/gen1-4-porto-celadon
proof=Aqui/ia5-camaras-e-treino/porto-celadon
mkdir "$tmp/base"
for file in Pokemon-Journey-Gen1-4-{Normal,Hard}.gba SHA256SUMS
do
    git show "4a6628c3:roms/$file" > "$tmp/base/$file"
done
python3 "$pack/montar.py" "$tmp/base" "$tmp/par"
for ed in Normal Hard
do
    cmp "$tmp/par/Pokemon-Journey-Gen1-4-$ed.gba" "roms/Pokemon-Journey-Gen1-4-$ed.gba"
done
python3 tools/porymap/migrar.py conferir
python3 -m unittest discover -s tools/porymap -v
python3 -m unittest discover -s tools/hoenn -p test_gen1_4_porto_celadon.py -v
```

O montador acrescenta a estrutura e os eventos antes de abrir a campanha completa no editor. A API do Porymap confere a palavra antiga e devolve cada bloco gravado. O arquivo edicao.json.gz registra x, y, valor anterior e valor novo por layout. Para o novo canal a base inicial é água, com uma amostra que define o tamanho do banco.

Para repetir as provas, use a biblioteca de teste do mGBA com suporte a exportação de bateria em `LIB`. O segundo argumento de mapas.py é a exportação final do projeto.

```bash
python3 tools/porymap/migrar.py --roms "$tmp/base" exportar "$tmp/antes"
python3 tools/porymap/migrar.py exportar "$tmp/depois"
for ed in Normal Hard
do
    python3 "$proof/jogar.py" "$LIB" "$ed" "$tmp/provas"
    python3 "$proof/antigos.py" "$LIB" "$ed" "$tmp/base" "$tmp/provas"
done
python3 "$proof/mapas.py" "$tmp/antes" "$tmp/depois" "$tmp/imagens" "$tmp/provas"
```
