# IA 2 · Da quinta insígnia até a crise climática

Em quatro partidas de Hoenn, o ginásio de Petalburg repetia o tutorial de Wally quando já era hora de enfrentar Norman. Em Mossdeep, Steven falava sem aparecer na própria casa. A [correção candidata](../../../mods/hoenn/gen1-4-norman/README.md) resolveu os dois casos na Normal e na Hard.

[Partidas Normal](Normal.zip) · [Partidas Hard](Hard.zip) · [Combates](batalhas.tsv) · [SHA-256](SHA256SUMS)

## O que mudou para o jogador

| Situação | Antes | Com a correção |
| --- | --- | --- |
| Petalburg, após derrotar Matt com 18 insígnias | ![Wally repete a captura de Ralts](telas/repeticao-demonstracao.png) | ![Norman inicia o combate com Spinda](telas/norman-lider-4-1-luta.png) |
| Primeira visita à casa após o Centro Espacial | ![Fala de Steven em uma sala vazia](telas/invisivel-conversa.png) | ![Steven diante do protagonista](telas/casa-conversa.png) |

As imagens são da Hard A. Cada comparação usa duas cópias do mesmo SAVE. Em Petalburg, a vitória dá a 19ª insígnia e leva à casa da família de Wally. Na volta com 23 insígnias, Norman já consta como vencido. Em Mossdeep, Steven fica fora de casa durante a invasão. Após a dupla, ele se aproxima, conversa, volta à mesa e continua lá quando o jogador reabre a partida. Depois que Kyogre escapa, a casa fica vazia de novo. A equipe já tinha um Dive na bolsa e terminou a conversa com uma cópia.

| Dupla com Steven | Casa após Continue | Aliança com Giovanni | Próxima missão |
| --- | --- | --- | --- |
| ![Metang ao lado de Swampert](telas/dupla-dupla-luta.png) | ![Steven junto à mesa](telas/casa-dive-continue.png) | ![Nidoking ao lado de Swampert](telas/alianca-archie-luta.png) | ![O guia explica a ausência dos líderes](telas/clima-guia-proxima.png) |

## Quatro sequências sem troca de partida

Cada linha começa com uma cópia do [mesmo SAVE de cinco insígnias](../campanha-sete/FieryPath-Eren2-5.sav). Cada etapa usa a gravação deixada pela anterior, inclusive nas derrotas. As trocas de versão da ROM estão na tabela de reprodução.

| Edição e ordem | Vitórias | Derrotas | SAVE e Continue | Portas bloqueadas e reabertas |
| --- | ---: | ---: | ---: | ---: |
| Normal A | 84 | 1 | 88 | 4 |
| Normal B | 84 | 2 | 89 | 4 |
| Hard A | 84 | 2 | 89 | 4 |
| Hard B | 84 | 7 | 94 | 4 |
| **Total** | **336** | **12** | **360** | **16** |

A planilha agrupa a sequência de dois recrutas no museu e a de três no Centro Espacial. Cada confronto em dupla conta como uma batalha. As 48 gravações de controle ficam fora dos totais da campanha. Bugsy causou seis derrotas, Oak cinco e Karen uma. Quatro das seis contra Bugsy vieram da mesma partida Hard B, com cinco insígnias.

| Marco | Ordem A | Ordem B |
| --- | --- | --- |
| 5 a 11 | Morty → Slateport → Candice → Bugsy → Clair → Karen → One Island → Oak | Bugsy → Vermilion → Candice → Karen → Clair → Morty → Lavender → Oak |
| 12 e 13 | Monte Lua e Brock → carta da Devon, museu, Mt. Chimney e Brawly | Devon, museu, Mt. Chimney e Brawly → Monte Lua e Brock |
| 14 e 15 | Flannery → cassino e Instituto do Clima → Vermilion → Winona | Flannery → cassino e Instituto do Clima → Slateport → Winona |
| 16 a 18 | Cerulean, ponte e Giovanni → Misty → Surge → esconderijo Magma → Lavender → Juan | Cerulean, ponte e Giovanni → Surge → Misty → esconderijo Magma → One Island → Juan |
| 19 | Roubo do submarino, Matt, Norman e reencontro em Pallet | Mesma sequência |
| 20 e 21 | Torre de Lavender, resgate de Fuji, 19 recrutas de Kanto → Erika → Koga | Torre de Lavender, resgate de Fuji, 19 recrutas de Kanto → Koga → Erika |
| 22 e 23 | Cartão, porta e Giovanni na Silph → Sabrina → Blue | Silph → Blue → Sabrina |
| Ainda com 23 | Petalburg, Centro Espacial, casa de Steven, caverna submarina, Rota 128 e guia de Mossdeep | Mesma sequência |

Os primeiros encontros de Eren e Luffy já estavam gravados. Eren voltou com 5, 13 e 20 insígnias e Luffy com 7, 11 e 15. A porta foi testada antes e depois de cada duelo de porto, com 6, 10, 14 e 17. Os três reencontros aconteceram em Pallet, na Rota 107 e na Rota 19 com 19, 20 e 21. As séries chegaram ao mesmo resultado de 7/8/8 insígnias, quatro portos e três reencontros. O SAVE para continuar é `A/clima/clima.sav` ou `B/clima/clima.sav` dentro do ZIP da edição. A porta da 24ª insígnia ainda direciona o jogador à crise climática.

## Como interpretar os resultados

Usei mGBA 0.10.5 sem limite de velocidade e texto FAST. O [diário](../../IA2-DIARIO-GEN1-4.md) descreve os atalhos herdados do SAVE, incluindo Master Balls e 16 Rare Candies depois de Wattson. Marshtomp começa no nível 33 com Paras 4, Gulpin 10, Venonat 6, Ekans 8 e Drifloon 9. O grupo tem níveis muito diferentes. A amostra mede progressão e retomada. Para avaliar dificuldade ainda é necessário repetir com uma equipe de níveis próximos.

Os deslocamentos longos e a aproximação de líderes, gatilhos e NPCs usam posicionamento assistido. Os comandos do emulador acionam portas, cenas, batalhas, cura, gravação e Continue. O teste preserva a equipe, os itens, as insígnias e as variáveis que o jogo gravou. A entrada física de todos os mapas, o mergulho até a caverna, o início de cada protagonista, a 24ª insígnia, as Ligas e o pós-jogo seguem fora desta sequência.

## Reprodução

Na raiz do repositório, com Python 3.11 e Pillow, a conferência dos ZIPs dispensa a ROM. O verificador cruza os SHA-256 de origem e da edição, os setores da bateria, os IDs dos treinadores, as alterações esperadas de progresso e o Continue. A cópia anterior de cada gravação tem de coincidir com os 15 setores da última gravação ativa e o contador precisa avançar uma unidade. Cada `resultado.json` inclui entradas de controle, posicionamentos e capturas.

```sh
pasta=Aqui/provas-ia2-gen1-4/campanha-v11
python3 "$pasta/verificar_v11.py"
(cd "$pasta" && sha256sum -c SHA256SUMS)
```

Para repetir o jogo, use [a montagem de cada edição](../../../mods/hoenn/gen1-4-norman/README.md) e libmgba-dev. Os nomes abaixo correspondem ao argumento `stage` do programa. A ordem de `lua` e `devon` se inverte na rota B.

| ROM | Etapas em ordem | Controles independentes |
| --- | --- | --- |
| #188 | `inicio lua devon eren cassino tempo kanto magma submarino` | `repeticao` |
| #188 com Norman isolado | `norman rival torre cidades tunel oeste rotas vinte vinteum silph kanto8` | `primeira antiga vencido` apenas em A |
| #192 sem a correção | — | `invisivel` |
| #192 com Norman e Steven | `revisita centro dupla casa alianca` | `junta brawly flannery casa-antes casa-depois` |
| #195 sobre o #192 com Norman e Steven | `clima` | `pai visita` |
| #195 e #196 sobre o #192 com Norman e Steven | — | `lava petalburg steven` apenas em A |

Para repetir só a cena da casa na versão com a oficina, extraia o SAVE da dupla em uma pasta temporária. O exemplo usa a Hard com hash iniciado por `bc621e74`. Para repetir tudo, use as etapas na ordem da tabela e mantenha o mesmo diretório de saída.

```sh
set -eu
base=Aqui/provas-ia2-gen1-4
pasta=$base/campanha-v11
destino=$(mktemp -d)
cc -O2 -shared -fPIC "$base/rodada-144/bridge_campo.c" -lmgba -o "$destino/campo.so"
mkdir -p "$destino/Hard-A/dupla"
unzip -p "$pasta/Hard.zip" A/dupla/dupla.sav > "$destino/Hard-A/dupla/dupla.sav"
python3 "$pasta/seguir.py" Hard A visita /tmp/oficina/Hard.gba "$destino/campo.so" "$destino"
```
