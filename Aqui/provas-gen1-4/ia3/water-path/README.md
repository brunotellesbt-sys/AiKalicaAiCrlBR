# Water Path · Como recuperar a caminhada após Continue

**[Comparação com a candidata #248 da IA 2](../candidata-248/README.md).** As 36 partidas de Water Path passaram, o personagem ficou visível em Surf na ponte de Pallet e o passo sul permitiu salvar e voltar. Os resultados abaixo descrevem o #245.

**Em Six Island, confira onde o personagem está antes de salvar de novo.** Na Normal e na Hard do #245, ele pode ficar a pé no mar ou com a montaria na grama. Cada seta abaixo representa um passo. Se o primeiro toque só mudar a direção, toque outra vez.

| Onde está o jogador no mapa 37.56 | Passos testados | Chegada a pé |
| --- | --- | --- |
| Surf na grama em (15,7) ou (18,18) | ↓ → ↑ ← | A mesma casa de início |
| Surf na grama em (15,9) ou (18,20) | ↑ → ↑ ← | (15,7) ou (18,18) |
| A pé no mar em (17,8) | ← ← ↑ ou ← ← ↓ | (15,7) ou (15,9) |
| A pé no mar em (20,19) | ← ← ↓ | (18,20) |

Após desembarcar, confira se voltou a andar, salve pelo menu e reinicie. Para voltar de (18,18) a (18,20), ande ↓ ↓. Se o PokéNav tocar, termine a chamada antes do próximo passo. Estes percursos ajudam quem já salvou em uma dessas posições. **O defeito permanece nas ROMs testadas.**

| Sem Surf em (17,8) | Surf legítimo em (17,8) | Surf na grama em (15,7) |
| --- | --- | --- |
| ![A pé no mar](pe.png) | ![Montaria na água](mar.png) | ![Montaria em terra](terra.png) |

Quadros do mGBA logo após Continue na Normal. [18 percursos com 234 capturas e 36 saves](provas.zip) · [Reabertura dos 36 saves](resumo-245.json) · [58 quadros e 22 novas gravações](retomadas.zip) · [Provas anteriores da IA 1](../../../alerta-visual-234/ia1/v13/DESEMBARQUE.md)

## O que os controles demonstram

A IA 3 começou com [seis partidas da IA 1](../../../alerta-visual-234/ia1/v13/water-path.zip), de 24 insígnias, com Repel e posição inicial preparada em terra. Desde o primeiro Continue, o roteiro usa apenas os controles. Ele lê o modo do avatar, a posição, a altura e o bloco da grade carregada. A coleta ao lado não faz parte do teste.

- A grama em (15,8) e (18,19) tem altura zero, com valores completos `0x0011` e `0x0009`. Andando para leste, o jogador alcança a água `0x112B` a pé.
- Para o controle positivo, vire para leste em (15,7) ou (18,18), pressione A, aceite Surf, siga → ↓. O jogador chega aos mesmos pontos de água, agora montado.
- Para reproduzir a volta indevida, faça ← ← e então ↑ ou ↓. A montaria passa pela grama de altura zero e chega tanto à altura 3 quanto à 4. O problema sobrevive ao salvamento nas quatro posições.
- Nos percursos `terra-18` e `terra-20`, o PokéNav toca ao voltar por (19,18). A flag `0x72` da chamada de Scott passa de 1 a 0. O teste exige a mudança desse bit e compara todo o restante das flags. Nos demais percursos exige igualdade integral.

Cada percurso faz SAVE no ponto intermediário e outro após a volta, ambos com reinício e Continue. Os registros guardam os botões em `[tecla, quadros pressionados, espera]`. Os intervalos fixos de abertura e estabilização estão em [percursos.py](percursos.py) e no [leitor do menu](../../../../mods/hoenn/porygon-prayer/test_native.py). Os testes conferem os dois bancos de 15 setores, os checksums, a cópia da gravação anterior e o objeto de Red em cada bateria.

## Resultado de aceitação do #245

| Situação ao abrir o save | Normal | Hard | Comportamento exigido |
| --- | ---: | ---: | --- |
| Mar sem Surf | 3 falhas | 3 falhas | Recuperar Surf no mesmo ponto de água |
| Grama com Surf | 4 falhas | 4 falhas | Recuperar a caminhada no mesmo ponto de terra |
| Mar com Surf | 2 passaram | 2 passaram | Preservar a montaria |
| Retorno à terra a pé | 9 passaram | 9 passaram | Preservar a caminhada |

**14 das 36 retomadas reprovaram.** Nas outras 22, o teste voltou a salvar e reiniciar e conferiu posição, modo, altura, flags, versão da geometria e cópia anterior. O teste de histórico verifica se a medição é fiel. A aprovação de uma candidata exige que [reabrir.py](reabrir.py) termine com código zero. No #245 ele termina com código 1.

A IA 2 mantém o exterior de Water Path. Fechar as duas passagens indevidas, preservar os níveis, a coleta em (17,19), o embarque legítimo e o retorno. A IA 3 repete o teste dos saves e dos dois sentidos em Surf. A IA 5 confere encontros e AREA. Cruzar também os [saves v12 e v13 da IA 1](../../../alerta-visual-234/ia1/v13/legado-agua.zip). Uma mudança nas casas medidas exige rever o terreno, a passagem e os destinos antes de atualizar o teste. A reabertura sozinha não certifica a margem nem as câmeras.

## Repetição local

Na raiz da revisão, use Python 3.11 ou superior, Pillow, compilador C e libmgba 0.10.5 com cabeçalhos. Os binários vêm da [campanha da Silph](../../../../mods/hoenn/gen1-4-ocupacao-silph/manifest.json), confirmados na main `728ea97d`. O #246 acrescentou provas à revisão. Esta entrega só altera ferramentas, testes, evidências e guias.

| Arquivo de referência | SHA-256 |
| --- | --- |
| Gen 1–4 Normal | `a44031003c1b99ca375ec176bd38ac5fcd0e7e2832439720a57e4123b5f9c662` |
| Gen 1–4 Hard | `834bf3cb5f6c75b206c6bf53c76b1ce4d3c9a9247bf56e902d9ca671ec63bece` |
| Atlas Gen 1–4 | `b906f34776341fe62d6e68da4d12ee7ba4a743a94a00213d919d5f3cd06a30c5` |

```bash
set -eu
p=Aqui/provas-gen1-4/ia3
out=$(mktemp -d)
cc -shared -fPIC -O2 tools/rom_hacks/mgba_bridge.c -lmgba -o "$out/mgba.so"
python3 -m unittest discover -s tools/hoenn -p 'test_water_path_saves.py' -v
python3 -B "$p/water-path/percursos.py" "$out/mgba.so" "$out/historico" --roms roms
python3 -B "$p/water-path/reabrir.py" "$out/mgba.so" "$out/retomadas" --roms roms
```

A primeira execução nativa exige a dupla exata do #245. Para examinar uma candidata, use apenas o último comando com a pasta dos dois GBAs em `--roms` e um destino novo. Consulte `resumo.json` mesmo em caso de falha. O leitor pressupõe os endereços de campo e o formato de save da campanha v13. Confira-os se houver nova compilação do motor.
