# Correções das fotos em Kanto e Hoenn

[ROMs Normal e Hard](../../../roms/README.md) · [Porymap](../../../Porymap/README.md) · [Montagem](../../../mods/hoenn/gen1-4-margens/README.md) · [Coordenadas](../../../mods/hoenn/gen1-4-margens/grade.tsv) · [Percursos, capturas e registros das duas edições](provas.zip)

O recife fecha a fresta na foz da Rota 114 e o braço sem saída da Rota 115. Para chegar à praia da pequena gruta, contorne pelo sul. A passagem entre a foz e o mar segue aberta. Em Rustboro, o recife impede que o jogador atravesse a divisa e comece a andar sobre a água.

**Como retomar uma partida antiga.** Guarde uma cópia do save. Salve pelo menu do jogo, troque pela ROM da mesma dificuldade e escolha **Continue**. Quem estava em uma área que ficou isolada volta a uma posição segura. Em Rustboro é a terra firme em (19,5). A gravação instantânea do emulador guarda em memória a versão antiga do mapa.

## Comparação no mGBA

As imagens da esquerda são do #283 em `b4556e6f`. As da direita mostram a mesma bateria retomada na edição corrigida. Na foz, o jogo recoloca o jogador acima da barreira nova.

| Trecho | Antes | Depois |
| --- | --- | --- |
| Foz, Normal | ![Fresta após a última pedra](foz-antes.png) | ![Pedra na última casa](foz.png) |
| Rota 115, Hard | ![Areia recortada junto à gruta](gruta-antes.png) | ![Contorno da praia e limite norte](gruta.png) |
| Divisa de Rustboro, Hard | ![Água com altura de chão](limite-antes.png) | ![Recife na divisa](limite.png) |
| Ilhotas, Normal | ![Nadador na areia](nadador-antes.png) | ![Nadador na água e praias com contorno](nadador.png) |
| Pallet ao norte, Normal | ![Copas cortadas](copas-antes.png) | ![Árvores inteiras](copas.png) |
| Pallet no cais, Hard | ![Copas e colisões no gramado](cais-antes.png) | ![Passagem ao lado do terminal](cais.png) |
| Cerulean, Hard | ![Desnível sobre o caminho](cerulean-antes.png) | ![Caminho livre ao lado do ginásio](cerulean.png) |
| Lavender Port, Normal | ![Areia entre tábuas](porto-antes.png) | ![Tablado contínuo](porto.png) |

## Localização das 28 fotos

As coordenadas começam em zero. A posição do jogador identifica o entorno, inclusive quando o obstáculo fica a uma casa. A revisão cobre 345 células físicas e um nadador. As 106 entradas adicionais da tabela ficam fora das grades locais e atualizam a vista salva dos vizinhos.

| Fotos | Mapa e layout | Intervenção e verificação |
| --- | --- | --- |
| 1, 3–5, 12 | Foz 96.7, J1834 | 37 células. Recife em (34,26), fim da passagem isolada ao sul, água contínua junto à parede, correção do recorte entre o rochedo e a margem. Travessia livre em (62,9). |
| 2, 6–7 | Rota 115, 0.30, J31 | 43 células. A quina avistada do canal 96.8 pertence ao noroeste desta rota. Praia com recuo gradual e espuma até a gruta. Fileira de pedras de (0,29) a (6,29), com a aproximação pelo sul preservada. |
| 8–10 | Rota 114 e Fallarbor | A rota com os treinadores serviu de referência. Mantida a [correção anterior de Fallarbor](../../provas-ia2-gen1-4/fallarbor-234/README.md). Caminhos livres de (19,21) a (19,19) e de (3,23) a (0,23), com retorno. |
| 13–14, 17 | Rustboro 0.3, J4 | 147 células. A água da área isolada usava altura 3. Agora usa 1. Pedras na primeira linha entre x=2 e 9. Árvore completa na antiga saída entre as árvores perto da Devon. |
| 16 | JourneyAtlasScene048, 93.9, J1426 | 44 células. Arredondadas as praias, corrigidos cantos e reposicionado o nadador 4 de (27,17) na areia para (28,18) na água, com altura 1. Mantido o alcance de visão. |
| 18–21, 24 | Pallet 37.0, J481 | 30 células. Copas ao norte, gramado a leste do terminal e duas fileiras perto das flores. Ida e volta pela ponte em (18,25), pelo corredor junto às flores e pela passagem lateral. A fala do morador foi preservada. |
| 22 | Lavender Port 76.17, J853 | 41 células de madeira na frente do terminal. O duelo do rival, o NPC e as condições de história permanecem iguais. |
| 25 | Cerulean 37.3, J484 | Três casas de caminho no lugar do desnível em x=35 a 37, y=20. Passagem testada para norte e sul. |
| 26–27 | Celadon e Vermilion | Preservada a [ligação do #282](../../ia5-camaras-e-treino/porto-celadon/README.md). O recife lateral detém Surf em (1,8) de Vermilion. O braço da praia a oeste continua acessível. |
| 11, 15, 23, 28 | Atlas | Referências de localização. Sem redesenho dos marcadores. |

## Verificação e reprodução

Em cada edição, o [ensaio de campo](campo.py) prepara a posição na ROM anterior, salva pelo menu, reinicia com a nova ROM, anda, volta, salva e retoma outra vez. São 14 casos com gravação por edição. A preparação usa teleporte de teste e texto rápido. Em Rustboro adianta duas variáveis apenas na bateria de teste para evitar a cena automática da Devon. Os passos usam entradas do emulador. Nenhum save pessoal foi usado.

Os 16 trajetos adicionais incluem quatro divisas de ida e volta com Surf ativo. Os arquivos `trajetos.json` usam `!` para a próxima tentativa bloqueada. O ensaio do porto sai de (46,36) em Celadon e retorna ao mesmo ponto. Inclui a casa, três viagens de balsa com retorno, as quatro batalhas, a praia, os dois níveis do Atlas e cinco retomadas. O ZIP guarda PNGs e registros JSON separados por edição e por etapa. Não inclui baterias.

Com as ROMs do #283 em `$tmp/base`, como na [montagem](../../../mods/hoenn/gen1-4-margens/README.md), e a biblioteca de desenvolvimento do mGBA 0.10.5 instalada, execute na raiz do repositório.

```sh
qa=Aqui/ia6-kanto/margens
cc -shared -fPIC -O2 Aqui/provas-ia2-gen1-4/rodada-144/bridge_campo.c -lmgba -o "$tmp/ponte.so"
for ed in Normal Hard; do
    python3 "$qa/campo.py" "$tmp/ponte.so" "$tmp/$ed/campo" "$ed" "$tmp/base" roms
    python3 "$qa/campo.py" "$tmp/ponte.so" "$tmp/$ed/trajetos" "$ed" "$tmp/base" roms trajetos
    IA5_ROMS="$PWD/roms" python3 Aqui/ia5-camaras-e-treino/porto-celadon/jogar.py "$tmp/ponte.so" "$ed" "$tmp/canal"
done
```

## Resultado da montagem

A IA 5 refez o lote no Porymap 6.3.1 após integrar o Atlas do oeste do #283. As capturas desta página e os registros do mGBA correspondem à Normal `cb4dae97` e à Hard `77a44a3f`. O ensaio do canal usa uma bateria preparada com 24 insígnias, repelente e reforço temporário da equipe nas batalhas. As edições distribuídas não contêm esses recursos de teste.

As duas ROMs abriram no player local e coincidem byte a byte com os arquivos de `roms/`. Passaram 100 testes da Gen 1–4 e 14 do Porymap. O conferidor leu 11.688 arquivos, 2.052 mapas, 1.761 layouts e 10.623 eventos. O ZIP do projeto tem SHA-256 `4b51c618d9e2b7f3587f80b2b205828dd6f83b9a5764e6522e835a80c132522d`. A [lista de hashes das ROMs](../../../roms/SHA256SUMS) identifica as duas edições. Cada edição tem 124 capturas no arquivo de provas.
