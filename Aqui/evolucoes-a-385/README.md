# IA A · Evoluções por local e pedras no mGBA

[Guia para jogar e capturas](../../docs/design/locais-385/README.md) · [Reserva no #385](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/385#issuecomment-8258474136) · [Condições do #394](../estabilidade-c/condicoes/README.md)

Base `0ea791f4` após #395. Os dois arquivos jogáveis permanecem na camada `gen1-4-duplas-galactic` do #387. O lote acrescenta 56 casos por edição aos 40 do #389 e aos 73 do #394.

| Edição | SHA-256 da ROM | SHA-256 do ZIP de testes |
|---|---|---|
| [Normal](Normal.zip) | `a8d264d82d431a97f06a706cc325b1c6ca474558c41da6f090ff4d9cb052de70` | `7dc241c3051e1ac9fc89fd06727b0104656aff1fb133a4aeb4a029689cf77267` |
| [Hard](Hard.zip) | `df8927e0c3009df6fd669bb39e94b8815bfe1c2629982cb27962aa3fe86f82a3` | `51970d259ee44543d5c130813f604ffb2b2d16d80a6bc3c262eca3865c4b4e23` |

## O que foi testado

| Cenário por edição | Casos | Resultado |
|---|---:|---|
| Uso direto de pedras 211 a 219 | 29 | Evolução sem subir de nível e consumo da pedra. Os cinco casos de Eevee começaram com 200 de amizade. |
| Um Pokémon incompatível por pedra | 9 | Pokémon e mochila inalterados. |
| Magneton e Nosepass | 6 | Permaneceram na forma inicial na Rota 110. Evoluíram na entrada e no interior de New Mauville. |
| Eevee a 100 de amizade | 4 | Evoluiu no bosque e na sala de gelo. Permaneceu Eevee um passo antes das duas entradas. |
| Eevee com amizade final de 159 e 160 | 8 | Em ambos os locais e períodos, a evolução local ocorreu com 159. Com 160, prevaleceu Espeon ao meio-dia e Umbreon às 23h. |

Em cada edição, 43 evoluções e 13 bloqueios esperados. A tabela das ROMs inclui 31 combinações de origem, pedra e destino entre as 493 espécies. Duas são da Dawn Stone e usam as provas do #394. Há ainda quatro combinações de origem, local e destino.

## Percurso e limites

O [roteiro](provar_locais.py) usa uma cópia isolada de `prisao/dezoito.sav` por caso. Reutiliza a [rotina da IA C](../estabilidade-c/condicoes/jogar_condicoes.py) para preparar em RAM a equipe, os itens, a amizade e o horário quando necessário. O teste usa os botões no menu, salva, reinicia o núcleo, escolhe Continue e abre a equipe. As baterias são de teste.

Nos casos por local, o roteiro posiciona o personagem antes da passagem. O teste de controle usa Rare Candy ali mesmo. O par correspondente atravessa com o direcional, confirma a chegada e usa Rare Candy. O interior da usina foi preparado diretamente, sem testar a abertura da porta interna.

| Passagem | Ponto preparado | Ação | Chegada |
|---|---|---|---|
| Rota 104 → Petalburg Woods | 0.19 (10,39) | Norte | 24.11 (16,38) |
| Shoal Cave → sala de gelo | 24.49 (27,11) | Leste | 24.83 (17,10) |
| Rota 110 → New Mauville | 0.25 (35,25) | Norte | 24.52 (4,6) |
| Interior de New Mauville | 24.53 (32,32) | No próprio mapa | 24.53 (32,32) |

Cada pasta contém `antes.png`, `depois.png`, `resultado.json` e `final.sav`. Os casos por local incluem também `partida.png`, `local.png` e `volta.png`. O JSON traz os controles, a equipe, os itens e as condições. As capturas da equipe não mostram a amizade. Os valores de amizade são leituras do jogo em `preparo` e `subida`.

A [regressão](../../tools/hoenn/test_gen1_4_condicoes_385.py) lê as tabelas das edições atuais. Para as provas, usa a camada gravada, compara os dois slots, o Pokémon e a mochila e confere as coordenadas no SAVE. Rejeita registros com local, botão de passagem ou consumo inconsistentes. Os resultados não cobrem a obtenção dos itens, as opções regionais alternativas, a experiência em combate ou uma campanha contínua.

## Reprodução

Na raiz, confira os arquivos existentes com `python3 -BS tools/hoenn/test_gen1_4_condicoes_385.py -v`. Para gerar novas provas, use Python 3 com Pillow, libmgba-dev e uma pasta de saída vazia.

```sh
cc -O2 -shared -fPIC tools/rom_hacks/mgba_bridge.c -lmgba -o /tmp/mgba.so
for ed in Normal Hard; do
  python3 Aqui/evolucoes-a-385/provar_locais.py "$ed" /tmp/mgba.so provas
done
```

Para isolar um caso, acrescente `--caso gelo-noite-160` ao comando do roteiro. A [lista completa](../../tools/hoenn/locais_385.py) também identifica os controles e as pedras.
