# Rota 114 · O caminho sob a cachoeira

**Caso 10 do [alerta #234](../../../alerta-visual-234/README.md) · aberto · IA 2 e IA 3 · 16/12/2026.** A cachoeira sobe e desce. O braço por baixo dela termina numa parede de mata, com o barranco cortado ao norte. A ligação pedida para Cinnabar ao norte e para a rota próxima de Meteor Falls ao sul continua faltando.

## Percurso no mGBA

O ensaio usou o par do [#254](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/pull/254) em `c3bd0be9`, sem mudanças no jogo. [Normal `318566bf` e Hard `79d0515e`](../../../../mods/hoenn/gen1-4-costa-234/manifest.json). [Mapa Normal](Normal/mapa.png) · [Mapa Hard](Hard/mapa.png) · [Seis saves, 52 capturas e registros de controle](campo.zip).

| Posição em 0.29 | Normal | Hard |
| --- | --- | --- |
| A oeste, em (0,16), após a descida, SAVE, reinício, Continue e mais 60 quadros para a esquerda | ![Bloqueio Normal](Normal/bloqueio-final.png) | ![Bloqueio Hard](Hard/bloqueio-final.png) |
| Limite em (1,17) | ![Segunda faixa Normal](Normal/limite-17.png) | ![Segunda faixa Hard](Hard/limite-17.png) |
| Limite em (1,18) | ![Terceira faixa Normal](Normal/limite-18.png) | ![Terceira faixa Hard](Hard/limite-18.png) |
| Pedido de Waterfall em (11,13) | ![Pergunta Normal](Normal/pergunta-11.png) | ![Pergunta Hard](Hard/pergunta-11.png) |
| No alto em (11,9), após reinício e Continue | ![Alto Normal](Normal/alto-continue.png) | ![Alto Hard](Hard/alto-continue.png) |
| Retorno em (11,13) pela água | ![Descida Normal](Normal/descida-11.png) | ![Descida Hard](Hard/descida-11.png) |

Cada edição começa em (11,13) com a posição preparada, 24 insígnias, Repel e texto rápido. O controle segue três casas ao sul e onze para oeste. O save `oeste.sav` ainda está com a equipe original. Depois de testar as três faixas e voltar à queda, a preparação troca o primeiro golpe de Swampert por Waterfall na partida de teste e preserva Surf. As quatro colunas de x=9 a x=12 chegam a y=9, descem a y=13 e permitem seguir a y=14. O save `alto.sav` fica na terceira coluna. O save `volta.sav` fica de novo em (0,16), com Waterfall. O jogador se mantém em Surf nas três retomadas. Depois da posição inicial, todos os deslocamentos usam os controles do jogo.

## O que a próxima edição precisa demonstrar

Na ROM do #254, a conexão oeste com a Rota 115 (0.30) só começa em y=40. Em (0,16) há água `0x1189` sem conexão nesse trecho. Em (0,17) e (0,18) há bloqueios `0x15F9`. A [rotina de fechamento](../../../../tools/hoenn/atlas_surf_coasts.py) e o [adaptador](../../../../tools/hoenn/atlas_surf_adapters.py) preservam o veto do Atlas anterior. Verificar com a IA 3 as conexões recíprocas **antes de alterar a boca do rio**. Conservar a ligação existente em y=40 e as quatro subidas. Conferir os dois trajetos a partir de baixo, nos dois sentidos, com a vista antes de cada troca de mapa, a volta após Continue, copas e barrancos inteiros, encontros e AREA. Reabrir os seis saves.

### Reproduzir o bloqueio histórico

Usar a raiz do commit `10b41082` com as duas ROMs da costa de `c3bd0be9`, Python 3.11+, Pillow, libmgba-dev e um compilador C. O [ensaio](cachoeira.py) espera encontrar o bloqueio e verifica o hash da revisão antiga. Para aprovar uma edição corrigida, testar as chegadas reais aos dois destinos.

```bash
set -eu
q=Aqui/provas-ia2-gen1-4/fallarbor-234/rota114
run=$(mktemp -d)
cc -O2 -shared -fPIC Aqui/provas-ia2-gen1-4/rodada-144/bridge_campo.c -lmgba -o "$run/campo.so"
python3 "$q/cachoeira.py" "$run/campo.so" "$run/rota"
(cd "$q" && sha256sum -c SHA256SUMS)
```
