# Good Rod no início da campanha Gen 1–4

Na candidata Normal e Hard, o pai pode entregar a Good Rod assim que o jogador recebe o inicial. Em Littleroot, Norman entrega a vara no ginásio de Petalburg durante a visita do tutorial de Wally. Nas outras aberturas, a entrega fica com os nove pais já presentes e com um pai em visita nas 21 casas restantes, incluindo Pallet. Os atores novos usam sprites familiares da região. [Tabela das 31 residências](../../../Aqui/ia6-kanto/aberturas-e-portos/residencias-good-rod.tsv) · [IDs e coordenadas da candidata](validation.json)

A entrega consulta a bolsa, o PC e as flags históricas dos pescadores de Fuchsia e da Rota 118. As duas flags são gravadas quando o pai entrega a vara. Se a bolsa estiver cheia, ele guarda o presente para outra conversa. A checagem usa a flag de posse do primeiro Pokémon do binário Gen 1–4. Os mapas mantêm o chão, as saídas e os eventos anteriores.

## Reprodução

Use os GBAs públicos da campanha com os SHA-256 de entrada do manifesto e aplique o BPS da edição correspondente. O script recompõe os dois patches, confere a reaplicação byte a byte e pode gravar as candidatas para o emulador.

```sh
python3 tools/hoenn/build_gen1_4_good_rod.py \
  --base /caminho/dos/gbas-publicos \
  --out /caminho/dos/patches \
  --candidate-roms /caminho/das/candidatas
```

Os patches partem dos dois hashes do Atlas com a campanha do #161. A integração é a etapa em que a IA 1 deve conferir a composição com os outros lotes e testar novamente os arquivos entregues pelo Pages. [Base e hashes públicos](../gen1-4-atlas-campaign/README.md) · [Gerador](../../../tools/hoenn/build_gen1_4_good_rod.py)

## Provas no mGBA

| Caso | Normal | Hard |
| --- | --- | --- |
| Conversa com o pai em cada casa | 30 de 30 | 30 de 30 |
| Abertura de Littleroot até Wally, Norman e o cais de Petalburg | 1 vara, 0 insígnias | 1 vara, 0 insígnias |
| Caminho até a casa de Pallet, SAVE pelo menu e Continue | 1 vara após nova conversa | 1 vara após nova conversa |
| Partida anterior à atualização com 23 insígnias | Norman entregou a vara ao revisitar o ginásio | Norman entregou a vara ao revisitar o ginásio |
| Antes do inicial, bolsa cheia, espaço liberado, vara na bolsa e vara no PC | 5 de 5 | 5 de 5 |
| Fuchsia e Rota 118 com entrega registrada pelo outro pescador | 2 de 2 | 2 de 2 |
| Pesca da margem com 0 insígnias | Chinchou em Petalburg | Wailmer em Vermilion |

Os testes usaram texto FAST e fast-forward. Na matriz das casas, os saves foram posicionados junto ao ator para testar cada conversa. As partidas de Littleroot usaram atributos preparados e suprimiram encontros selvagens para repetir o percurso, incluindo o rival da Rota 103 e a cena de Wally. Os testes de bolsa cheia e espaço livre usaram duas cópias com 96 e 95 espaços ocupados. A pesca partiu do SAVE obtido pelo menu em Pallet, com o personagem colocado na margem e a vara registrada no SELECT. A ação de pescar e a transição à batalha foram executadas pelos controles. [Hashes e 82 registros](provas/execucoes.json.gz)

| Captura | Normal | Hard |
| --- | --- | --- |
| Entrega em Pallet | [Imagem](provas/normal-pallet.png) | [Imagem](provas/hard-pallet.png) |
| Entrega de Norman no save antigo | [Imagem](provas/normal-norman.png) | [Imagem](provas/hard-norman.png) |
| Batalha de pesca | [Imagem](provas/normal-pesca.png) | [Imagem](provas/hard-pesca.png) |

O lote comprova a Good Rod nas candidatas. O circuito do terceiro rival, as travas dos ginásios e os reencontros após 19, 20 e 21 insígnias permanecem pendentes na frente de roteiro.
