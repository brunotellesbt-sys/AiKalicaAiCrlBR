# Famílias da Gen 1–4 · Provas do #398

[Guia do jogador e galeria](../../docs/design/familias-385/README.md) · [Passagem da IA A no #385](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/385#issuecomment-8263709940) · [Camada e hashes](../../mods/hoenn/gen1-4-familias-385/manifest.json)

Esta etapa documenta o commit `1e5bd2d`. Na [etapa seguinte do mesmo PR](../fosseis-hisui/README.md), Seafoam passa a oferecer Sneasel comum e a forma de Hisui depende do Talon Fossil.

## O que foi conferido

Cada edição tem **49 casos na camada de famílias e 12 na base**, usando uma cópia independente de `prisao/dezoito.sav` da [bateria de estabilidade](../estabilidade-c/). Os ZIPs preservam PNGs de 240 × 160, controles, estado da equipe, inventário e a bateria final de 128 KiB. As equipes e os itens iniciais foram preparados em RAM para isolar cada regra.

| Versão e casos por edição | Normal | Hard |
|---|---|---|
| #398 · 40 evoluções e controles | [ZIP](Normal.zip) | [ZIP](Hard.zip) |
| #398 · 6 equipes com quatro golpes | [ZIP](completos-Normal.zip) | [ZIP](completos-Hard.zip) |
| #398 · 3 capturas selvagens | [ZIP](campo-Normal.zip) | [ZIP](campo-Hard.zip) |
| #396 · 10 comparações de evolução | [ZIP](base-Normal.zip) | [ZIP](base-Hard.zip) |
| #396 · 2 comparações de Surf | [ZIP](base-campo-Normal.zip) | [ZIP](base-campo-Hard.zip) |

**Menu e golpes.** A prova usa Rare Candy ou a pedra pelo menu. Inclui controles de nível, horário, espécie, amizade e itens incompatíveis. Nos seis casos adicionais o jogo cria os quatro golpes iniciais e o piloto seleciona qual esquecer. Stantler manteve Take Down e Psyshield Bash. Annihilape manteve Rage Fist e Shadow Punch. Girafarig, Qwilfish de Hisui e os dois Dunsparce mantiveram os golpes que habilitam a evolução.

**Dudunsparce.** O jogo gerou Dunsparce até obter as duas classes de personalidade. A forma com três segmentos tem PID divisível por 100. A de dois tem resto diferente de zero. O piloto não escreveu o PID nem a forma final. Os [resumos originais](resumos/) vieram da reabertura dessas quatro baterias.

**Campo.** O piloto posicionou o jogador já em Surf ou a pé, preparou Swampert, uma Master Ball, a faixa de zero a cinco insígnias e Repel desligado. A sequência aleatória começou no estado do monitor de estabilidade. Escolhemos esperas iniciais de 2, 8 e 2 quadros para reproduzir os encontros. A partir daí, só comandos de controle. O jogo sorteou a espécie em cada percurso, abriu a batalha e registrou a captura. As provas mostram que as formas estão disponíveis, sem estimar frequências ou simular a jornada desde a primeira insígnia.

| Mapa | Início e direção | #396 | #398 |
|---|---|---|---|
| Rota 111 · 0.26 | (8,108) sul, Surf | Wooper | Wooper de Paldea |
| Water Labyrinth · 37.51 | (36,10) sul, Surf | Corsola | Corsola de Galar |
| Seafoam 1F · 35.83 | (18,11) sul, a pé | Sem comparação | Sneasel de Hisui |

A [regressão](../../tools/hoenn/test_gen1_4_familias_385.py) aplica `verify_case` aos 104 casos de evolução e `verify_flash` às 122 baterias, incluindo as dez capturas. Confere hashes, slot anterior, integridade da equipe, itens, identificação das formas e comandos entre as duas versões de Surf.

## Estabilidade e mapas

- [Normal](estabilidade/Normal.json) e [Hard](estabilidade/Hard.json) · 20 percursos de estabilidade, Mirage Tower e sessão combinada com dez vitórias em cada edição.
- Habitats na [Normal](estabilidade/habitats-Normal.json) e na [Hard](estabilidade/habitats-Hard.json) · 108 trajetos em cada edição. Um treinador da Lost Cave interrompeu a primeira passagem da Hard. A etapa de deslocamento agora inicializa a sequência aleatória como as outras etapas. Mantivemos os trajetos e as verificações de controle, posição e Surf.
- Porymap · 11.741 arquivos conferidos, com 2.127 mapas, 1.751 layouts e 10.688 eventos. O pacote não precisou de alterações.

## Repetição

Execute na raiz da revisão `1e5bd2d` do #398 com Python, Pillow e libmgba-dev. Use pastas de saída novas. Para comparar com o #396, coloque as duas ROMs de `11d4071` em `/tmp/base-396` com os nomes publicados. Os arquivos em `roms/` devem corresponder ao manifesto do #398.

```sh
cc -O2 -shared -fPIC tools/rom_hacks/mgba_bridge.c -lmgba -o /tmp/mgba.so
d=Aqui/familias-a-385
for ed in Normal Hard; do
  python3 "$d/jogar.py" "$ed" /tmp/mgba.so /tmp/provas-398/menu
  python3 "$d/completos.py" "$ed" /tmp/mgba.so /tmp/provas-398/completos
  python3 "$d/capturas.py" "$ed" /tmp/mgba.so /tmp/provas-398/campo
  python3 "$d/anterior.py" "$ed" /tmp/mgba.so /tmp/provas-398/base --roms /tmp/base-396
  python3 "$d/surf_anterior.py" "$ed" /tmp/mgba.so /tmp/provas-398/base-campo --roms /tmp/base-396
  python3 "$d/formas.py" "$ed" /tmp/mgba.so /tmp/provas-398/resumos
done
python3 -B -m unittest discover -s tools/hoenn -p 'test_gen1_4_*385.py'
python3 -B tools/hoenn/gen1_4_downloads.py
python3 -B tools/porymap/migrar.py conferir
```

[formas.py](formas.py) lê as baterias nos ZIPs de quatro golpes publicados aqui. [galeria.py](galeria.py) recompõe as imagens da documentação a partir dos ZIPs e resumos desta pasta usando o [gerador do #319](../../tools/antes_depois.py).
