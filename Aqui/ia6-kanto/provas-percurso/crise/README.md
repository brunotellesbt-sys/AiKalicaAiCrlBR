# De Giovanni ao resgate de Sootopolis e à 24ª insígnia

Na Gen 1–4 Normal, Giovanni se juntou à luta contra Archie, Rayquaza encerrou a crise e o capitão aceitou iniciar o resgate. Depois da volta dos náufragos, Norman entregou a 24ª insígnia. O save final reabre na casa de Wally com oito insígnias de Hoenn, oito de Kanto e oito extras. Um save anterior, de 22 insígnias, reproduz um bloqueio no esconderijo Aqua. [Save final](norman-24.sav) · [Save do bloqueio](esconderijo-sem-matt.sav)

## Como os dois percursos foram jogados

Usei mGBA 0.10.5, texto FAST e avanço rápido. O percurso foi jogado em `phione-frontier` Normal, SHA-256 `766ba3fb327bdee60172b973dbd7a36ec383470098923e206a088eddd2fa7a76`. Os dois saves de partida são da campanha da IA 6 e já incluíam atalhos de progressão e de equipe. Usei teletransporte para posicionar o jogador no início de trechos, inclusive na penúltima sala da Caverna Abissal e diante de entradas de cidades e interiores. As conversas, portas, escolhas, combates, a subida ao Sky Pillar e a travessia com Surf descritos aqui foram jogados pelos controles. Mantive os atributos da equipe durante essas lutas. [Origens, hashes e posições](resultados.json)

### 22 insígnias · Onde Matt impede o avanço

1. A partir da qualificatória, recuperei as peças Devon em Rusturf, entreguei a carta a Steven e venci Maxie no Mt. Chimney. Derrotei Shelly no Weather Institute e recebi Castform. O Magma Emblem de Mt. Pyre abriu o esconderijo em Jagged Pass. Venci Maxie na sala final e Groudon despertou. [Save da qualificatória](../../saves/normal-frontier-qualificatoria.sav)
2. Em Slateport, a entrevista do capitão Stern foi interrompida pelo roubo do submarino. O guia de Petalburg então indicou “Defeat MATT on floor B2!”. No segundo subsolo do esconderijo Aqua, o lugar de Matt estava vazio. Interagir à esquerda de (24, 19) devolveu os controles. A fuga do submarino do esconderijo continuou pendente. [Retomar diante do lugar de Matt](esconderijo-sem-matt.sav)
3. Nesse histórico, Tate e Liza já tinham sido derrotados fora da ordem habitual. O script da vitória ativa `0x039c`, que esconde os recrutas do esconderijo, inclusive o ator 1 de Matt em (23, 19). A bateria tem essa flag ativa e a vitória de Matt (`0x051e`) pendente. Para reproduzir, abra o save, escolha **Continue**, pressione **A** e dê um passo à esquerda. O jogador ocupa a casa de Matt. [Script de Tate e Liza](https://github.com/eonlynx/pokecrossroads/blob/e05c82865d38a6638173fd30b2c830d1250aa50d/data/maps/MossdeepCity_Gym/scripts.inc#L65-L76) · [Retestes nas versões do repositório](retomadas-nas-integracoes.json)

### 23 insígnias · Repetição da crise pelos controles

Voltei ao save da IA 6 com 19 recrutas da Galactic. Ele já registrava Matt e o submarino. Venci o recruta que faltava no sétimo andar da Pokémon Tower, acionei o encontro do fantasma no sexto e enfrentei Giovanni no 11º andar da Silph. Em Hoenn, fiz a entrega a Steven, enfrentei os recrutas do Centro Espacial e escolhi três Pokémon para lutar ao lado dele contra Maxie e Tabitha. A gravação no segundo andar conservou a vitória sobre Giovanni e a etapa 3 do Centro Espacial. [Save de partida](../../saves/normal-navio-19-recrutas.sav) · [Após a vitória com Steven](depois-de-steven.sav)

Esse save antigo já trazia o desfecho climático e o resgate marcados por atalhos. Em uma cópia após Steven, zerei quatro marcadores para reabrir essas cenas com os valores do save de 22 insígnias. Foram Kyogre (1 → 0), Sootopolis (6 → 0), Sky Pillar (2 → 0) e resgate (4 → 0). Gravei pelo menu e reabri o jogo. A sequência abaixo parte dessa cópia, com Giovanni e Steven já vencidos em jogo. [Após preparar a repetição](antes-de-archie.sav) · [Valores antes e depois](resultados.json)

| Trecho | O que aconteceu pelos controles |
| --- | --- |
| Caverna Abissal | Entrei na câmara final pela porta da sala anterior. Giovanni se aliou ao jogador contra Archie e Shelly. Após a vitória, Kyogre despertou e o jogo levou a equipe à Rota 128 com o clima alterado e Sootopolis na etapa 1. [Save na Rota 128](rota128-apos-archie.sav) |
| Cave of Origin e Sky Pillar | Vi Groudon e Kyogre frente a frente. Falei com Steven na Rota 120 e em Sootopolis. Ele levou o jogador à entrada da caverna. Desci até Wallace e escolhi **SKY PILLAR**. Wallace abriu a torre. Percorri oito transições de andar, incluindo a queda do quarto para o terceiro, e despertei Rayquaza no topo. [Save no topo](topo-rayquaza.sav) |
| Porto e náufragos | Ao voltar à cidade, vi Rayquaza dispersar os dois lendários. O capitão iniciou o resgate com Sootopolis na etapa **5** e Sky Pillar em **3**. Falei com Luffy, usei Surf para alcançar Manaphy e os náufragos e voltei à balsa. O Continue no porto confirmou o resgate em **4**. [Save no porto](porto-resgate-concluido.sav) |
| Ginásio de Petalburg | Entrei pela porta, escolhi as salas, venci Randall, Parker e Jody e enfrentei Norman. A Balance Badge completou as 24 insígnias. O jogo levou o jogador à casa de Wally, onde gravei e retomei. [Save com as 24 insígnias](norman-24.sav) |

## O que as integrações posteriores preservam

Na revisão `cb28279` da `main`, reabri três saves no mGBA em cada uma das duas versões Normal abaixo. Em ambas, pressionei **A** diante de Matt e caminhei até a casa que ele deveria ocupar. Também confirmei o resgate 4 no porto e as 24 insígnias na casa de Wally. São seis retomadas independentes do percurso jogado na base acima. Para repetir, use uma cópia da bateria com o mesmo nome-base da ROM e selecione **Continue**. [Estados e hashes das seis retomadas](retomadas-nas-integracoes.json)

| Versão Normal | O que já entrou no repositório | SHA-256 |
| --- | --- | --- |
| Campanha conjunta dos PRs #155 e #156 | Protagonista, costa, pós-jogo e capítulo de Porygon e Arceus. O #157 também testou capturar o quarteto antes e depois do capítulo nas duas dificuldades. [Montagem conjunta](../../../../mods/hoenn/gen1-4-joint/README.md) · [Testes das duas ordens](../../../provas-ia2-gen1-4/creation-porygon/README.md) | `7c04ba73375454fff65d07d11ee07404458ced2b7a79e5167e4989b0f58acbb3` |
| Distribuição do Atlas do PR #158 | As ROMs distribuídas incorporam os seis cortes de rota sobre a base Phione/Frontier. O #158 identifica a inclusão do capítulo nessa distribuição como trabalho da integração. [Escopo da distribuição](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/pull/158) | `d79eb11593835d9a873aa7aff450bcd1eb211362a6ef518b7124b40e5cfaa4df` |
