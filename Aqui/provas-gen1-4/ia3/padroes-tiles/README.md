# Como reconhecer um defeito de terreno antes de montar a ROM

[Baixe os oito relatórios](relatorios.zip), extraia o ZIP e abra os arquivos HTML no navegador. Cada relatório já contém a grade, os dois hashes de ROM e os alertas daquele recorte. Selecione um alerta, aumente o zoom e clique nas casas marcadas para comparar o metatile, suas oito peças, a altura e a colisão. Funciona sem servidor. [Comandos da ferramenta](../../../../tools/porymap/README.md#revisar-tiles).

## Por que a água parecia livre

Na [Ilha 2](../../../../mods/hoenn/gen1-4-surf-ilha2/README.md), a borda visível tinha o mesmo desenho antes e depois. Para reproduzir o problema, abra `ilha2-314.html` e selecione (14,14). O bloco era `1530`. Em `ilha2-corrigida.html` passou a `1130`. A comparação por arte sozinha deixaria passar o defeito. O [exemplo registrado](curva-ilha2.json) inclui a colisão das duas casas da curva.

![Grade da margem antes de liberar o desembarque](ilha2.png)

## Reclamações usadas na triagem

As comparações abaixo usam dados arquivados de Normal e Hard. O grupo e o número do mapa são decimais. Os cantos dos recortes são inclusivos. Contamos casas por regra. Duas regras podem sinalizar a mesma casa.

| Relatório | Recorte | O que a ferramenta encontrou |
|---|---|---|
| rota97-307 | 96.12 (10,54)–(40,79) | 19 casas de mar bloqueado entre recifes, 4 de mancha na areia e 10 de copa sobre fundo de grama. As 10 também acionam o teste de tronco. |
| rota97-308 | Mesmo trecho | 8 casas de copa sobre água sem margem, motivo do #310. |
| rota97-310 | Mesmo trecho | 16 casas com salto da copa para a próxima fileira de árvores, motivo do #311. |
| rota97-313 | Mesmo trecho | Nenhum desses alertas. |
| cais-313 | 37.5 (18,35)–(28,39) | O piso do cais termina em (23,37) antes do limite. |
| cais-314 | Mesmo trecho | A continuação do piso resolve o alerta. |
| ilha2-314 | 37.13 (10,5)–(18,16) | 11 casas de margem bloqueadas, incluindo 8 da faixa declarada e 2 do exemplo. |
| ilha2-corrigida | Mesmo trecho no ZIP e nas ROMs | Zero alertas nas mesmas verificações. |

![Detalhe das copas que motivaram o PR 310](copas.png)

O histórico #234 orientou as regras de rocha, divisa, grama e altura. Os casos #289, #299 e #303 orientaram a leitura de tablado, parede de recifes, espuma e grama alta. O #308 também motivou a conferência da base do farol e de pedras que deixam o jogador passar. Os casos #312 e #313 mostraram a necessidade de declarar as faixas que precisam ficar livres. Uma abertura intencional no recife pode ser exatamente a passagem da rota.

Os oito relatórios foram abertos no Chromium em tamanhos de computador e celular. A ferramenta só lê a grade e os bancos. Uma marca na divisa requer inspeção do mapa vizinho. O relatório sozinho não prova a câmera, as animações ou a travessia. Nesta entrega o percurso no mGBA ficou restrito à Ilha 2, com o mapa-múndi aberto pelo menu.
