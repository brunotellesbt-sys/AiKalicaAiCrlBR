# Gen 1–4 · Praias e escadas das cavernas

A candidata da IA 4 reúne as [praias das 18 ilhas do #213](../gen1-4-fachadas/README.md) e os [14 vestíbulos revistos](../../../Aqui/provas-gen1-4/ia4/vestibulos/README.md). O piso claro que continuava atrás da área bloqueada deu lugar a uma borda de rocha em sombra. A escada de saída recebeu mais contraste. As salas, as espécies disponíveis e os locais de entrada permanecem os mesmos.

## Como aplicar

1. Guarde uma cópia do GBA e da bateria `.sav`. Use a ROM de mesma edição do [#210](../gen1-4-varas-sevii/README.md), com pesca e casas de Sevii. Confira o SHA-256 da entrada no [manifesto](manifest.json).
2. Aplique **apenas um** dos BPS abaixo sobre a base do #210. O pacote já contém o #213. Se você já testou as praias, use de novo a entrada do #210 para gerar o GBA com as duas mudanças.
3. Abra a cópia corrigida com o save de mesmo nome e use **Continue** no menu do jogo. O emulador pode trazer os blocos antigos de volta se você carregar um estado instantâneo.

| Patch | Entrada do #210 | SHA-256 do resultado |
| --- | --- | --- |
| [Normal](Normal.bps) | `03ff6b09…` | `f67d22183d3a4dc1bd4bc68ac40cd1bad84d32af8767f40ebb06a4def3e7b559` |
| [Hard](Hard.bps) | `c2326a1d…` | `fa4d5a126957afbf106de8dbd1cb397847f8bec2485d4166fff3e50d5a5a3ee0` |

A Moon-Dream Cave continua na ilha 92.36. A costa ao norte de Lavender é um ensaio da IA 4 separado dos BPS. A integração da geografia fica com a IA 3 e a publicação com a IA 1.

## Para integrar

O [montador](vestibulos.py) valida a base do #210, aplica o patch de praias da mesma edição e chama `transform`. Se a composição já contiver o #213, use apenas essa função sobre os bytes da composição. O montador verifica a rotina em `0x4EE400` e a região livre antes da costa experimental em `0x4EF000`. O [verificador](../../../Aqui/provas-gen1-4/ia4/vestibulos/conferir_bps.py) confirma que nenhum outro trecho da ROM mudou.

```sh
python3 mods/hoenn/gen1-4-vestibulos/vestibulos.py "$BASE210" "$DESTINO"
python3 Aqui/provas-gen1-4/ia4/vestibulos/conferir_bps.py "$BASE210"
```

Use duas pastas distintas, com `Normal.gba` e `Hard.gba` na primeira. São necessários Python 3.11 ou superior, Pillow e binutils ARM. [Desenho, comparação dos mapas e provas](../../../docs/design/ia4-vestibulos-gen1-4.md)
