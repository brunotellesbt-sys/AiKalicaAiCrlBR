# Protagonista, costa e pós-jogo na mesma ROM Gen 1–4

Este lote reúne a persistência do protagonista do #150, os cinco recifes e os dois portos do #147 e os reparos da prisão Galactic, do S.S. Tidal e do acesso ao PWT do #151. A base do #150 já incorpora Phione, Frontier e a Pokédex. Cada BPS tem 48.028 bytes. [Normal.bps](Normal.bps) · [Hard.bps](Hard.bps) · [SHA-256 das bases, patches e candidatas](validation.json)

## Montar as duas candidatas

Na raiz do repositório, os três comandos abaixo produzem as duas ROMs testadas. O primeiro reconstrói as bases de protagonista do #150. Quem já tem essas bases pode usá-las diretamente nos dois comandos seguintes.

```sh
python3 tools/hoenn/verify_persistent_avatar.py --output bases-avatar
python3 mods/hoenn/avatar-coast-campaign/build.py bases-avatar/Pokemon-Journey-Gen1-4-Normal.gba Candidata-Normal.gba
python3 mods/hoenn/avatar-coast-campaign/build.py bases-avatar/Pokemon-Journey-Gen1-4-Hard.gba Candidata-Hard.gba
```

A opção `--rebuild` recompila o renderizador de recifes e a iluminação e reaplica os reparos de campanha sobre os endereços da base de protagonista. As duas saídas dessa opção coincidiram byte a byte com as saídas dos BPS usando GNU Arm GCC 12.2.1 e binutils 2.40. O preparador também conferiu os hashes dos 17 intervalos aprovados do Atlas em ambas as ROMs.

| Gen 1–4 | SHA-256 do arquivo GBA entregue |
| --- | --- |
| Normal | `7165c982f373a9d2ee3227cd322e391ecb3192d60e2a0c93a907fd8bb1e07ca8` |
| Hard | `f7337e4b346f1e3fdf0ee79eda4167720ce95da634e78da1b0e9cf9263c3fd59` |

## O que foi jogado nesses hashes

Usei mGBA 0.10.5 em avanço rápido, com cópias das baterias de origem e uma sessão nova para cada Continue. As coordenadas, os hashes das baterias e as leituras por edição estão nos [resultados](provas/resultados.json).

| Percurso | Resultado na Normal e na Hard |
| --- | --- |
| Protagonista | Usei os quatro saves do #150 em que a variável antiga diverge da escolha no perfil. O Continue restaurou Red, Leaf, Brendan e May em cada edição. Os seis saves recuperados da campanha de Red também retomaram com o mapa, a posição e as insígnias esperadas. |
| Cinco recifes e dois portos | Comparei a candidata e a ROM costeira #147 nas divisas de Coast02, 03, 21, 23 e 25 e nos portos de Birth Island e Navel Rock. Para cada divisa preparei em uma cópia do save da costa o ponto de Continue junto à borda. Atravessei e voltei pelos controles. Comparei 27 recortes RGB na aproximação, 27 na margem oposta e 27 no retorno, com o mesmo relógio e as mesmas entradas em ambas as ROMs. Os 81 recortes coincidiram em cada uma das sete divisas de cada edição. [Pontos de referência da IA 3](../../../Aqui/provas-gen1-4/ia3/recifes-frontier/) |
| Prisão Galactic | As três celas estavam fechadas antes do desfecho. Após a vitória, caminhei aos três centros. Gravei Red na cela leste, reiniciei o emulador e voltei a caminhar. [Save Normal](provas/normal-cela-red.sav) · [Save Hard](provas/hard-cela-red.sav) |
| S.S. Tidal e PWT | Parti do balcão de Lilycove com o bilhete e sem o registro de Scott. Encontrei Scott no navio, usei a cabine e gravei em Slateport. Após Continue viajei à Frontier, atravessei a praça e a recepção e cheguei ao PWT pelo Battle Dome. Gravei no PWT e confirmei o movimento e o registro de Scott em outra sessão. [Save Normal](provas/normal-pwt.sav) · [Save Hard](provas/hard-pwt.sav) |

O ELF de referência é o da base de protagonista. Os reparos costeiros e de campanha são aplicados depois da ligação do jogo. O capítulo de Porygon e Arceus do #153 chegou durante a montagem e tem como entrada a ROM do #141. Seu porte, o aceite da candidata final e a publicação no player seguem no trabalho da IA 1. [Manifesto do protagonista](../persistent-avatar/validation.json) · [Capítulo do #153](../porygon-prayer/README.md) · [Registro da integração](../../../Aqui/IA1-INTEGRACAO-GEN1-4.md)
