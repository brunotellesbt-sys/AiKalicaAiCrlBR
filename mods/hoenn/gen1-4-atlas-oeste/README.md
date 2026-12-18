# Atlas da costa oeste · Gen 1–4

[Mapa geral extraído da ROM](mapa.png) · [Provas de campo](../../../Aqui/alerta-visual-234/ia1/atlas-oeste/README.md) · [Projeto do Porymap](../../../Porymap/README.md) · [Hashes](manifest.json)

O mapa geral mede 224 × 112. O PNG amplia cada pixel cinco vezes, sem interpolação. O nível 2× do jogo tem seu próprio fundo de 448 × 224. Os dois fundos, a posição e a arte são os mesmos na Normal e na Hard.

## Como ler o Atlas

- Vermelho indica cidades e centros insulares. Azul vivo indica vilas. Os 34 símbolos têm lados retos e preenchimento sólido. A largura e a altura vêm dos layouts, com limites locais para manter as enseadas e as cavernas visíveis. Em Sevii, as marcas têm de 2 × 2 a 3 × 3.
- A moldura branca com centro azul identifica os portos de Lavender, Cerulean e Petalburg Coast. O desenho de Lavender é copiado diretamente nas duas escalas.
- O traço azul de Surf ao norte de Fallarbor ocupa a linha 65. Só as colunas 21 a 23 recebem outra fileira, na linha 66. A ligação oeste a Meteor Falls fica na linha 77. O acesso jogável a Moon-Dream continua disponível.
- A estrada da Rota 104 une Rustboro e Petalburg por terra. A água segue a linha 94, passa pelo porto e pela enseada, e retorna ao canal na linha 101. As pedras no mar deixam espaço para entrar, virar e voltar.

## Implementação

[terreno.py](terreno.py) usa o Porymap 6.3.1 sem janela. Para cada um dos 14 mapas, altera blocos e dimensões pela API do editor, confirma a edição e relê cada célula para produzir [grades/](grades/). A ligação horizontal passa por 94.2, 95.85, 93.60, 95.91 e 93.93. A saída sul usa 94.28, 94.73 e 94.79. Os dois poços de Dive mantêm a água profunda.

[montar.py](montar.py) aplica as grades, as conexões de ida e volta e os índices usados pela câmera. [desenho.py](desenho.py) lê as duas telas de origem e protege a boca e a borda das cavernas. Os limites locais também definem o centro usado pelo jogador. [oeste.c](oeste.c) e [entrada.s](entrada.s) ajustam a projeção em estradas, mar e portos. Preservam as chamadas da foz para os demais trechos. No Continue, ajustam o jogador e o objeto salvo nos canais alterados e invalidam a cópia antiga da vista. O trecho reservado vai de `0x46E000` a `0x46E8BF`, inclusive.

## Reproduzir

Use Bash na raiz, Python 3.11 ou superior, Pillow, Porymap 6.3.1, binutils e GCC 12.2.1 para arm-none-eabi. O par de origem inclui o guia das 24 insígnias e o porto de Celadon (#282). A montagem preserva o canal em L até Vermilion e encadeia as rotinas de posição e de Continue do porto. Para apenas aplicar ou desfazer os BPS, as funções `install` e `parent` verificam o hash de entrada, do patch e da saída.

```bash
set -e
tmp=$(mktemp -d)
p=mods/hoenn/gen1-4-atlas-oeste
mkdir "$tmp/base"
for f in roms/Pokemon-Journey-Gen1-4-*.gba roms/SHA256SUMS; do
    git show "d81ac1f2:$f" > "$tmp/base/$(basename "$f")"
done
python3 tools/porymap/instalar.py
export PATH="$HOME/.local/bin:$PATH"
python3 tools/porymap/migrar.py --roms "$tmp/base" exportar "$tmp/projeto"
python3 "$p/terreno.py" "$tmp/projeto" "$tmp/grades"
diff -r "$p/grades" "$tmp/grades"
python3 "$p/montar.py" "$tmp/base" "$tmp/nova"
for f in "$tmp/nova/"*.gba; do cmp "$f" "roms/$(basename "$f")"; done
python3 tools/porymap/migrar.py conferir
python3 tools/hoenn/gen1_4_downloads.py
python3 -m unittest discover -s tools/hoenn -p test_gen1_4_atlas_oeste.py -v
```

A montagem acumulada usa o [registro de versões](../../../tools/hoenn/gen1_4_downloads.py). O player recebe o PNG da mesma camada com o hash do manifesto. Mantenha as provas históricas ligadas às versões em que foram gravadas.
