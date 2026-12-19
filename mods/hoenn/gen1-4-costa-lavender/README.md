# Recifes de Lavender e da Rota 12

[Percursos no mGBA](../../../Aqui/ia6-kanto/costa-lavender/README.md) · [Projeto do Porymap](../../../Porymap/README.md) · [Hashes e patches](manifest.json)

Aplicar após [Atlas e Petalburg Coast](../gen1-4-atlas-petalburg/README.md). No par do #297, a Normal passa de `caf547ce` para `2c428062` e a Hard de `9c46c5d1` para `230042a4`. Os arquivos BPS de ida e volta pertencem à edição indicada. As ROMs entregues já incluem a etapa.

## Terreno, câmera e gravações

- **J853, 76.17**. No Porymap 6.3.1, a coluna 63 de y=0 a 34 muda de `0x1643` para `0x152B`. As 35 casas continuam bloqueadas na mesma elevação. O recife fica em x=62 e vira em (63,35) para proteger a aproximação pelo sul. O ajuste de Continue acrescenta as 35 substituições à tabela de portos em `0x464600` sem mover o personagem.
- **Câmera**. O desvio em `0x15178A` chama [recife.s](recife.s) somente quando a grade está indefinida. Reservar de `0x50C200` até antes de `0x50C400`. A rotina desenha mar atrás do limite e acompanha as curvas dos canais. As células de conexão já carregadas têm prioridade. A Rota 114 conserva a chamada anterior e os demais casos seguem para a rotina de Celadon.
- **Rota 12**. A borda sul de Coast 23 coincidia na câmera com a primeira linha navegável do estaleiro. A entrada visual em `0x1FE37A4` comparava o ID de pedra com a linha sobreposta. O filtro dessa entrada agora usa um valor fora dos dez bits de ID. A Rota 12 mostra a água da grade real e a própria Coast 23 conserva as pedras.

## Reprodução a partir de um diretório temporário

Na raiz do repositório, com Python, Pillow e GNU Arm Embedded Binutils, execute o trecho abaixo. O editor lê e confirma cada bloco. A montagem reexporta os mapas, compara J853, gera os BPS e aplica os dois sentidos antes de entregar o par.

```sh
set -eu
tmp=$(mktemp -d)
mkdir "$tmp/base"
base=bcbf32ebfb7cbbecdf004af40a20972fce8587ca
git show "$base:roms/SHA256SUMS" > "$tmp/base/SHA256SUMS"
for ed in Normal Hard; do
    f="Pokemon-Journey-Gen1-4-$ed.gba"
    git show "$base:roms/$f" > "$tmp/base/$f"
done
python3 tools/porymap/instalar.py
python3 mods/hoenn/gen1-4-costa-lavender/montar.py "$tmp/base" "$tmp/novo"
for ed in Normal Hard; do
    f="Pokemon-Journey-Gen1-4-$ed.gba"
    cmp "$tmp/novo/roms/$f" "roms/$f"
done
python3 tools/porymap/migrar.py conferir
python3 tools/hoenn/gen1_4_downloads.py
```
