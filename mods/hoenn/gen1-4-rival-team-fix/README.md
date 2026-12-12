# Equipes dos rivais e ritmo de campanha · Gen 1–4

Os quatro duelos dos portos do #174 e os três reencontros do #182 escreviam o tamanho da equipe no byte seguinte ao campo que o motor lê. O valor gravado como gênero acabava entrando na contagem. Nos testes, Brendan entrou em Dewford com um adversário sem nome, no nível 0. Leaf entrava com quatro membros mesmo quando a ficha previa cinco ou seis. A correção grava a contagem e o gênero nos campos nativos dos 28 registros. As vitórias já registradas continuam valendo e os saves podem ser reabertos normalmente.

## Montagem

| BPS da edição | Entrada |
| --- | --- |
| `Normal-rivais.bps` ou `Hard-rivais.bps` | Campanha #178 com as travas #176 e os reencontros #182 |
| `Normal-campanha.bps` ou `Hard-campanha.bps` | Mesma campanha com as câmaras #177 e os IVs #179 |

O gerador lê as duas ROMs públicas do #161, autentica os manifestos e compõe os lotes. A migração de posições da costa de Lavender do #180 ainda depende de composição com a fonte da campanha. Os BPS e os hashes deste pacote correspondem às combinações da tabela. [Manifesto](validation.json) · [Campanha #178](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/pull/178) · [Migração #180](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/pull/180)

```sh
python3 tools/hoenn/build_gen1_4_rival_team_fix.py \
  --public /caminho/das-roms-publicas-gen1-4 \
  --out /caminho/dos-patches \
  --candidate-roms /caminho/das-candidatas
```

## Intervalos de insígnias

Os testes usaram duas distribuições de insígnias em cópias de saves de campanha. O mGBA posicionou o jogador junto às portas. A entrada e os diálogos usaram os direcionais e o botão A. As duas edições reproduziram os mesmos resultados.

| Total | Ordem com Kanto adiantado | Ordem com Hoenn adiantado |
| ---: | --- | --- |
| 8 | Em Saffron, o guia mandou a Lavender pela Rota 8, para resolver a Pokémon Tower. | Em Vermilion, o guia indicou os Rockets no porão de Mt. Moon, pela Rota 4. |
| 9 | O ginásio extra de Lavender abriu. | O ginásio extra de Slateport abriu. |
| 10 | Fortree indicou o cais de Slateport para a vitória pendente. | Fuchsia indicou o píer de Vermilion para a vitória pendente. |
| 16 | Em Mossdeep, o guia apontou a missão Aqua no esconderijo de Lilycove. | O ginásio extra de Fallarbor abriu. |
| 17 | Com três vitórias, Slateport indicou Lavender Port para o último duelo. | Com quatro vitórias, o ginásio extra de Slateport abriu. |

Com os encontros anteriores cumpridos, Luffy apareceu no convés na 11ª em ambas as edições; com 10 insígnias, a passagem no convés ficou livre. Os cinco participantes da qualificatória apareceram na praça da Battle Frontier com 18. Com 17, a praça ficou sem eles. Os pontos verificados de 9 e 16 insígnias permitiram seguir para um ginásio ou uma missão existente, conforme a ordem escolhida. [Relato de campanha e pré-requisitos](../../../Aqui/ia6-kanto/ritmo-e-pre-requisitos.md)

## Equipes carregadas e combates

O mGBA conferiu os 28 registros nas duas edições, com **56 equipes carregadas em batalha**. Cada equipe tinha o número previsto de Pokémon e todos tinham espécie, nível e PS válidos. Dois saves da versão anterior reabriram na Rota 19 com a vitória preservada. [Antes em Dewford](provas/hard-dewford-antes.png) · [Dewford corrigido](provas/hard-dewford-corrigido.png) · [Vitória de save anterior](provas/hard-vitoria-registrada.png)

| Amostra pareada nas duas edições | Normal | Hard |
| --- | --- | --- |
| Vermilion após Misty, Wartortle nível 25 com 50/72 PS | Vitória, 13 PS | Derrota |
| Vermilion após curar o mesmo Wartortle no Centro Pokémon | Vitória, 12 PS | Derrota |
| Slateport com seis insígnias, equipe de Hoenn liderada por Marshtomp nível 17 | Vitória, 18 PS no Marshtomp | Vitória, quatro Pokémon de pé |
| Pallet com 22 insígnias, equipe de Kanto liderada por Blastoise nível 70 | Derrota | Derrota |
| Dewford com a mesma equipe de Kanto | Derrota | Derrota |
| Fuchsia com a mesma equipe e uma vitória anterior no rival local | Vitória, 60 PS no Blastoise | Derrota |

Os 12 combates usaram os Pokémon, níveis, atributos, golpes e itens das baterias de campanha. Os testes prepararam a posição inicial e o histórico dos duelos. O controle selecionou golpes por potência, precisão e tipo e trocou de Pokémon após nocaute. Usei texto FAST e fast-forward. Cada célula da tabela representa uma tentativa. O ensaio ainda precisa de equipes e estratégias variadas para fechar a dificuldade, além de duas progressões completas de ginásios. [Registros, controles e equipes](provas/mGBA.json.gz)
