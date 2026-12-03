# Volta da Frontier ao PWT nas duas Gen 1–4

Depois de vencer a qualificatória, era possível desembarcar na Battle Frontier e perder o controle do personagem ao caminhar do cais para a praça. Reproduzi o travamento nas edições Normal e Hard das duas compilações abaixo. Com o reparo, atravessei a recepção da Frontier, entrei no Battle Dome e aceitei o convite do guia para visitar o PWT. O save reabriu na recepção do torneio e o personagem pôde caminhar.

| ROM de partida | Patch Normal | Patch Hard | SHA-256 de entrada e saída |
| --- | --- | --- | --- |
| `phione-frontier`, camada integrada ao player na revisão `295e236` | [Normal](phione-frontier/Pokemon-Journey-Gen1-4-Normal.bps) | [Hard](phione-frontier/Pokemon-Journey-Gen1-4-Hard.bps) | [Manifesto](phione-frontier/builds.json) |
| `gen1-4-postgame-repairs`, candidata com o serviço local do S.S. Tidal | [Normal](gen1-4-postgame-repairs/Pokemon-Journey-Gen1-4-Normal.bps) | [Hard](gen1-4-postgame-repairs/Pokemon-Journey-Gen1-4-Hard.bps) | [Manifesto](gen1-4-postgame-repairs/builds.json) |

Escolha uma linha pelo SHA-256 da sua ROM e aplique uma vez o BPS da sua edição. As linhas representam compilações independentes. A IA 1 coordena a incorporação à fonte e a publicação do player.

## Como repetir no mGBA

1. Carregue o save do cais para a sua edição e escolha **Continue**. O personagem está em (19, 67), com a qualificatória vencida. Caminhe para a direita. Na ROM de partida ele para em (25, 67), mesmo ao tentar voltar para a esquerda. [Cais Normal](provas/cais-normal.sav) · [Cais Hard](provas/cais-hard.sav)
2. Abra o mesmo save na ROM corrigida. Caminhe até (26, 67), vire ao norte e entre na recepção. Conclua o diálogo de registro, saia pela porta ao norte e entre no Battle Dome. Fale com o guia em (8, 14) e aceite visitar o PWT. O personagem aparece em (11, 14) no mapa (84, 0). Salve pelo menu e reabra o jogo. [Saves de chegada e hashes](provas/)
3. Para repetir antes da vitória, abra o save de 20 insígnias e caminhe para a esquerda na praça. Os seis participantes se reúnem e começa a apresentação das regras. Com o save de cinco insígnias, comece em (24, 67), caminhe até (27, 67) e volte para (25, 67). Os controles responderam nas duas dificuldades e nas duas compilações corrigidas. [20 insígnias Normal](../../../Aqui/provas-ia2-gen1-4/qualificatoria-20/normal-praca-antes.sav) · [20 insígnias Hard](../../../Aqui/provas-ia2-gen1-4/qualificatoria-20/hard-praca-antes.sav) · [Cinco insígnias](provas/praca-cinco.sav)

Na candidata de pós-jogo, a preparação do percurso começou com o save de campeão de Hoenn com bilhete e um atalho até o balcão em Lilycove. O encontro com Scott, a viagem de cabine até Slateport e o embarque seguinte para a Frontier ocorreram pelos controles. Os saves do cais vieram desse trajeto. Na compilação integrada, o teste começou nesses mesmos saves já desembarcados. O save de cinco insígnias usou um atalho para posicionar o jogador junto à praça. [Saves de campeão de Hoenn](../../../Aqui/provas-ia2-gen1-4/ligas-gen1-4/)

## Causa e geração do BPS

O evento de coordenada chama `JourneyQualifierAvailable`. Quando a resposta é falsa, o script original salta diretamente para `end` com o controle do jogador ainda bloqueado. O novo destino é o `releaseall` imediatamente anterior. A diferença é um byte no ponteiro do salto em cada ROM. Na fonte, a instrução correspondente é `goto_if_eq VAR_RESULT, FALSE, JourneyQualifier_Release` dentro de `JourneyQualifier_Arrival`. [Script da qualificatória](../../../tools/hoenn/badge_qualifier.inc)

Para gerar os BPS, coloque os dois GBAs da compilação escolhida em uma pasta, com os nomes `Pokemon-Journey-Gen1-4-Normal.gba` e `Pokemon-Journey-Gen1-4-Hard.gba`. O gerador confere os dois hashes de entrada, o script original e a reaplicação de cada BPS.

```sh
python3 tools/hoenn/prepare_gen1_4_qualifier_return.py \
  --parent phione-frontier --base-dir /caminho/roms-integradas --output /tmp/retorno-integrado
python3 tools/hoenn/prepare_gen1_4_qualifier_return.py \
  --parent gen1-4-postgame-repairs --base-dir /caminho/roms-pos-jogo --output /tmp/retorno-pos-jogo
```
