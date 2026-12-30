# Reencontros após 19, 20 e 21 insígnias · Gen 1–4

A correção das equipes deve ser aplicada após a composição dos duelos. Ela faz o motor ler o número de Pokémon previsto para cada rival. [Patch e provas](../gen1-4-rival-team-fix/README.md)

Os três duelos ficam disponíveis nas edições Normal e Hard a partir do total indicado. Use WORLD PORTS e saia do terminal para encontrar o rival a pé.

| Insígnias totais | Local | Rival |
| ---: | --- | --- |
| 19 | Pallet, na orla a leste da porta do terminal (21, 24) | Rival local da abertura |
| 20 | Rota 107, ao oeste do desembarque de Dewford (1, 5) | Rival de mesmo sexo da outra região |
| 21 | Rota 19, a oeste do desembarque de Fuchsia (1, 16) | Rival local da abertura |

**Atualização após #362.** O [rival local](../gen1-4-reencontro-unico/README.md) só aparece na Rota 19 com pelo menos 21 insígnias e após a vitória de Pallet. A Rota 107 segue independente.

Na camada original, Pallet e a Rota 19 compartilham a progressão do rival local. O primeiro reencontro disputado usa cinco Pokémon. Após a vitória, o outro local usa seis, mesmo quando a Rota 19 é visitada primeiro. Dewford tem equipe própria. Na camada original, os três duelos eram opcionais. Com os [bloqueios do PR #349](../../../docs/bloqueios-ginasios-gen1-4.md), as vitórias passam a ser obrigatórias ao atingir 19, 20 e 21 insígnias, respectivamente. Partidas que já passaram desses marcos podem completar os reencontros pendentes. Cada local grava uma vitória. A derrota permite outra tentativa. Depois da vitória, a conversa aponta um próximo lugar, e a Rota 19 menciona o naufrágio a leste de Dewford.

## Montagem

Os BPS principais partem da candidata de campanha do #178. Se o patch de ginásios do #176 já estiver aplicado, use o BPS em `with-gym-gates/`. Os hashes identificam cada composição. Aplicar os dois deltas em qualquer ordem gera os mesmos bytes. [Manifesto](validation.json) · [Base #178](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/pull/178) · [Travas #176](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/pull/176)

```sh
python3 tools/hoenn/build_gen1_4_rival_reunions.py \
  --base /caminho/das-candidatas \
  --toolchain /caminho/das/ferramentas-arm \
  --out /caminho/dos/patches \
  --candidate-roms /caminho/da-saida
```

A montagem verifica as entradas, o caminho em torno de cada novo ator e o espaço do código e das equipes. O registro dos reencontros usa três bits marcados em `0x407F`. As vitórias dos quatro portos ficam no SaveBlock2 conforme o #178, e as etapas de Porygon e Eren mantêm seus registros.

## Provas no mGBA

Os 12 casos da matriz testam a ausência do adversário uma insígnia antes de cada marco e a conversa quando o marco é atingido. Na composição com o #176, dois percursos por edição partem de saves com 21 ou 24 insígnias. Eles percorrem os locais em ordens opostas por balsa e a pé, registram as três vitórias e reabrem a partida após o primeiro duelo. O adversário já vencido oferece a conversa de retorno. O teste de derrota retoma o desafio após voltar ao ponto de cura e grava a vitória na segunda tentativa.

A Rota 123 manteve o encontro de Eren a partir de 20 insígnias. O guarda Galactic recusou a entrada com 21 e autorizou com 22 em cópias de uma bateria com os demais requisitos já cumpridos. São provas com texto FAST, fast-forward, saves posicionados e atributos de batalha aumentados. A comparação de dificuldade com equipes de campanha e as duas progressões completas de ginásios continuam pendentes. [Registros e controles](provas/mGBA.json.gz) · [Pallet](provas/normal-pallet-19.png) · [Dewford](provas/hard-dewford-20.png) · [Fuchsia](provas/hard-fuchsia-21.png) · [Galactic](provas/hard-entrada-galactic.png)
