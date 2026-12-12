# Birth Island e Rusturf · Gen 1–4 Normal e Hard

Em 12/12/2026 a IA 4 reproduziu a captura dupla no #188. O teste anterior do #185 cobria a ilha de Hoenn. A ilha de Kanto usa outro script e permitia capturar novamente depois de Rusturf. O pedido do autor foi “Resolva. Prefiro no local do evento. Continue”.

## Mapas

Os panoramas abaixo usam os blocos, as paletas e as câmeras do mGBA. A única mudança de piso é a escada em (31, 15) no túnel. A câmara antiga fica sem encontro e conserva a abertura de saída em (16, 2). Não há alteração das divisas nem das rotas marítimas.

| Local | Campanha #188 | Candidata |
| --- | --- | --- |
| Rusturf 24.4 | [Escada](../../Aqui/provas-gen1-4/ia4/deoxys/mapas/rusturf-188.png) | [Piso contínuo](../../Aqui/provas-gen1-4/ia4/deoxys/mapas/rusturf.png) |
| Câmara 98.32 | [Encontro antigo](../../Aqui/provas-gen1-4/ia4/deoxys/mapas/camara-188.png) | [Saída mantida](../../Aqui/provas-gen1-4/ia4/deoxys/mapas/camara.png) |
| Centro Espacial 14.9 | Cientista 2 no térreo | [Posição original](../../Aqui/provas-gen1-4/ia4/deoxys/mapas/mossdeep.png) |
| Birth Island | As duas versões conservam o enigma | [Hoenn 26.58](../../Aqui/provas-gen1-4/ia4/deoxys/mapas/hoenn.png) e [Kanto 36.56](../../Aqui/provas-gen1-4/ia4/deoxys/mapas/kanto.png) |

## Compatibilidade

- O quarto destino de Rusturf serve à chegada de saves da câmara. A escada foi substituída por piso caminhável também na visão que o save restaura. As três saídas anteriores e os scripts de história permanecem no lugar.
- O Continue pode restaurar um objeto da câmara que já não existe na tabela da ROM. A rotina local remove o objeto residual e preserva a ausência de captura quando a partida ainda estava diante dele. A proteção antiga em `0x3E9D9D` também perdeu a batalha.
- As duas ilhas verificam a captura ao entrar e ao interagir com o triângulo. Contam a Pokédex e as marcações de Rusturf, Hoenn e Kanto. A segunda verificação cobre uma partida antiga salva diante do triângulo. Em Kanto, a entrada reinicia também os dois contadores usados pela rotina comum. A AREA da espécie 386 usa o ponto de Birth Island já cadastrado no mapa.
- A conversa em Mossdeep preserva a cena da Magma e o diálogo anterior ao fim da Galactic. O pulso tem pergunta, resposta sonora e entrega do AuroraTicket. A permissão de embarque só é concedida com a posse do item. A viagem usa a balsa original. A cena visual sobre o mar descrita no [roteiro](../../Aqui/roteiros-gen1-4/eventos-originais.md) continua fora deste reparo.

O [gerador](../../mods/hoenn/gen1-4-birth-island/birth_island.py) usa o intervalo reservado entre `0x4E9900` e `0x4E9F80` (fim exclusivo), antes da rotina de Continue do #184. [Resultados, saves e limites dos testes](../../Aqui/provas-gen1-4/ia4/deoxys/README.md).
