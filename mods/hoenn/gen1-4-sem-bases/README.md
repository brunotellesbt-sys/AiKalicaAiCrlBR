# Atlas e retirada de bases secretas

[Provas](../../../Aqui/ia5-camaras-e-treino/sem-bases/README.md) · [Manifesto](manifest.json) · [Grade do Porymap](grade.tsv) · [Etapa seguinte](../gen1-4-sem-ledges/README.md)

A entrada é o par do #289, com Pallet e a abertura do #288. Esta etapa gera Normal `18d40bdc` e Hard `ed15a52d`. Para jogar, use o [par final](../../../roms/README.md).

## Memória do mapa

O atlas alocava 2.072 bytes de estado e mais 12.576 para o zoom. Faltava um bloco contíguo na segunda solicitação. A [rotina Thumb](atlas.s) em `0x4E6F50` ocupa no máximo 176 bytes. Os dois buffers ficam depois de `.ewram.sbss` (fim em `0x0203BEE8`) e fora de `gHeap`.

| Buffer | Início | Fim exclusivo |
|---|---|---|
| Estado do mapa | `0x0203BF00` | `0x0203C718` |
| Zoom | `0x0203C800` | `0x0203F920` |

As chamadas em `0x17B1C8` e `0x17AD4C` limpam essas áreas no uso. A saída em `0x17ACE2` e `0x17ACEC` deixa de devolvê-las ao alocador. Preservar as reservas ao recompilar a campanha. A demanda máxima do atlas por memória dinâmica cai 14.648 bytes. A capacidade total da RAM e os 32 MiB de cada arquivo GBA continuam iguais.

## Conteúdo retirado

Nas Rotas 110, 111, 113 a 116, 118 a 121, 123, 125 e 127, saem 75 eventos de entrada. O Porymap 6.3.1 troca as 48 rochas marcadas por superfícies locais, respeitando o topo e a base da encosta. As duas metades de sete árvores e os centros de 13 moitas conservam a folhagem fechada. As variantes abertas recebem arte de terreno intacto. Nenhuma dessas entradas ganha passagem.

Os 24 interiores J197 a J220 saem do projeto, com seus mapas, objetos, eventos e sete conjuntos gráficos. As posições 25.0 a 25.23 no cartucho passam a apontar para um destino seguro. Os demais 37 números ficam onde estavam, inclusive 25.40, o caminhão da abertura. A rotina de Continue trata o interior desativado com um retorno a Petalburg (13,9). A estrutura do save mantém o espaço antigo sem uso no jogo.

[Conteúdo](conteudo.py) retira o catálogo de 120 decorações, gráficos, descrições e acessos por PC, lojas, prêmios, comandos de campo e TV. Os antigos vendedores passam a dar orientações. O PC conserva itens, correio e saída. A oficina conserva as cinco flautas. Pedidos pendentes de cadeira e mesa dão Blue Flute. O prêmio da última sala da Trick House passa a ser Rare Candy. Secret Power continua disponível em batalha.

## Montar as duas etapas

Execute na raiz, com Python 3.11+, Pillow e as ferramentas `arm-none-eabi-as` e `arm-none-eabi-objcopy`. Use uma pasta de saída nova.

```sh
python3 tools/porymap/instalar.py
export PATH="$HOME/.local/bin:$PATH"
tmp=$(mktemp -d)
mkdir "$tmp/pallet"
for nome in Pokemon-Journey-Gen1-4-Normal.gba Pokemon-Journey-Gen1-4-Hard.gba SHA256SUMS
do
    git show "f4fe2bbb7917cfea4dde5b5ec96684c18a87d694:roms/$nome" > "$tmp/pallet/$nome"
done
python3 mods/hoenn/gen1-4-sem-bases/montar.py "$tmp/pallet" "$tmp/bases"
python3 mods/hoenn/gen1-4-sem-ledges/montar.py "$tmp/bases/roms" "$tmp/final"
python3 tools/porymap/migrar.py --roms "$tmp/final/roms" --zip "$tmp/final/Porymap/Journey-Gen1-4.zip" conferir
```

A montagem incremental usa os patches BPS de cada edição em ordem. Os arquivos com sufixo `-volta` desfazem uma etapa. A rotina confere os hashes da entrada, do patch e da saída.
