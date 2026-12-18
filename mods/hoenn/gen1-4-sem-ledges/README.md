# Caminhos sem ledges na Gen 1–4

[Como montar](../gen1-4-sem-bases/README.md#montar-as-duas-etapas) · [Grade](grade.tsv) · [Hashes](manifest.json) · [Provas](../../../Aqui/ia5-camaras-e-treino/sem-bases/README.md)

A entrada é o par sem bases. Normal `f3eb25f7` e Hard `0f80dc79` incluem as duas etapas. Os arquivos de ida e volta são específicos de cada edição.

A varredura dos layouts em uso encontrou 2.072 posições com comportamento de salto em 80 grades. Em 77 delas, [oficina.py](oficina.py) aplica 2.134 mudanças pelo Porymap 6.3.1. São 1.961 posições antes marcadas para salto e 173 acabamentos, incluindo junções sem comportamento próprio, como as pontas das linhas de terra e a fileira de cima dos patamares de Meteor Falls. A tabela registra coordenadas a partir de zero e palavras de 16 bits em hexadecimal.

Outras 111 posições eram partes sólidas de paredes ou rochas de Rusturf Tunnel (J129), Mt. Moon (J519) e Mt. Ember (J690). Essas partes perdem o comportamento de salto e mantêm o desenho e a colisão da parede. A [montagem](montar.py) limpa 346 entradas de comportamento nos bancos ativos, incluindo variantes fora das grades. Os bancos Emerald usam dois bytes por atributo e os de FireRed usam quatro.

A Trainer Hill cria os andares em tempo de jogo. Foram trocadas 38 posições no primeiro andar do modo Normal e 91 no terceiro do Variety, com atualização dos bits de colisão. As cenas das Rotas 103 e 118 e de Viridian agora usam passos com o mesmo deslocamento. As falas das Rotas 1 e 112 e de Jagged Pass foram atualizadas.

Os caminhos que antes só permitiam a descida também permitem a volta a pé. Essa escolha pode mudar a ordem de exploração. As conexões, os números das portas e os saltos de animação alheios aos desníveis permanecem.
