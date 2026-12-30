# Câmera do estaleiro da Rota 12

Aplicar após `gen1-4-passagem-segura` (#375, par mantido pelo #377). [Galeria](../../../docs/design/apoio-a-cameras-376/README.md) · [Provas](../../../Aqui/apoio-a-cameras-376/README.md) · [Hashes e patches](manifest.json)

J1121 (0,0), J1833 (7,56) e J503 (22,46) representam a mesma origem da vista. Os três mapas e J1123 usam os mesmos bancos. O montador lê o desenho de J503 e projeta somente as partes diferentes da água comum no fundo fora da grade. São 54 casas na câmera do canal e 16 na da praia. A coluna de recifes em x=0, y=0–5 fica intacta. A rotina de campo do #375, as colisões, as conexões e os mapas do Porymap continuam iguais.

## Índice para a próxima montagem

- Diretório em `0x46E960` com 55 entradas. As duas novas começam em `0x46EB08` e `0x46EB10`. A sentinela de quatro bytes fica em `0x46EB18`.
- Dois padrões antigos realocados para `[0x46F768,0x46F778)` com referências corrigidas. O próximo padrão começa logo após a sentinela. Ao estender a tabela, mover os padrões atingidos e comparar as 55 vistas resolvidas.
- Faixas de J1121 em `[0x479260,0x4792CC)` e J1833 em `[0x4792CC,0x4792FC)`. A reserva de Seven em `[0x47A2A0,0x47A400)` continua livre para a IA A.

## Reproduzir na raiz

```sh
set -eu
out=$(mktemp -d)
mkdir "$out/base"
for ed in Normal Hard; do
    f=Pokemon-Journey-Gen1-4-$ed.gba
    git show 646b9463e45008cd0a22d3da6abccdc7fd153ccf:roms/$f > "$out/base/$f"
done
python3 mods/hoenn/gen1-4-cameras-376/montar.py "$out/base" "$out/final"
for file in "$out/final"/*.bps "$out/final"/manifest.json; do
    cmp "$file" "mods/hoenn/gen1-4-cameras-376/$(basename "$file")"
done
```

Os BPS de ida e volta são validados durante a montagem. A auditoria lê esta camada pela cadeia de `gen1_4_downloads.py` mesmo depois da entrada de novas camadas.
