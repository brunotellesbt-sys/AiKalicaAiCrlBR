# Quatro duelos do terceiro rival · Gen 1–4

**[Alerta permanente #238 · caso 16](../../../Aqui/alerta-visual-234/README.md#16--rival-em-vários-lugares-com-leaf).** Com Leaf em Kanto, Brendan oferecia o mesmo primeiro duelo nos quatro portos. O #243 passou a exigir a chamada na balsa. [Estado da revisão após o #250](../../../Aqui/ia6-kanto/torre-four/README.md). A IA 6 deve garantir um único local ativo por personagem e etapa, inclusive entre cenas nativas e portos. Preservar a escolha da ordem, as quatro vitórias, a revanche e o Continue. Conferir os quatro protagonistas, as regiões de início e os saves antigos nas duas edições.

A correção das equipes deve ser aplicada após a composição dos duelos. Ela faz o motor ler o número de Pokémon previsto para cada rival. [Patch e provas](../gen1-4-rival-team-fix/README.md)

O terceiro rival desafia o jogador em quatro pontos fixos. Depois de receber o primeiro Pokémon, fale com o rival em qualquer ordem de portos. Cada ponto registra uma vitória. A próxima conversa e a próxima equipe dependem do número de vitórias já registradas. A derrota deixa o desafio disponível.

| Porto | Local do duelo | Coordenadas do rival |
| --- | --- | --- |
| Vermilion | Lado oeste da saída do píer | (22, 32) |
| Slateport | Calçada do terminal, junto à saída para a cidade | (26, 14) |
| One Island | Ponta da passarela de Treasure Beach | (28, 6) |
| Lavender Port | Estaleiro da Rota 12, junto à entrada terrestre do terminal | (13, 42) |

A montagem de integração do #178 separa o histórico dos portos da etapa de Porygon. Use essa base para jogar o circuito e retomar saves. [Campanha do #178](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/pull/178)

O circuito usa o rival de sexo oposto da outra região, papel 1 do seletor existente, que tem menos batalhas nativas na outra região. Red, Leaf, Brendan e May têm equipes próprias em quatro etapas. Os mesmos IDs nativos usados em outras batalhas continuam consultando suas equipes originais. A candidata seleciona o banco alternativo durante o duelo deste circuito e usa uma variável de save livre para marcar os quatro locais.

Em One Island, o primeiro ponto levantado cortava a passarela. Em Vermilion, a saída pelo norte do capitão permite chamar o menu mundial. A posição final do rival deixa esse acesso livre. Os dados de layout, conexões e saídas vêm da base do #169. [Manifesto dos mapas e equipes](validation.json)

## Montagem

O BPS de cada edição parte da candidata de costa e Atlas do #169. O gerador recompõe essa entrada a partir dos dois downloads do #161 e verifica o SHA-256 de cada etapa. A compilação registrada usou GNU Arm Embedded GCC 12.2.1 e binutils 2.40. A candidata inclui a Good Rod do #172. O #169 ocupa a área em que o #172 gravava seus scripts. O gerador reloca a vara para o banco de treinadores desativado nas duas edições e recusa qualquer sobreposição entre os lotes.

```sh
python3 tools/hoenn/build_gen1_4_third_rival.py \
  --base /caminho/dos/gbas-publicos-do-161 \
  --toolchain /caminho/das/ferramentas-arm \
  --out /caminho/dos/patches \
  --candidate-roms /caminho/das/candidatas
```

O [gerador da Good Rod](../../../tools/hoenn/build_gen1_4_good_rod.py) aceita `--coast` para gerar só a adaptação ao #169. Os BPS originais da vara continuam reproduzíveis com seus hashes. [Base comum do #169](../../../Aqui/integracao-ia1-pos-166/README.md) · [Provas originais da vara](../gen1-4-good-rod/README.md)

## Provas no mGBA

| Abertura preparada | Ordem dos portos | Resultado nas duas edições |
| --- | --- | --- |
| Red em Kanto, rival May | Vermilion, Slateport, One Island, Lavender | Quatro vitórias com zero insígnias |
| Leaf em Hoenn, rival Red | Slateport, Lavender, Vermilion, One Island | Quatro vitórias com zero insígnias |

As quatro partidas viajaram pelas balsas entre os portos. Depois da segunda vitória, o SAVE pelo menu e um Continue em outro núcleo preservaram as duas vitórias. Falar novamente no ponto vencido abriu a conversa de retorno. Os testes usaram texto FAST, fast-forward e saves colocados no primeiro porto. As equipes do jogador tinham atributos preparados. Nos percursos de Kanto, o teste também refrescou os atributos do combatente e colocou Tackle no primeiro slot. Os controles dispararam as batalhas e as vitórias foram gravadas pelo jogo.

A bateria de derrota começou com 1 HP. O retorno ao último centro de cura preservou o desafio pendente, e a nova tentativa gravou a vitória. Os quatro avatares nas duas regiões iniciais confirmaram a identidade do adversário nas duas edições. Na candidata composta, a Good Rod passou em Pallet com SAVE e Continue e na cena de Norman após o rival da Rota 103. O percurso de Littleroot usou atributos preparados e suprimiu os encontros selvagens. [Registros, controles e hashes](provas/execucoes.json.gz)

[May no início de Kanto](provas/normal-kanto-may.png) · [Red no início de Hoenn](provas/hard-hoenn-red.png) · [Revisita após Continue](provas/normal-continue.png) · [Quarta vitória](provas/hard-quarta-vitoria.png) · [Good Rod em Pallet](provas/hard-good-rod.png)

Os patches seguintes ligam as vitórias aos ginásios antes das insígnias 7, 11, 15 e 18. Os três reencontros após 19, 20 e 21 e o balanceamento com equipes de campanha continuam pendentes. [Travas de ginásio](../gen1-4-third-rival-gates/README.md)
