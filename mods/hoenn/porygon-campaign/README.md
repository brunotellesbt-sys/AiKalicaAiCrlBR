# Porygon e Arceus na campanha integrada Gen 1–4

A candidata reúne o capítulo de Porygon e Arceus do #153 com o protagonista, a costa e o pós-jogo do #154. Depois de concluir a Galactic, fale com o paciente do Centro Pokémon de Sootopolis e examine a impressora na ponta direita do balcão. O jogo reconhece quem já capturou Arceus. [Roteiro e controles](../porygon-prayer/README.md)

## Montar a ROM

Na raiz do repositório, execute o comando da edição desejada. O instalador aplica as camadas na ordem e confere a ROM final pelo SHA-256.

```sh
python3 mods/hoenn/porygon-prayer/install.py --integrada roms/Pokemon-Journey-Gen1-4-Normal.gba Campanha-Normal.gba
python3 mods/hoenn/porygon-prayer/install.py --integrada roms/Pokemon-Journey-Gen1-4-Hard.gba Campanha-Hard.gba
```

Quem já tem a candidata do #154 pode usá-la no mesmo comando ou aplicar o BPS da sua edição. Para recompilar o capítulo diretamente nessa base, execute `python3 mods/hoenn/porygon-prayer/build.py BASE-154.gba SAIDA.gba` com o montador GNU instalado. O instalador e a recompilação produziram os mesmos bytes nas duas edições. [BPS Normal](Normal.bps) · [BPS Hard](Hard.bps)

| Edição | SHA-256 do GBA |
| --- | --- |
| Normal | `7c04ba73375454fff65d07d11ee07404458ced2b7a79e5167e4989b0f58acbb3` |
| Hard | `2fa4a9a68e445d24101f0c467317203f9935d76f616cbd9080bd2721b6aef6d8` |

O capítulo foi montado após a ligação do motor. O manifesto identifica a revisão de partida, o ELF de referência do #150 e as fontes exatas do capítulo. Em comparação com o #154, cada ROM difere em 4.086 bytes, limitados aos ponteiros de eventos e scripts dos dois mapas e à nova área do capítulo. As quatro saídas do Centro, as cinco da caverna e os 17 intervalos do Atlas foram conferidos. [Manifesto](validation.json) · [Intervalos e resultados](provas/resultados.json)

## Percursos no mGBA

Usei o mGBA 0.10.5 em avanço rápido. Preparei a posição inicial de cada trecho em uma cópia da bateria. As interações, as caminhadas e o teclado foram executados pelos controles do jogo.

| Caso | Resultado nas duas edições |
| --- | --- |
| Antes do desfecho Galactic | A impressora manteve a missão bloqueada, e o primeiro Porygon ficou ausente da caverna. |
| Depois da Galactic, com e sem captura anterior | Joguei até o epílogo nas duas situações, testei uma nota errada e salvei e reiniciei nas memórias, no teclado e no final. O protagonista foi preservado. Arceus continuou disponível na câmara original quando ainda podia ser capturado. |
| Saves da versão anterior do capítulo (#153) | O save da primeira nota permitiu concluir o teclado e reabrir o epílogo. O save já concluído manteve a anotação na caverna. |
| Saves de pós-jogo do #154 | Red voltou a andar ao reabrir a cela Galactic. No PWT, o personagem voltou a andar e o jogo preservou o encontro com Scott. |

Os saves de epílogo abaixo vêm do percurso em que Arceus ainda está disponível. [Save Normal](provas/normal-epilogo.sav) · [Save Hard](provas/hard-epilogo.sav) · [Provas por edição](provas/resultados.json)

No Chromium, o player local com o núcleo mGBA do repositório carregou as duas ROMs acima. A Normal executou 381 quadros e a Hard, 380. O emulador exportou um estado de 528.472 bytes por edição. A publicação no Pages faz parte do terceiro lote.
