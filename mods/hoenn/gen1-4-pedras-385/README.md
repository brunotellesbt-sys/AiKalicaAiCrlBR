# Eevee e Feebas na Gen 1–4

Camada do #396 sobre [duplas-galactic](../gen1-4-duplas-galactic/README.md), preservando o #397. Leafeon só com Leaf Stone, Glaceon só com Ice Stone. Espeon de dia e Umbreon à noite a partir de 160 de amizade ao subir de nível. Feebas evolui ao subir para o nível 30 ou superior segurando Prism Scale. A beleza não interfere.

O [montador](montar.py) compacta as entradas existentes nas tabelas das espécies 133 e 349 e preenche as posições livres com o terminador da tabela. Mantém os ponteiros de condições e os demais métodos. A mudança fica restrita a quatro entradas da primeira tabela e duas da segunda. O formato dos saves permanece igual.

## Reproduzir

Use uma pasta com as duas ROMs do #387, antes desta camada, e uma pasta de saída vazia. As somas de entrada, saída e dos patches de ida e volta ficam no [manifesto](manifest.json).

```sh
python3 mods/hoenn/gen1-4-pedras-385/montar.py /caminho/duplas-galactic /caminho/saida
python3 -BS tools/hoenn/test_gen1_4_pedras_385.py -v
python3 -BS tools/hoenn/test_gen1_4_condicoes_385.py -v
python3 tools/hoenn/gen1_4_downloads.py
python3 tools/hoenn/gen1_4_stability.py
```

[Guia do jogador](../../../docs/design/locais-385/README.md) · [Provas no mGBA](../../../Aqui/evolucoes-a-385/README.md)
