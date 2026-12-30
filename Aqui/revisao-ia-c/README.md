# IA C · Saffron, rival e 24 acessos

[Aviso #363](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/363) · [Galeria](../../docs/design/revisao-ia-c/README.md) · [Normal](Normal.zip) · [Hard](Hard.zip) · [Roteiro de teste](provar.py) · [Montagem](../../mods/hoenn/gen1-4-reencontro-unico/README.md)

**Uma falha reproduzida e corrigida.** O rival local aparecia simultaneamente em Pallet e na Rota 19 a partir de 21 insígnias. O jogo consultava apenas a quantidade de insígnias na entrada do mapa. A presença agora acompanha a vitória de Pallet. Esta é a única mudança no jogo.

| Gen 1–4 | Base do #364, bytes do #362 | Entrega |
| --- | --- | --- |
| Normal | `80f1b6e1` | `1c3cf676` |
| Hard | `c1da4317` | `266ce0bc` |

[SHA-256 completos de origem, saída e patches](../../mods/hoenn/gen1-4-reencontro-unico/manifest.json). Os ZIPs contêm os PNGs e um `run.json` por ensaio. Cada registro identifica a ROM, a bateria inicial, o protagonista, a origem e as três máscaras de insígnias na ordem Hoenn, Kanto e extras. A revisão anterior à correção usou o par da base. No par final, repetimos apenas os reencontros afetados. O teste compara os bytes fora da rotina alterada.

## Caso 15 · #236

A [ocupação do #245](../ia6-kanto/ocupacao-silph/README.md) já cobria zero, cinco e seis de Kanto, ordens diferentes, requisitos incompletos, oito guardas e seis civis em seis enquadramentos, entradas, andares, recarga, aliança com Archie e a diferença entre visibilidade e vitória. O [#349](../../mods/hoenn/gen1-4-eventos-obrigatorios/README.md) alterou a condição de acesso. A sexta insígnia de Kanto deixou de ser o único caminho. Chegar primeiro a sete de Hoenn antecipa o requisito de contagem da missão. Celadon, Fuji e os demais antecedentes continuam valendo.

Em `saffron/`, usamos a partida anterior à Silph, com os demais antecedentes cumpridos. A rua foi observada em 37.10, posição 24,16. O teste confere os IDs ativos no enquadramento e pergunta ao próprio jogo se a missão está liberada.

| Hoenn | Kanto | Estado | Resultado nas duas edições |
| --- | --- | --- | --- |
| 3 | 3 | Seis no total | Civis |
| 6 | 5 | Antes dos dois marcos | Civis, inclusive no Continue |
| 7 | 0 | Sem Celadon ou sem Fuji, em testes separados | Civis |
| 0 | 6 | Antecedentes cumpridos | Rockets |
| 7 | 0 | Antecedentes cumpridos | Rockets, inclusive no Continue |
| 7 | 0 | Saída após obter o cartão e derrota no 11º andar | Rockets na volta e após recarregar a derrota |
| 7 | 0 → 1 | Giovanni vencido, reinício e outra insígnia | Civis, sem segunda invasão |

O rival do 7º andar (1188), o cartão do 5º, a porta e os dois resultados contra Giovanni (1103) passaram pelos eventos do jogo. A flag de vitória `0x181B` ficou desligada antes e depois da derrota. Mesmo quando a permissão continua verdadeira, a vitória impede a reocupação. A aliança posterior é prova reaproveitada do #245.

## Caso 16 · #238

O [roteiro atual](../../AVISO-INICIO-E-RIVAL.txt) substitui a convocação nos portos, a escolha de porto e a recusa por menu. Falar com o rival inicia o combate. Sair sem falar conserva a pendência. Os ginásios fecham enquanto houver uma missão obrigatória.

- Em `perfis/`, cada edição usa as 12 combinações de Red, Leaf, Brendan e May com Viridian (02), One Island (10) e Oldale (18). Em cada uma verificamos os quatro antigos pontos a zero e os quatro destinos atuais com sete estados de progresso. O teste também atravessa os tiles inativos. Conferimos os papéis nativos, o nome no desafio e o Continue com vitórias fora de ordem. Leaf em Kanto encontra Brendan em Circuit Town.
- Em `circuito/`, Red de Hoenn vence em Circuit Town (6), Fallarbor (10), Rune Isle (14) e Lavender (17). A saída antes da luta em Circuit preserva o rival. Em Fallarbor a derrota, o guia e o Continue preservam a revanche. Após cada vitória o espaço fica livre e a vitória persiste. A máscara passa por `6D40 → 6D41 → 6D43 → 6D47 → 6D4F`.
- Em `acessos/`, Leaf de Kanto tem seis extras e a primeira luta pendente. Nas 23 portas e na escada do Oak, o guia bloqueou a passagem e indicou Circuit Town (pista 33). Com a luta e as duas lojas marcadas como vencidas, entramos nos 24 interiores. No laboratório o teste pisa em (11,6) e segue à direita até 87.7. Os [testes do #349](../eventos-obrigatorios/README.md) cobrem as pistas das lojas e a troca de objetivo. Neste ensaio, no marco de 14, o resgate de Sootopolis teve prioridade sobre Rune Isle.
- Em `antes/` e `depois/`, com 21 insígnias, comparamos os dois pontos do rival local com nenhuma vitória, só a Rota 19, Pallet e Rota 107, ou todos vencidos. Antes havia duas presenças nos quatro casos. Agora a Rota 19 exige a vitória de Pallet. Verificamos também o limite de 18, 19 e 20, a caminhada pelo local vazio e o Continue nos dois mapas após as duas primeiras vitórias.
- Em `reencontros/` na base e `finais/` na entrega, Red de Hoenn venceu em Pallet (19), Rota 107 (20) e Rota 19 (21). Foram os treinadores 1325, 1324 e 1326. O guia mostrou as pistas 48, 49 e 50. Em 20, com o último Eren pendente, indicou antes a Rota 123 (28). Marcamos essa vitória em memória para isolar a Rota 107. Após cada reencontro, salvamos, reiniciamos e entramos no ginásio do Oak. A máscara dos reencontros terminou em `6D67`, independente da do circuito.

## Alcance e reprodução

Ensaios dirigidos no mGBA com texto rápido, avanço sem limite de quadros e cópias de baterias do repositório. Preparamos posições, insígnias, missões paralelas e PS para induzir derrotas. As vitórias narradas foram obtidas em batalha. A matriz confere presença e identidade em todas as combinações. As sequências completas de combate usaram Red de Hoenn. Não extrapolar para todas as cenas nativas, todas as cidades iniciais ou uma campanha integral sem assistência. Fica em aberto no #238 a verificação de coincidências com cada cena nativa e de missão fora dos pontos acima.

Na raiz desta revisão, com Python 3, Pillow, compilador C e libmgba instalada, use uma pasta nova. Sem `--completo`, o roteiro executa a comparação e os três reencontros finais. Os testes rápidos leem as provas e as tabelas dos dois cartuchos sem repetir as batalhas.

```sh
cc -shared -fPIC -O2 tools/rom_hacks/mgba_bridge.c -o /tmp/ia-c.so -lmgba
python3 Aqui/revisao-ia-c/provar.py /tmp/ia-c.so /tmp/ia-c Normal --completo
python3 Aqui/revisao-ia-c/provar.py /tmp/ia-c.so /tmp/ia-c Hard --completo
python3 tools/hoenn/test_gen1_4_reencontro_unico.py
```
