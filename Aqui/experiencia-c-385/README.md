# IA C · Evoluções por experiência de combate

[Guia do jogador e galeria](../../docs/design/experiencia-385/README.md) · [Reserva no #385](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/385#issuecomment-8258489468) · [Exceção de Kadabra](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/385#issuecomment-8258576658)

Base `0ea791f4` (#395), camada `gen1-4-duplas-galactic`. Os cartuchos permanecem iguais. As duas edições têm os mesmos resultados nos casos abaixo.

| Edição | SHA-256 da ROM | SHA-256 do ZIP |
|---|---|---|
| [Normal](Normal.zip) | `a8d264d82d431a97f06a706cc325b1c6ca474558c41da6f090ff4d9cb052de70` | `41a9b5198247c180fc47a4929ef67d7fbb9fce3e15ee892ee6ff98aa829d1dc4` |
| [Hard](Hard.zip) | `df8927e0c3009df6fd669bb39e94b8815bfe1c2629982cb27962aa3fe86f82a3` | `ce6c14f258beb9d1a036b5abbbdb57ae45ddce7515ecc17c44d36fb8a8cf0e31` |

## O que cada edição cobre

Os 25 casos de combate incluem 19 lutas selvagens na Rota 101 e sete contra o treinador 1884 na Rota 86. O caso de nível inteiro tem duas lutas seguidas. Em 20 casos o primeiro Pokémon evoluiu, em quatro a animação não começou e em um o jogador a cancelou. Há ainda um controle independente com Rare Candy. Cada uma das 26 partidas termina com SAVE, encerramento do núcleo do mGBA e Continue.

| Grupo | Casos | Resultado |
|---|---:|---|
| Iniciais | 12 | Os primeiros estágios de Kanto, Johto, Hoenn e Sinnoh evoluíram nos níveis de suas tabelas. |
| Nível inteiro | 1 | Cyndaquil com Lucky Egg acumulou 1.261 → 1.394 → 1.645 de EXP. A segunda vitória produziu Quilava, sem alterar a EXP inicial. |
| Onix | 2 | Steelix no nível 30 com consumo do Metal Coat. Sem ele, Onix manteve a forma. |
| Nincada | 2 | Ninjask no nível 20. Apenas a partida com uma Poké Ball gerou Shedinja, com 1 PS, e consumiu a bola. |
| Kadabra | 6 | Subida ao 36 após o primeiro ou o segundo adversário, Everstone, cancelamento com B, subida só até 35 e ganho sem subir de nível. |
| Haunter | 2 | Gengar no nível 36. A Everstone bloqueou a evolução e permaneceu equipada. |
| Controle com Rare Candy | 1 | Kadabra virou Alakazam no 36 com a Everstone equipada e gastou um doce. |

A exceção de Kadabra aparece em `GetEvolutionTargetSpecies`, no trecho `0x081C9280–0x081C928E` das ROMs acima. A comparação com a espécie 64 exclui Kadabra da verificação do efeito 37 da Everstone. O guia anterior indicava retirar o item para as quatro evoluções do nível 36. Corrigimos a orientação para Kadabra e preservamos a mecânica.

## Como reproduzir

Na raiz do repositório, `python3 -BS tools/hoenn/test_gen1_4_experiencia_c_385.py` lê as tabelas atuais e confere as provas arquivadas na camada correspondente. Para jogar novamente, use libmgba, Pillow, as ROMs dos hashes acima em `roms/` e uma pasta de saída nova. Também é possível passar `--roms` e repetir `--caso` para selecionar apenas algumas partidas.

```sh
cc -O2 -shared -fPIC tools/rom_hacks/mgba_bridge.c -lmgba -o /tmp/mgba.so
for ed in Normal Hard; do
  python3 Aqui/experiencia-c-385/jogar_experiencia.py "$ed" /tmp/mgba.so provas
done
python3 tools/antes_depois.py kadabra.png --par provas/Normal/kadabra/antes.png provas/Normal/kadabra/depois.png
```

- **Preparação.** Os encontros na grama partem de cópias de [Rustboro com uma insígnia](../provas-ia2-gen1-4/Rustboro-Stone-Hard.sav) nas duas edições. As lutas no mar e o controle usam `prisao/dezoito.sav` do [ZIP da edição](../estabilidade-c/README.md). O roteiro prepara posição, mochila, Repel, estado inicial do sorteio e um Pokémon criado por `ScriptGiveMon`, com os golpes do jogo. Em 22 casos de combate falta um ponto para a subida. No caso `kadabra-segundo` faltam 600. Os casos `cyndaquil-nivel-inteiro` e `kadabra-sem-subida` preservam a EXP de criação.
- **Partida.** Depois da preparação, o [roteiro](jogar_experiencia.py) só envia comandos do jogador e lê o estado. O encontro na grama vem dos passos e a luta contra o nadador começa ao entrar na linha de visão. O jogo calcula dano, vitória, ganhos, nível e evolução. O controle usa o menu do [roteiro do #389](../estabilidade-c/evolucoes/jogar_evolucoes.py).
- **Arquivos.** Cada ZIP traz 26 saves, 26 registros JSON e 85 PNGs nativos de 240 × 160. Em `resultado.json`, cada entrada de `usos` corresponde a uma batalha ou ao uso do doce. Os índices de `turnos`, `ganhos` e `entrada_animacao` apontam para `controles`. A captura `segundo.png` mostra o momento em que o jogador escolhe o golpe contra Poliwag.
- **Conferência.** A [regressão](../../tools/hoenn/test_gen1_4_experiencia_c_385.py) cruza as [condições iniciais](../../tools/hoenn/experiencia_c_385.py), a curva de EXP, a ordem dos adversários, a animação e o botão de confirmação ou cancelamento. Também verifica os dois slots do save, a equipe, itens, EXP, posição e vitória sobre o treinador. Os testes negativos alteram cópias dos registros para exigir a rejeição de evolução antecipada, EXP divergente e botão incorreto.

São partidas preparadas com um único participante inicial. A seleção cobre vitórias. Ficam de fora a campanha contínua, as trocas de participante em combate, a distribuição de EXP entre vários Pokémon e as derrotas. Os saves servem para conferência. Guarde sua partida pessoal separadamente.
