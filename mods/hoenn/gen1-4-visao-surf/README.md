# Nadadores das rotas 26 a 97

Depois da [realocação da mochila](../gen1-4-reserva-mochila/README.md), aplicar o BPS da mesma edição. O arquivo com sufixo `-volta` desfaz somente a edição dos nadadores. A base já contém a câmera de Lavender do #378 e o carregador de gráficos do #375. O [manifesto](manifest.json) registra as somas completas.

O [plano do Porymap](guardas.tsv) registra rota, mapa, ID de batalha, posição, direção e alcance finais e anteriores. N e S indicam norte e sul. O e L indicam oeste e leste. O instalador rejeita divergências nos eventos de origem. A montagem escreve apenas coordenadas, direção fixa e alcance nos registros existentes. Preserva a elevação, os times, as flags, os scripts e a malha física.

A busca de pontos nas ilhotas enumera sul antes de norte. O motor usa 7 para norte e 8 para sul. Somar 7 ao índice invertia os dois sentidos. O gerador agora usa a tabela nativa. A montagem da camada histórica pede o modo anterior explicitamente para manter os hashes intermediários. Esta camada corrige as ROMs em circulação, inclusive 28 nadadores verticais daquele lote.

Para reproduzir, coloque as duas ROMs do #379 em `base/` com os nomes de `roms/` e rode na raiz do projeto.

```sh
python3 mods/hoenn/gen1-4-reserva-mochila/montar.py base reserva
python3 mods/hoenn/gen1-4-visao-surf/montar.py reserva saida
PYTHONPATH=tools/hoenn python3 -m unittest tools/hoenn/test_gen1_4_visao_surf.py
python3 tools/porymap/migrar.py conferir
```

O teste percorre as saídas recíprocas com seus deslocamentos e calcula as distâncias a partir de cada lado. Uma casa está em algum caminho mínimo quando a soma das duas distâncias coincide com a menor distância entre saídas. A visão para no primeiro obstáculo. Para comprovar uma luta obrigatória, o teste retira a linha de visão e exige que as duas margens do canal percam a ligação. [Resultados e limites](../../../docs/design/visao-surf/README.md).
