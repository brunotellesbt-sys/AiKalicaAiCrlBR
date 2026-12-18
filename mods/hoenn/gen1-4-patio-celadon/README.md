# Pátio e rochas de Celadon

[Antes e depois no mGBA](../../../Aqui/ia5-camaras-e-treino/patio-celadon/README.md) · [Projeto do Porymap](../../../Porymap/README.md) · [ROMs](../../../roms/README.md) · [SHA-256 dos dois pares e dos patches](manifest.json)

A etapa vem logo depois de [gen1-4-margens](../gen1-4-margens/README.md). Use a Normal `cb4dae97` e a Hard `77a44a3f` do #284, mantidas pelo #285. Os arquivos `Normal.bps` e `Hard.bps` levam ao par deste ajuste. Os arquivos com sufixo `-volta` recuperam o par anterior da mesma edição.

## Grade do Porymap 6.3.1

As coordenadas começam em zero. Os valores incluem colisão e altura em hexadecimal.

| Mapa | Colunas | Linha | Antes | Depois, da esquerda para a direita |
|---|---|---|---|---|
| CeladonCity_Frlg, J487 | 44–48 | 32 | 3166 × 5 | 3176 319D 316E 319E 3176 |
| JourneyCeladonChannel, J1836 | 13 e 15 | 1 | 316E em ambas | 3195 e 3196 |
| J1836, oeste e leste | 6–7 e 30–31 | 12 | 35D6 em cada célula | 36A2 36A3 em cada lado |
| J1836, oeste e leste | 6–7 e 30–31 | 13 | 351D em cada célula | 36A4 36A5 em cada lado |

O canal recebe quatro metatiles locais. Sobre o piso de cada linha, a montagem coloca os quatro quadrantes da rocha do farol, vindos de 1CB, 1CC, 1D3 e 1D4. A areia mantém a borda com a grama na primeira linha e a espuma no limite do mar na segunda. Permanecem a colisão anterior e a altura 3.

Os atributos dos 34 blocos antigos e dos quatro novos ficam em `0x9E8640..0x9E86D7`, após a paleta. A montagem verifica a cópia do GPS como no #282. As conexões, o código de Continue, os eventos, os gráficos primários e as paletas permanecem iguais.

## Reproduzir a partir de 1134b300

Na raiz, com as dependências do [editor](../../../tools/porymap/README.md), use uma pasta de saída nova.

```sh
python3 tools/porymap/instalar.py
export PATH="$HOME/.local/bin:$PATH"
tmp=$(mktemp -d)
git archive 1134b300 roms/SHA256SUMS 'roms/Pokemon-Journey-Gen1-4-*.gba' | tar -x -C "$tmp"
python3 mods/hoenn/gen1-4-patio-celadon/montar.py "$tmp/roms" "$tmp/saida"
python3 tools/porymap/migrar.py --roms "$tmp/saida/roms" --zip "$tmp/saida/Porymap/Journey-Gen1-4.zip" conferir
python3 -m unittest discover -s tools/hoenn -p 'test_gen1_4_patio_celadon.py' -v
```

O exportador mede o banco pelo maior bloco em uso. A oficina prepara esse índice em uma cópia temporária e restaura a grade anterior antes de abrir o editor. O Porymap confere os valores antigos e lê as 15 alterações. A montagem exige igualdade entre o projeto editado e a reexportação de ambas as ROMs. Só mudam as duas grades e os dois arquivos binários do banco secundário do canal.
