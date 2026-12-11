# Travas do terceiro rival · Gen 1–4

Os duelos de Vermilion, Slateport, One Island e Lavender Port liberam os próximos desafios de ginásio nas duas edições. Cada porto conta uma vez. As vitórias podem ser obtidas na ordem que o jogador escolher.

| Insígnia total a disputar | Vitórias exigidas |
| ---: | ---: |
| 7ª | 1 |
| 11ª | 2 |
| 15ª | 3 |
| 18ª em diante | 4 |

A trava cobre 23 portas e a escada do laboratório do Oak. O aviso informa quantas vitórias faltam e indica um porto pendente no serviço WORLD PORTS. A trava regional tem prioridade. A cena de introdução de Wally continua acessível em Petalburg, e a conversa com Norman aplica a trava quando ele oferece o desafio. A checagem do líder cobre saves que já estavam dentro de um ginásio. Uma insígnia conquistada continua valendo para a revisita ao ginásio correspondente. Um save antigo sem o registro do #174 começa com zero vitórias no circuito.

## Montagem

Use o patch da edição e da base, conforme os hashes do manifesto. Para combinar o reparo de Four Island, use a candidata do #174 com o #175 aplicado e o BPS em `four-island/`. A comparação byte a byte confirmou que a saída é a mesma nas duas ordens de composição. [Manifesto e patches](validation.json) · [Reparo de Four Island](../gen1-4-four-island/README.md)

```sh
python3 tools/hoenn/build_gen1_4_third_rival_gates.py \
  --base /caminho/das/candidatas-gen1-4 \
  --toolchain /caminho/das/ferramentas-arm \
  --out /caminho/dos/patches \
  --candidate-roms /caminho/da-saida
```

O gerador autentica a entrada, confere o destino das 24 entradas de ginásio e valida os bytes dos três pontos de integração. O código e os avisos ocupam o espaço livre a partir de `0x4EB000`. A geração também reaplica cada BPS e confere os bytes de saída. [Candidatas do #174](../gen1-4-third-rival/README.md)

## Provas no mGBA

Os 36 casos da matriz exercitam os quatro limites em Slateport, a escada do Oak e a contagem de vitórias pendentes. Os 10 testes dentro do ginásio cobrem Norman, Lt. Surge, Viridian, Slateport e Oak nas duas edições. A candidata com Four Island confirmou a entrada para a cena de Wally, a recusa após essa etapa, a revisita ao ginásio já vencido e uma segunda tentativa de descer a escada do Oak.

Em Vermilion, a porta recusou o desafio com seis insígnias. O mGBA abriu a batalha do cais pelos controles e o jogo registrou a vitória. Depois de SAVE e Continue, a mesma bateria entrou no ginásio. Os testes posicionaram o jogador no cais e na porta usando a bateria da partida. Usaram texto FAST, fast-forward, seis insígnias preparadas e atributos de batalha aumentados para acelerar a prova. [Registros e controles](provas/mGBA.json.gz) · [Pista em Vermilion](provas/normal-vermilion-pista.png) · [Porta liberada](provas/normal-vermilion-liberado.png) · [Recusa em Slateport](provas/hard-slateport-17-pendente.png) · [Escada do Oak](provas/normal-oak-liberado.png)

Na composição com o #175, as duas aberturas preparadas completaram os quatro duelos com zero insígnias em cada edição. Foram 16 vitórias, 12 viagens de balsa e quatro retomadas no Continue após a segunda vitória.

A homologação do capítulo ainda precisa de duas progressões completas de ginásios, desde as aberturas de Kanto e Hoenn, com equipes de campanha. Os reencontros após 19, 20 e 21 insígnias são a próxima etapa do roteiro da IA 6. [Roteiro](../../../Aqui/roteiros-gen1-4/README.md#rivais-após-a-19ª-20ª-e-21ª-insígnias)
