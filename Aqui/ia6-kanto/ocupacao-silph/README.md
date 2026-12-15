# IA 6 · Saffron e Silph · caso 15 do #234

[Normal e Hard](../../../roms/README.md) · [Montagem e hashes](../../../mods/hoenn/gen1-4-ocupacao-silph/README.md) · [Provas Normal](Normal.zip) · [Provas Hard](Hard.zip) · [Requisitos do #236](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/236)

Na mesma rua, a Equipe Rocket agora aparece somente enquanto é possível desafiar Giovanni e a Silph continua ocupada. A vitória traz os civis de volta. Se faltar uma missão, conquistar a sexta insígnia de Kanto por si só não inicia a crise.

| Saffron 37.10, (24,16) | Normal | Hard |
| --- | --- | --- |
| #233, cinco de Kanto, guardas antecipados | ![Normal antiga](Normal/legado-rua-base.png) | ![Hard antiga](Hard/legado-rua-base.png) |
| Cinco de Kanto, antes da crise | ![Normal antes](Normal/antes-area-1.png) | ![Hard antes](Hard/antes-area-1.png) |
| Seis de Kanto e requisitos completos | ![Normal durante](Normal/durante-area-1.png) | ![Hard durante](Hard/durante-area-1.png) |
| Após Giovanni | ![Normal depois](Normal/depois-area-1.png) | ![Hard depois](Hard/depois-area-1.png) |

## O que foi verificado em cada edição

| Teste | Resultado |
| --- | --- |
| [Nove fases da IA 1](../../alerta-visual-234/ia1/pos-240/saffron.py) | O #233 falhou em seis e a correção passou nas nove antes e depois de SAVE, reinício e Continue. Inclui zero, seis mistas, cinco de Kanto, seis sem Celadon, sem a missão ou sem Fuji, duas ordens válidas e vitória. São cópias com pré-requisitos preparados e um save de conclusão. |
| [Entrada a pé](../chamada-portos/entrada.py) | O controle de presença rejeitou oito das doze aproximações do #233. No par novo, os doze saves nas ordens A e B, incluindo os dois lados do resgate, chegaram ao saguão em (8,20) com controle livre. |
| [Cidade](rua.py) | Seis enquadramentos por fase cobriram todos os oito guardas e seis civis, sem ID duplicado. Conferidas falas civis e o guarda ao lado da entrada. A travessia de (10,27) até (56,27) contorna a Silph pelo sul. Foram 58 passos em cada sentido com SAVE e reinício no lado leste. A chamada do PokéNav foi atendida. |
| [Saves antigos e prédio](visita.py) | Em baterias gravadas no #233 na rua, na recepção e junto ao Cartão, o Continue troca os atores, preserva o avanço e devolve a bateria do 5º andar ao saguão. A entrada e a saída, a escada e o elevador foram acionados a pé. O posicionamento direto nos demais andares também exigiu retorno. Os dez andares superiores e o elevador não expuseram personagens ou itens interativos antes da hora. |
| [Missão](continuidade.py) | Rival 1188 no 7º andar e revisita sem repetição. Cartão no 5º, saída do prédio e retorno à rua, abertura da porta no 11º, derrota real para Giovanni 1103, retorno com Cartão e porta, revanche e vitória. A derrota usa uma cópia com um membro a 1 PS. A vitória e o reinício encerraram a ocupação. |
| [Continuidade](continuidade.py) | Um save com a sétima insígnia de Kanto tinha vencido Giovanni sem passar pelo rival. As duas casas do 7º ficaram livres, sem gravar duelo. Em outro save válido para a aliança, o jogo autorizou Archie, a batalha 1548 foi vencida e a volta após Continue manteve Saffron civil. |

As situações usam mGBA sem espera em tempo real, texto FAST e posicionamento assistido entre os trechos. As interações, os combates e o SAVE usam os controles. Os resultados de insígnias e de Hoenn vêm de pontos distintos da campanha. Esta rodada não percorreu as 24 insígnias do zero nem todo o labirinto a pé.

| Interior | Normal | Hard |
| --- | --- | --- |
| Recepção inicial | ![Recepção Normal](Normal/legado-recepcao.png) | ![Recepção Hard](Hard/legado-recepcao.png) |
| Save do #233 no 5º antes da missão | ![Retorno Normal](Normal/legado-cartao-migrado.png) | ![Retorno Hard](Hard/legado-cartao-migrado.png) |
| Rival liberado | ![Rival Normal](Normal/missao-rival-7f.png) | ![Rival Hard](Hard/missao-rival-7f.png) |
| Cartão | ![Cartão Normal](Normal/missao-cartao.png) | ![Cartão Hard](Hard/missao-cartao.png) |
| Continue no 11º após a vitória | ![11º Normal](Normal/missao-vitoria-continue.png) | ![11º Hard](Hard/missao-vitoria-continue.png) |

**Mapas completos** · [Rua Normal](Normal/predio-mapa-37-10.png) · [Rua Hard](Hard/predio-mapa-37-10.png) · [Saguão Normal](Normal/predio-mapa-35-47.png) · [Saguão Hard](Hard/predio-mapa-35-47.png). Os ZIPs contêm os 13 terrenos por edição em `predio/mapa-*.png`, reconstruídos pelos blocos da ROM e pelas paletas e gráficos carregados no emulador. Os quadros de jogo mostram os atores. Os JSONs incluem posições, comandos e hashes dos saves. Não há baterias nem cartuchos nos ZIPs.

## Repetir

Na raiz, com Python 3.11, Pillow, libmgba-dev e o [par do #233](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/tree/765604572fd8a7bf7ddda0ead4de49df75f917fc/roms) em `/tmp/par233`, use pastas vazias.

```sh
P=Aqui/ia6-kanto/ocupacao-silph
Q=Aqui/ia6-kanto/chamada-portos
T=Aqui/alerta-visual-234/ia1/pos-240/saffron.py
D=/tmp/provas236
B=/tmp/ponte236.so
cc -shared -fPIC -O2 Aqui/provas-ia2-gen1-4/rodada-144/bridge_campo.c -lmgba -o "$B"
for ed in Normal Hard; do
  nome="Pokemon-Journey-Gen1-4-$ed.gba"
  python3 -B "$T" "$ed" "$B" /tmp/neg236 --candidata "/tmp/par233/$nome" || test -f "/tmp/neg236/$ed.json"
  python3 -B "$T" "$ed" "$B" "$D/fases" --candidata "roms/$nome"
  python3 -B "$Q/entrada.py" "$B" /tmp/par233 "$D/anterior" "$ed"
  python3 -B "$Q/entrada.py" "$B" roms "$D/porta" "$ed"
  python3 -B "$P/visita.py" "$B" /tmp/par233 roms "$D" "$ed"
  python3 -B "$P/continuidade.py" "$B" roms "$D" "$ed"
  python3 -B "$P/rua.py" "$B" roms "$D" "$ed"
done
python3 -B "$Q/ocupacao.py" "$D/anterior"  # Deve rejeitar oito situações por edição.
python3 -B "$Q/ocupacao.py" "$D/porta"
python3 -B "$P/arquivar.py" "$D" /tmp/neg236
python3 -B -m unittest discover -s tools/hoenn -p 'test_gen1_4_ocupacao_silph.py'
```

A [auditoria automatizada](../../../tools/hoenn/test_gen1_4_ocupacao_silph.py) confere quais fases falharam no #233, o novo par e as sequências de jogo. O #238 continua aberto para a presença do rival entre locais distintos. A [Torre e Four Island](../torre-four/README.md) receberam uma correção na etapa seguinte da IA 6. A IA 2 mantém a revisão visual da rua. A IA 1 [conferiu o par e o Atlas publicados no #245](../../alerta-visual-234/ia1/v13/publicacao-245.json).
