# Prisão Galactic e S.S. Tidal nas Gen 1–4

Os dois BPS são candidatos para Normal e Hard. A entrada é o GBA da edição após o [patch da qualificatória do PR #134](../frontier-qualifier-access/README.md). A responsabilidade pela integração na pilha do player e pela publicação continua com a IA 1. [Hashes das ROMs de entrada e saída](builds.json) · [Checksums](SHA256SUMS)

## Prisão Galactic

As peças decorativas da prisão usavam a paleta 15. O carregador de cenário copia os slots 0–12 e a prisão tinha o slot 12 vazio. O patch leva a paleta e as referências dos metatiles das peças para o slot 12, no tileset exclusivo do salão. Dimensões, mapa de blocos, camadas e atores são os mesmos. [Terreno completo antes do final](provas/galactic-map-before.png) · [Terreno completo depois do final](provas/galactic-map-after.png)

A rotina de abertura rodava em `MAP_SCRIPT_ON_TRANSITION`, antes da reconstrução do mapa ativo numa entrada. No Continue, a janela gravada do mapa restaurava apenas a faixa em torno da posição salva. Agora a rotina roda em `MAP_SCRIPT_ON_LOAD`, depois da construção do mapa e da restauração dessa janela. Giratina continua acionando a abertura imediata na cena final. Mantive no `ON_TRANSITION` as ações sobre os personagens.

Nas duas candidatas, venci o guarda e entrei pelo compartimento da Room 6. Repeti os quatro confrontos finais a partir do save com 19 recrutas vencidos, com atributos regulares, e gravei um novo save pelo menu. O mGBA registrou colisão `[3, 3, 3]` nos centros antes do final e `[0, 0, 0]` depois, tanto com o save antigo da ROM original quanto com o save novo. Percorri as três celas a pé, saí para a Room 6, voltei pelo guarda e caminhei novamente até o centro oeste. [Entrada](provas/hard-galactic-entrada.png) · [Cela oeste](provas/hard-galactic-cela-oeste.png) · [Cela central](provas/hard-galactic-cela-central.png) · [Cela leste](provas/hard-galactic-cela-leste.png) · [Continue Normal](provas/normal-galactic-save-novo.png)

## Travessias do S.S. Tidal

A camada `port-orientation-finish` colocou um diálogo genérico nos atendentes do S.S. Tidal. Em Lilycove, o capitão encaminhava o serviço local a uma fala de marinheiro. O patch restaura os scripts de embarque dos atendentes em `(8,10)` e orienta o jogador a procurá-los na opção de serviço local do capitão de Lilycove. A rede mundial e os objetos dos navios conservam seus scripts e posições. Os atendentes continuam pedindo título de Hoenn e S.S. Ticket.

Parti de cópias dos saves de campeão com bilhete e cheguei a Lilycove com um teletransporte de Continue. Pelos controles, mostrei o bilhete, embarquei, falei com Scott, descansei na cabine e desembarquei em Slateport. Gravei no porto e reabri a bateria. Depois voltei a Lilycove pelo S.S. Tidal. Numa segunda viagem a partir desse mesmo checkpoint, fui de Slateport à Battle Frontier e retornei a Lilycove pelo serviço local do cais da Frontier. Nenhum desses percursos após o embarque precisou de teletransporte preparado. Nas duas edições, o bilhete e o encontro com Scott persistiram. [Scott](provas/normal-tidal-scott.png) · [Anúncio de chegada](provas/normal-tidal-anuncio-slateport.png) · [Continue em Slateport](provas/hard-tidal-slateport-continue.png) · [Retorno a Lilycove](provas/hard-tidal-lilycove-retorno.png) · [Chegada à Frontier](provas/hard-tidal-frontier-chegada.png)

Os dois portos recusaram antes do título e aos campeões sem bilhete. Entre as duas edições, os quatro testes da rede mundial em Dewford mantiveram a recusa com 17 insígnias e levaram ao cais da Frontier com 18 e a qualificatória pendente. [Controles e posições no mGBA](provas/comparacao.json)

## Aplicação na fonte

Em `prepare_galactic_prison.py`, use a paleta 12 para as peças novas e registre `JourneyGalacticCellState` num `MAP_SCRIPT_ON_LOAD` do `JourneyGalacticHall`. Mantenha a chamada na cena da vitória sobre Giratina. Na integração em fonte, a etapa de carregamento pode só atualizar a grade, com o redesenho imediato no caminho da vitória.

Para Slateport e Lilycove, reponha os scripts `*_EventScript_FerryAttendant` nos atendentes originais. Em `LavenderNetwork_Service10_…`, faça `LOCAL SERVICES` indicar o atendente ao lado do navio. Preserve os testes de campeão, bilhete e Scott já presentes nos scripts nativos. O gerador abaixo reproduz apenas a alteração binária nas duas entradas autenticadas.

```sh
python tools/hoenn/prepare_gen1_4_postgame_repairs.py \
  --base-dir /caminho/para/as-duas-roms-com-o-patch-da-qualificatoria \
  --output /caminho/para/os-dois-patches \
  --rom-dir /caminho/para/as-duas-roms-candidatas
```
