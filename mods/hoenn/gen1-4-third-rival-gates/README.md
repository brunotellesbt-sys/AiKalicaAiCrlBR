# Travas do terceiro rival · Gen 1–4

Os duelos de Vermilion, Slateport, One Island e Lavender Port liberam os próximos desafios de ginásio nas duas edições. Cada porto conta uma vez. As vitórias podem ser obtidas na ordem que o jogador escolher.

| Insígnia total a disputar | Vitórias exigidas |
| ---: | ---: |
| 7ª | 1 |
| 11ª | 2 |
| 15ª | 3 |
| 18ª em diante | 4 |

A trava cobre 23 portas e a escada do laboratório do Oak. O aviso informa quantas vitórias faltam e indica um porto pendente no serviço WORLD PORTS. A trava regional tem prioridade. A cena de introdução de Wally continua acessível em Petalburg, e a conversa com Norman aplica a trava quando ele oferece o desafio. A checagem do líder cobre saves que já estavam dentro de um ginásio. Uma insígnia conquistada continua valendo para a revisita ao ginásio correspondente. A trava consulta o registro de vitórias no SaveBlock2. O Continue da base #178 migra vitórias dos saves do #174 e preserva etapas válidas de Porygon.

## Montagem

Aplique o BPS da edição à candidata de campanha do #178. Essa base reúne a correção do contador de duelos, a costa de Lavender e o reparo de Four Island. [Manifesto e hashes](validation.json) · [Base de campanha #178](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/pull/178)

```sh
python3 tools/hoenn/build_gen1_4_third_rival_gates.py \
  --base /caminho/das/candidatas-gen1-4 \
  --toolchain /caminho/das/ferramentas-arm \
  --out /caminho/dos/patches \
  --candidate-roms /caminho/da-saida
```

O gerador autentica a entrada, confere o destino das 24 entradas de ginásio e valida os bytes dos três pontos de integração. O código e os avisos ocupam o espaço livre a partir de `0x4EB000`. A geração também reaplica cada BPS e confere os bytes de saída.

## Provas no mGBA

Os 36 casos da matriz exercitam os quatro limites em Slateport, a escada do Oak e a contagem de vitórias pendentes. Os 10 testes dentro do ginásio cobrem Norman, Lt. Surge, Viridian, Slateport e Oak nas duas edições. A candidata sobre o #178 confirmou a entrada para a cena de Wally, a recusa após essa etapa, a revisita ao ginásio já vencido e uma segunda tentativa de descer a escada do Oak.

Em Vermilion, a porta recusou o desafio com seis insígnias. O mGBA abriu a batalha do cais pelos controles e o jogo registrou a vitória. Depois de SAVE e Continue, a mesma bateria entrou no ginásio e manteve Porygon na etapa 1. Um save com o registro antigo também liberou a entrada após a migração. Os testes posicionaram o jogador no cais e na porta usando a bateria da partida. Usaram texto FAST, fast-forward, seis insígnias preparadas e atributos de batalha aumentados para acelerar a prova. [Registros e controles](provas/mGBA.json.gz) · [Pista em Vermilion](provas/normal-vermilion-pista.png) · [Porta liberada](provas/normal-vermilion-liberado.png) · [Recusa em Slateport](provas/hard-slateport-17-pendente.png) · [Escada do Oak](provas/normal-oak-liberado.png)

A homologação do capítulo ainda precisa de duas progressões completas de ginásios, desde as aberturas de Kanto e Hoenn, com equipes de campanha. Os reencontros após 19, 20 e 21 insígnias são a próxima etapa do roteiro da IA 6. [Roteiro](../../../Aqui/roteiros-gen1-4/README.md#rivais-após-a-19ª-20ª-e-21ª-insígnias)
