# O quarto porto libera a 18ª insígnia

O ensaio desta página é histórico. A [repetição após o #240](../chamada-portos/README.md) usa o atendente para chamar o rival, com outras ROMs e novos registros.

Em oito partidas preparadas com 17 insígnias e nenhum porto vencido, o ginásio ficou fechado depois de uma, duas e três vitórias. **A porta abriu nas oito partidas após a quarta vitória.** O local de cada luta podia mudar sem pular ou repetir uma etapa do rival. Cada porto ocupou todas as posições da sequência uma vez em cada dificuldade.

| Jogador e origem | Rival | 1º porto | 2º porto | 3º porto | 4º porto | Ginásio testado |
| --- | --- | --- | --- | --- | --- | --- |
| Red em Kanto | May | Vermilion | Slateport | One Island | Lavender | Candice em Slateport |
| Leaf em Kanto | Brendan | Slateport | Vermilion | Lavender | One Island | Candice em Slateport |
| Brendan em Hoenn | Leaf | One Island | Lavender | Slateport | Vermilion | Bugsy em Fallarbor |
| May em Hoenn | Red | Lavender | One Island | Vermilion | Slateport | Bugsy em Fallarbor |

## O que foi observado no mGBA

- Foram 32 duelos vencidos. Cada equipe teve 2, 2, 3 e 4 Pokémon, conforme o número de vitórias anteriores. Os 16 registros de treinador apareceram uma vez por edição.
- Conferi os golpes e PP dos 88 Pokémon adversários na primeira escolha de ação. Na estreia, o rival só tinha golpes do nível. Depois, a montagem manteve até 1, 2 e 3 golpes competitivos por Pokémon, completando as vagas com golpes naturais sem duplicá-los. A referência competitiva veio da [geração original do #221](../golpes-rivais/README.md).
- Depois de cada vitória, salvei pelo menu e abri o jogo de novo pelo Continue. Nas 32 retomadas, posição, equipe, personagem, insígnias e marcadores coincidiram. Em 32 revisitas, interagir no mesmo ponto manteve o contador e nenhuma nova luta começou durante a observação.
- Conferi a porta antes do primeiro duelo e após cada vitória. Foram 32 bloqueios e oito entradas. O aviso passou pelos códigos `a5ff`, `a4ff`, `a3ff` e `a2ff` antes da liberação. O registro dos portos terminou em `0x6D4F`. Os marcadores de reencontros e Porygon continuaram zerados.

## Método e limites

Usei as [ROMs do #226](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/tree/7ab06a54ddf338e3850d3e319b82444fd4ec9255/roms) com avanço rápido e texto FAST. Preparei a origem, o protagonista, as insígnias e o registro vazio de portos sobre a [partida de referência](../../provas-ia2-gen1-4/pwt-gen1-equipe-regular/PWT-time-competitivo.sav). Os deslocamentos até a porta, os portos e o Centro Pokémon foram por reposicionamento. As conversas, batalhas, curas, gravações e retomadas usaram os controles. A equipe competitiva foi a mesma no início de cada sequência. Os combates não receberam bônus de atributos.

Este teste cobre a ordem dos duelos, a persistência e a entrada para a 18ª insígnia. Ele não mede o equilíbrio com equipes iniciantes, as viagens completas, as 24 permutações de portos ou as outras 22 entradas. A amostra não teve derrotas. A [rodada seguinte no #228](../portos-228/README.md) testou a primeira etapa com uma equipe de campanha e a retomada após perder nos quatro marcos.

## Como conferir

[Normal](Normal.zip) · [Hard](Hard.zip) · [Verificador](conferir_portos.py)

Cada ZIP reúne os quatro saves iniciais, os 16 saves de vitória, 12 de cura, capturas das portas, lutas e retomadas, além de `mgba.json` com as sequências de botões, os dados das equipes e os hashes dos saves. O verificador lê os setores do save, compara o estado anterior com o gravado e confere os golpes naturais nas ROMs. Para repetir com as mesmas ROMs após uma atualização, use `--roms` apontando para a pasta do #226.

```sh
python3 -B Aqui/ia6-kanto/portos-226/conferir_portos.py --roms /caminho/para/roms-do-226
```
