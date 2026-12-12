# A pista de Eren e os nomes das cavernas · Gen 1–4

Depois do resgate de Sootopolis, o porto e o guarda do navio ainda mandavam procurar Eren em Fiery Path. A [mudança do #177](../gen1-4-fiery-victory/README.md) levou a câmara de Jirachi para Victory Road, em Hoenn. A cena de Eren está nessa câmara. Os títulos de entrada das duas cavernas também continuavam invertidos.

A mensagem compartilhada agora indica **a passagem lateral no primeiro andar da Victory Road de Hoenn**. A faixa de entrada desse andar mostra WISHSTAR CHAMBER. Fiery Path mostra MAGMA HEART e dá acesso a Heatran.

| O que aparece no mGBA | Normal | Hard |
| --- | --- | --- |
| Guarda do navio | [Antes](provas/normal-antes.png) · [Agora](provas/normal-guarda.png) | [Antes](provas/hard-antes.png) · [Agora](provas/hard-guarda.png) |
| Porto de Sootopolis | [Pista](provas/normal-porto.png) | [Pista](provas/hard-porto.png) |
| Victory Road 1F | [Antes](provas/normal-road-antes.png) · [Agora](provas/normal-road.png) | [Antes](provas/hard-road-antes.png) · [Agora](provas/hard-road.png) |
| Fiery Path | [Antes](provas/normal-fiery-antes.png) · [Agora](provas/normal-fiery.png) | [Antes](provas/hard-fiery-antes.png) · [Agora](provas/hard-fiery.png) |
| Cena e volta à Victory Road após Continue | [Eren](provas/normal-eren.png) · [Saída](provas/normal-retorno.png) | [Eren](provas/hard-eren.png) · [Saída](provas/hard-retorno.png) |
| Salão Galactic após Continue | [Normal](provas/normal-galactic.png) | [Hard](provas/hard-galactic.png) |

## Para integrar

Escolha **uma linha** pelo hash da ROM de entrada. As duas bases têm as portas e os pontos de captura do #177.

| Base da mesma edição | Patches desta correção | Hashes e testes |
| --- | --- | --- |
| Variante campanha do [#183](../gen1-4-rival-team-fix/README.md) | [Normal](Normal.bps) · [Hard](Hard.bps) | [Manifesto](validation.json) · [mGBA](provas/mgba.json.gz) · [Saves](provas/partidas.zip) |
| Interiores do [#184](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/blob/8074c422cb7f080407c81fd77ab36715f2c70f45/mods/hoenn/gen1-4-fiery-victory/interiores.md) com a AREA do [#185](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/blob/2dc0ba6d047326d36e47893c247526c1e671e7ac/mods/hoenn/gen1-4-lavender-habitats/validation.json), saída `184-interiores` | [Normal](interiores-area/Normal.bps) · [Hard](interiores-area/Hard.bps) | [Manifesto](interiores-area/validation.json) · [mGBA](interiores-area/provas/mgba.json.gz) · [Saves](interiores-area/provas/partidas.zip) |

O download do #161 e a variante `rivais` do #183 ainda usam a disposição anterior das câmaras. A IA 1 precisa integrar a correção à próxima edição pública e conferir a migração de Lavender do #180.

O gerador confere o SHA-256, as quatro conexões de ida e volta, as referências dos dois diálogos e os dois pontos do mapa. Na composição autenticada, a pista ocupa 105 dos 119 bytes em `0x3F1A7B`. A troca dos endereços dos títulos em `0x9E7FE0` e `0x9E7A94` preserva coordenadas, áreas da Pokédex, interiores, gatilhos e saves.

Para uma nova compilação da Gen 1–4 com as câmaras trocadas, atualizar em conjunto o texto `JourneyTitanStory_HarborText` e os nomes dos pontos `VictoryRoad_1F` e `FieryPath`. O arquivo comum da história e os dados usados em outras gerações continuam como estavam. Aplique cada BPS uma vez, só sobre a base com o hash esperado.

## O que o teste cobriu nas duas edições

1. Com 22 insígnias e os oito encontros dos viajantes, o guarda ainda indicou [o resgate de Sootopolis](provas/resgate.png). Usamos a bateria de Red do [teste da 17ª à 22ª](../../../Aqui/ia6-kanto/progressao-17-22/README.md).
2. Em cópias dos [saves da IA 2](../../../Aqui/provas-ia2-gen1-4/resgate-e-titas/), o teste do porto retomou a etapa 3 do resgate e viu a transição para 4. Na etapa 4 o guarda também exibiu [a nova pista](provas/pista.png). Com os mesmos comandos antes e depois do reparo, as posições e os estados registrados na conversa e nas duas travessias coincidiram.
3. A partir da [passagem em (38, 3)](provas/entrada.png), o jogador entrou em [Wishstar](provas/wishstar.png), andou até Eren e falou com ele. Com seis insígnias de Hoenn, a história avançou de 0 para 1 em `0x409B`. A captura de Jirachi continuou desmarcada em `0x1B2B`. Após SAVE e Continue, o jogador saiu para o mesmo andar e o guarda passou a indicar [Titan Cave](provas/titas.png). O teste de captura com sete e oito insígnias regionais pertence ao #177.
4. Outra bateria já tinha o capítulo dos Titãs concluído e a qualificatória vencida. Depois da cura no Centro Pokémon, o jogador derrotou os três Pokémon do guarda 1588, entrou no salão Galactic e retomou ali após SAVE e Continue.

Usamos mGBA com fast-forward e texto FAST. Os testes posicionaram a partida junto às passagens, ao guarda, à enfermeira e no porto. O acionamento das portas, a caminhada dentro da câmara, a conversa, a luta e o SAVE usaram controles do jogo. As etapas são testes separados. Esta rodada não percorreu a Victory Road inteira nem repetiu o capítulo dos Titãs.

Repetimos esses testes na composição com #184 e #185. Na Normal e na Hard, a correção também funcionou com o novo Continue dos interiores e os ajustes da AREA de Lavender. [Guarda Normal](interiores-area/provas/normal-guarda.png) · [Saída Normal](interiores-area/provas/normal-saida.png) · [Fiery Path Normal](interiores-area/provas/normal-fiery.png) · [Guarda Hard](interiores-area/provas/hard-guarda.png) · [Saída Hard](interiores-area/provas/hard-saida.png) · [Fiery Path Hard](interiores-area/provas/hard-fiery.png)

## Reproduzir e conferir

A partir da raiz e com as duas ROMs de campanha do #183 em um diretório separado, use uma pasta de saída nova para as candidatas. Os arquivos seguem o padrão `Pokemon-Journey-Gen1-4-Normal.gba` e `Pokemon-Journey-Gen1-4-Hard.gba`.

```sh
python3 -B tools/hoenn/build_gen1_4_wishstar_clue.py \
  --campaign /caminho/campanha-183 --out /caminho/patches \
  --candidate-roms /caminho/candidatas
python3 -B mods/hoenn/gen1-4-wishstar-clue/conferir.py --campaign /caminho/campanha-183
```

Para a segunda linha, substitua `--campaign /caminho/campanha-183` por `--interiors-area /caminho/saida-184-interiores` nos dois comandos e use diretórios de saída separados. O verificador aceita os dois diretórios de entrada na mesma execução.

Sem argumentos, o [verificador](conferir.py) confere os registros, os saves e os hashes dos patches. Com as ROMs de entrada, também reaplica os BPS e verifica que cada edição mudou apenas dentro das três regiões previstas. As capturas permitem ler os diálogos e nomes. [Controles e estados](provas/mgba.json.gz) · [Baterias](provas/partidas.zip)
