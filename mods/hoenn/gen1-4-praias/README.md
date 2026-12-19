# Praias de Surf e terminal de Cerulean

**[Provas em campo](../../../Aqui/alerta-visual-234/ia1/praias/README.md)** · [Grade antes e depois](grade.tsv) · [Próxima etapa e guia de encontros](../gen1-4-encontros/README.md)

Em 79 mapas, 1.400 células de areia passaram a usar curvas, lados e cantos animados conforme a posição do mar. A edição usa os gráficos e atributos dos próprios bancos de Kanto e Hoenn. Os limites de água, as colisões, as elevações e as entradas de cavernas continuam no lugar. Em 37.44, mais quatro células corrigem o apoio da casa do barqueiro e isolam o casco do navio. O objeto 14 desceu uma casa para liberar a passagem.

O Continue do #284 chama a nova rotina em `0x46F400` antes do retorno ao Atlas. A tabela a partir de `0x46F800` inclui células visíveis em mapas vizinhos. O limite da reserva é `0x472000`, exclusivo. Em Cerulean, a retomada atualiza o navio e acolhe em (65,13) quem salvou na antiga célula isolada (66,13).

## Montagem a partir do #290

Use Python 3, [Porymap 6.3.1](../../../tools/porymap/README.md) e a ferramenta de compilação ARM GNU para GBA. A grade usa coordenadas decimais e valores de bloco hexadecimais de 16 bits. O script abre cada mapa no editor, lê as células de volta e conserva os dados específicos do Journey. O montador recusa uma base divergente e confere o projeto pela reexportação das duas ROMs.

```sh
tmp=$(mktemp -d)
mkdir "$tmp/base"
p=mods/hoenn/gen1-4-praias
for file in Pokemon-Journey-Gen1-4-Normal.gba Pokemon-Journey-Gen1-4-Hard.gba SHA256SUMS; do
    git show "a86f5037961d3f8b7c0a5e659fcbd6283144a68a:roms/$file" > "$tmp/base/$file"
done
python3 tools/porymap/instalar.py
python3 "$p/oficina.py" "$tmp/base" "$tmp/projeto"
python3 "$p/montar.py" "$tmp/base" "$tmp/projeto" "$tmp/praias"
```

O [manifesto](manifest.json) identifica o par intermediário. Continue com a [montagem dos encontros](../gen1-4-encontros/TECNICO.md) para obter o par publicado.
