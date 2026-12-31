# IA C · Evoluções especiais no mGBA

Parte do [aviso #385](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/385#issuecomment-8247705000). Base do #387, sincronizada com #388. As duas ROMs permaneceram iguais. [Guia e capturas comparadas](../../../docs/design/evolucoes-385/README.md)

| Edição | SHA-256 da ROM Gen 1–4 | SHA-256 do ZIP de provas |
|---|---|---|
| [Normal](Normal.zip) | `a8d264d82d431a97f06a706cc325b1c6ca474558c41da6f090ff4d9cb052de70` | `9be4ee7e953ce5c24835dc47c58e6978348c22906f1420997006eb3e56c8dc97` |
| [Hard](Hard.zip) | `df8927e0c3009df6fd669bb39e94b8815bfe1c2629982cb27962aa3fe86f82a3` | `70c01a08d0f1b02fd6b77953710a1606c22904bd9913becd3d0e82ef18716e59` |

## Cobertura por edição

Os testes anteriores de [seleção do destino](../../../tools/hoenn/validate_player_evolutions.py) e [uso de itens](../../../tools/hoenn/validate_item_menu_actions.py) já cobriam casos como Kadabra e Onix. Este lote confere as duas fronteiras de nível, o uso dos itens, os parceiros e o retorno depois do SAVE nos cartuchos da Galactic.

| Grupo | Casos | Resultado |
|---|---:|---|
| Nincada | 4 | Com cinco integrantes e uma Poké Ball, ganhou Shedinja. Com a equipe cheia ou somente uma Great Ball, surgiu só Ninjask. Everstone impediu ambos. |
| Mantyke | 3 | Remoraid no último espaço permitiu a evolução. Sozinho ou com Octillery, Mantyke manteve a espécie. |
| Antigas trocas sem item | 5 | As quatro espécies mantiveram a forma no 35 e evoluíram no 36. Haunter com Everstone manteve o item e a forma no 36. |
| Antigas trocas com item | 14 | O item permaneceu equipado no 29 e foi consumido na evolução no 30. Clamperl teve os dois destinos conferidos. |
| Sem o item ou com item incorreto | 14 | As 13 espécies chegaram ao 30 sem evoluir. Clamperl também manteve o Metal Coat no teste com item errado. |

Cada ZIP reúne 40 baterias de 128 KiB, 40 registros de botões e 99 PNGs nativos. Em cada edição houve 59 subidas de nível, 22 animações de evolução e 40 reinícios. Em `resultado.json`, `usos` contém o estado após cada confirmação. Nos 19 casos com dois doces, `limite.png` registra o nível imediatamente anterior à evolução.

## Procedimento e limites

1. Em cópias independentes de `prisao/dezoito.sav` da [campanha](../README.md), preparar os Pokémon com `ScriptGiveMon` e os itens em RAM. A equipe e a mochila originais só servem como ponto de partida. Os saves finais são material de teste.
2. Abrir os menus da equipe e da mochila. Usar Rare Candy no primeiro Pokémon, confirmar as mensagens e observar a tarefa nativa de evolução. Depois da preparação, o roteiro usa os botões do emulador. A espécie final, o nível e a quantidade consumida vêm do jogo.
3. Voltar ao campo, salvar pelo menu, encerrar o núcleo e usar Continue. Comparar os Pokémon, os itens e os cinco bolsos. A [regressão](../../../tools/hoenn/test_gen1_4_evolucoes_385.py) confere os dois slots da Flash, os registros dos Pokémon e as condições de evolução nas ROMs. O teste também exige a rejeição de uma bola não debitada e de um item consumido antes da hora.
4. O lote cobre as subidas pelos doces. Ficam fora as compras, a obtenção dos Pokémon durante a história, as subidas por experiência de batalha e os demais métodos, como beleza, amizade, horário e golpes conhecidos.

## Reprodução

Na raiz, para conferir os arquivos arquivados e as tabelas atuais, execute `python3 -BS tools/hoenn/test_gen1_4_evolucoes_385.py`. Para repetir as partidas com mGBA e Pillow, use as ROMs dos hashes acima em `roms/` ou indique a pasta com `--roms`.

```sh
cc -O2 -shared -fPIC tools/rom_hacks/mgba_bridge.c -lmgba -o /tmp/mgba.so
for ed in Normal Hard; do
  python3 Aqui/estabilidade-c/evolucoes/jogar_evolucoes.py "$ed" /tmp/mgba.so provas
done
python3 tools/antes_depois.py nincada.png --par provas/Normal/nincada/antes.png provas/Normal/nincada/depois.png
```

Escolha uma pasta de saída nova. Para repetir um único caso, acrescente `--caso mantyke` ou outro identificador da [lista](../../../tools/hoenn/evolucoes_385.py). As demais comparações da galeria usam a pasta com o mesmo nome do PNG, sem a extensão.
