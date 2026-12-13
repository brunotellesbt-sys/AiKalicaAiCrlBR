# Equipes de treinadores e do PWT na Gen 1–4

## Diagnóstico e proposta de 13/12/2026

Na composição local do #215 com o ajuste das escadas do #216 e o Continue do #219, os dois Metapod de Charlie (registro absoluto 3170, posições 1 e 3) surgiram sem golpes, mesmo com o jogador no nível 40. O mesmo ocorreu com Greg, James, Robby, Cale e Colton. O #217 já listava a espécie 11 entre as [exceções](../formas/excecoes.tsv). O teste de criação do #208 comparava apenas entradas de nível positivo e por isso aceitava quatro espaços vazios.

**Proposta para Metapod.** Preservar a tabela de aprendizado. [Sword e Shield](https://www.serebii.net/pokedex-swsh/metapod/) são a referência de geração 8 usada para esta lacuna de Scarlet e Violet. A [tabela histórica do projeto](https://github.com/smogon/pokemon-showdown/blob/942cda71d14bf0618bd57991708a2e2734b6daba/data/learnsets.ts#L1055-L1062) marca Harden como 8L0, na evolução. A combinação de nível zero e ausência de outra entrada deixou a espécie sem golpe na criação direta. Proponho usar o próprio golpe de evolução quando ele for a única entrada, mantendo o evento de evolução, as máquinas, o tutor e as baterias antigas. É o único caso entre os 701 IDs avaliados no #217.

O [compositor](compor.py) reproduz os controles da IA 2 nas edições Normal a889b106 e Hard f2491fe4. As provas usam cópias locais e a distribuição continua com a IA 1.
