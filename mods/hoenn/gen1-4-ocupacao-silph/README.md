# Ocupação de Saffron e da Silph · Gen 1–4

[Baixar os dois jogos](../../../roms/README.md) · [Provas no mGBA](../../../Aqui/ia6-kanto/ocupacao-silph/README.md) · [Manifesto](manifest.json)

O jogador pode atravessar Saffron e entrar no saguão antes da crise. A recepcionista explica a restrição aos outros andares. A ocupação começa quando a campanha permite enfrentar Giovanni. Ele exige pelo menos seis insígnias de Kanto, Celadon e os antecedentes regionais. A vitória encerra a ocupação mesmo se o jogador não tiver passado pelo rival do 7º andar.

| BPS incremental | Entrada exata do [#233](../gen1-4-lavender-lunar/manifest.json) | SHA-256 da saída |
| --- | --- | --- |
| [Normal](Normal.bps) | `599fed98` | `a44031003c1b99ca375ec176bd38ac5fcd0e7e2832439720a57e4123b5f9c662` |
| [Hard](Hard.bps) | `c2e5536f` | `834bf3cb5f6c75b206c6bf53c76b1ce4d3c9a9247bf56e902d9ca671ec63bece` |

## Como funciona

- [ocupacao.c](ocupacao.c) consulta `JourneyCanChallengeSilph()` e a vitória `0x181B`. Reavalia os objetos locais ao retomar o mapa. No Continue, descarta os atores incompatíveis que vieram da bateria e repõe os visíveis. A rua usa os IDs 1–8 e 9–14. O saguão usa o ID 1. O jogador, o acompanhante e os IDs 15–16 da cidade ficam fora da troca.
- A ocultação usa a flag temporária `0x1D`. A rotina não escreve vitória, `0x181C`, insígnias, recompensa ou duelo. Antes da ocupação, seis falas da rua e a recepção têm texto próprio. Após a vitória, os diálogos originais voltam.
- Antes da liberação, a escada, o elevador e saves já nos andares superiores mostram o aviso e devolvem o controle no saguão (8,18). A variável temporária `0x400E` vale `0x3D15` nessa condição. O valor deve ficar abaixo de `0x4000`, pois o interpretador também resolve o segundo operando como variável. Na missão valem os scripts de Cartão, portas e batalhas existentes.
- A vitória também encerra as duas aproximações do rival em 35.53, (2,4) e (2,5). Em saves que pularam o rival, `0x415C` continua zero. A derrota para Giovanni mantém a tentativa disponível.
- [montar.py](montar.py) preserva as cargas e transições originais. O código e os scripts ocupam parte da área vazia de `0x4EF000` até antes de `0x4F0000`. Fora dela mudam somente 13 ponteiros de tabelas de mapas e dois ponteiros de abordagem. [A regressão](../../../tools/hoenn/test_gen1_4_ocupacao_silph.py) desfaz essas alterações e exige o hash exato do #233. O terreno, os gráficos, as conexões, os destinos, o Atlas e a migração v13 ficam intactos.

## Reprodução

Na raiz, com Python 3.11 e ARM GNU GCC 12.2.1, coloque as duas entradas do #233 em uma pasta separada. A saída precisa estar vazia.

```sh
python3 -B mods/hoenn/gen1-4-ocupacao-silph/montar.py /tmp/par233 /tmp/par236
python3 -B -m unittest discover -s tools/hoenn -p 'test_gen1_4_ocupacao_silph.py'
python3 -B tools/hoenn/gen1_4_downloads.py
python3 -B tools/hoenn/run_versions_browser.py
python3 -B tools/hoenn/stage_pages.py --output /tmp/player236
```

A [montagem do player](../../../tools/hoenn/verify_gen1_4_atlas_campaign.py) aplica o BPS depois de Moon-Dream, confere os hashes, reconstrói os scripts e compara cada arquivo com a cópia da raiz de `roms/`. Essa etapa dispensa o compilador ARM. A publicação no Pages depende do merge e do fluxo de implantação.
