# Gen 1–4 · Praia ao redor das cavernas

Candidata da IA 4 para as duas edições do [#210](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/pull/210), com Surf v12, pesca e casas de Sevii. A posição de cada porta, seu destino, os eventos e o mar ficam iguais. Há pelo menos duas casas de praia ao redor de cada formação, inclusive nos cantos noroeste e nordeste.

| Patch | SHA-256 da entrada | SHA-256 do resultado |
| --- | --- | --- |
| [Normal](Normal.bps) | `03ff6b09761377b9cabb92402a733b8ec349f25430c85e170d7f44bf722ab29e` | `d881a8d5ceb1d9fa47528ab699b85d698c8b931dbeb3b7fc8b06d7435b43483c` |
| [Hard](Hard.bps) | `c2326a1d85ec7b32cb9f8753e23f46405cbe4e9fed4ae0f19ee88228f30381d9` | `73432616019066ac898365323a40ed2cbc890ab3249c036df6eb832316061fb7` |

## Como jogar com a correção

1. Faça uma cópia do GBA e do arquivo de bateria `.sav` da mesma edição. Confira o hash da entrada. Aplique apenas o BPS correspondente à sua edição, por exemplo com Floating IPS.
2. Confira o hash do resultado. Abra a cópia corrigida com a cópia do save e use **Continue** no menu do jogo. Um estado instantâneo do emulador conserva a imagem antiga na memória.
3. Na ilha 92.36, contorne a caverna pelos dois lados. Dá para passar atrás da montanha e chegar ao mar pelo norte. A porta ainda leva à Moon-Dream Cave.

A mudança da entrada para a costa de Lavender continua em teste separado no [#207](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/pull/207). Os BPS acima mantêm a geografia da campanha do #210 e não incluem a cena experimental 99.1. O player público segue sob responsabilidade da IA 1.

## Integração

O [montador](fachadas.py) recebe uma pasta com `Normal.gba` e `Hard.gba` do #210. Use outra pasta para os resultados. É preciso ter Python 3.11 ou superior e `arm-none-eabi-as` e `arm-none-eabi-objcopy` no PATH.

```sh
python3 mods/hoenn/gen1-4-fachadas/fachadas.py "$BASE210" "$DESTINO"
```

O [manifesto](manifest.json) lista mapas, portas, quantidade de blocos e hashes. O montador rejeita uma origem diferente, verifica o espaço livre e reaplica cada BPS para comparar o resultado inteiro. O novo trecho em `0x4EE400` recebe a chamada de `0x151292` e encadeia a rotina anterior em `0x4E9F80`. Em cada uma das 18 ilhas estáticas ele descarta a vista antiga ao carregar a bateria. Os objetos e a posição do jogador ficam no save.

[Comparações, controles negativos e reprodução no mGBA](../../../Aqui/provas-gen1-4/ia4/fachadas/README.md)
