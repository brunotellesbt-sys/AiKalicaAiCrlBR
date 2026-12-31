# IA A · Evoluções por local e pedras no mGBA

> Registro histórico. A partir do [#398](../familias-a-385/README.md), Eevee usa Shiny Stone para Sylveon, Dawn Stone para Espeon e Dusk Stone para Umbreon. As provas desta página preservam os resultados das versões em que foram gravadas.

[Guia para jogar e capturas](../../docs/design/locais-385/README.md) · [Reserva no #385](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/385#issuecomment-8258474136) · [Condições do #394](../estabilidade-c/condicoes/README.md)

Base `ad5f77c` após #397. [Regra final pedida pelo autor](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/385#issuecomment-8263171214). As versões atuais usam a camada [gen1-4-pedras-385](../../mods/hoenn/gen1-4-pedras-385/README.md). Os três pares históricos reproduzem as condições do #387. Cada execução prepara uma equipe nova, então o sexo e os atributos individuais podem variar.

| Edição | SHA-256 da ROM | SHA-256 dos 66 casos |
|---|---|---|
| [Normal](Normal.zip) | `c6689a9396609679889f3d0a38f1150d2864808a58bfaeda2e66e8d7372f80f4` | `924bb6e826a66c144682ef59316b89261c1090418335fce1ca2f5d0b08ba5c21` |
| [Hard](Hard.zip) | `27c441ce7b19cfb6ea115a3d1191b3c41bdee7e21da37780aaf309fba5d0151f` | `40189a69c0d1ba4bce892f59dd2ca94301aed5d99cb9a922f52daca8a742b153` |

**Comparação com a base** · [Normal](base-Normal.zip) · [Hard](base-Hard.zip)

**Compra, equipamento e evolução em Pewter** · [Normal](pewter-Normal.zip) · [Hard](pewter-Hard.zip)

## O que foi testado

| Cenário por edição | Casos | Resultado |
|---|---:|---|
| Uso direto de pedras 211 a 219 | 29 | Evolução sem subir de nível e consumo da pedra. Os cinco casos de Eevee começaram com 200 de amizade. |
| Um Pokémon incompatível por pedra | 9 | Pokémon e mochila inalterados. |
| Magneton e Nosepass | 6 | Permaneceram na forma inicial na Rota 110. Evoluíram na entrada e no interior de New Mauville. |
| Eevee a 100 de amizade | 4 | Permaneceu Eevee antes e depois das duas passagens. |
| Eevee com amizade final de 159 e 160 | 8 | Em ambos os locais, permaneceu Eevee com 159. Com 160, virou Espeon ao meio-dia e Umbreon às 23h. |
| Eevee com Charm | 2 | Espeon ao meio-dia no bosque e Umbreon às 23h na sala de gelo. |
| Feebas | 7 | Com escama, manteve a forma e o item no nível 29 e evoluiu ao atingir 30 ou 31. No nível 30, sem escama, permaneceu Feebas mesmo com 170 de beleza. Shiny Stone equipada ou usada diretamente não funcionou. |
| Eevee com Shiny Stone | 1 | Pedra incompatível, preservada na mochila. |

Em cada edição, 41 evoluções e 25 bloqueios esperados. Entre as 493 espécies, há 31 combinações de origem, pedra e destino, incluindo duas por Dawn Stone do #394. Restam duas evoluções por local, Magneton e Nosepass.

A [prova de compra](comprar.py) acrescenta um percurso por edição. O jogador começa diante do vendedor em Pewter, com Feebas no nível 29, uma Poké Ball e um Rare Candy. Compra a Prism Scale por 3.000, escolhe GIVE, equipa a escama e usa o doce. A [verificação](../../tools/hoenn/test_gen1_4_pedras_385.py) confere o saldo, a mochila, a identidade de Milotic no nível 30, o consumo da escama, a Flash e o retorno após Continue. Confere também as provas anteriores e a reversibilidade da alteração.

## Percurso e limites

O [roteiro](provar_locais.py) usa uma cópia isolada de `prisao/dezoito.sav` por caso. Reutiliza a [rotina da IA C](../estabilidade-c/condicoes/jogar_condicoes.py) para preparar em RAM a equipe, os itens, a amizade e o horário quando necessário. O teste usa os botões no menu, salva, reinicia o núcleo, escolhe Continue e abre a equipe. As baterias são de teste.

Nos casos por local, o roteiro posiciona o personagem antes da passagem. O teste de controle usa Rare Candy ali mesmo. O par correspondente atravessa com o direcional, confirma a chegada e usa Rare Candy. O interior da usina foi preparado diretamente, sem testar a abertura da porta interna.

| Passagem | Ponto preparado | Ação | Chegada |
|---|---|---|---|
| Rota 104 → Petalburg Woods | 0.19 (10,39) | Norte | 24.11 (16,38) |
| Shoal Cave → sala de gelo | 24.49 (27,11) | Leste | 24.83 (17,10) |
| Rota 110 → New Mauville | 0.25 (35,25) | Norte | 24.52 (4,6) |
| Interior de New Mauville | 24.53 (32,32) | No próprio mapa | 24.53 (32,32) |

Cada pasta dos 66 casos contém `antes.png`, `depois.png`, `resultado.json` e `final.sav`. Os casos por local incluem também `partida.png`, `local.png` e `volta.png`. O JSON traz os controles, a equipe, os itens e as condições. As capturas da equipe não mostram a amizade. Os valores de amizade são leituras do jogo em `preparo` e `subida`.

A [regressão](../../tools/hoenn/test_gen1_4_condicoes_385.py) lê as tabelas das edições atuais. Para as provas, usa a camada gravada, compara os dois slots, o Pokémon e a mochila e confere as coordenadas no SAVE. Rejeita registros com local, botão de passagem ou consumo inconsistentes. A compra comprovada neste lote é a da Prism Scale. As outras pedras foram preparadas na mochila. As opções regionais alternativas e uma campanha contínua ficaram fora deste lote. Para experiência em combate, veja o [#397](../experiencia-c-385/README.md).

## Reprodução

Na raiz, confira os arquivos existentes com `python3 -BS tools/hoenn/test_gen1_4_condicoes_385.py -v`. Para gerar novas provas, use Python 3 com Pillow, libmgba-dev e uma pasta de saída vazia.

```sh
cc -O2 -shared -fPIC tools/rom_hacks/mgba_bridge.c -lmgba -o /tmp/mgba.so
for ed in Normal Hard; do
  python3 Aqui/evolucoes-a-385/provar_locais.py "$ed" /tmp/mgba.so provas
  python3 Aqui/evolucoes-a-385/comprar.py "$ed" /tmp/mgba.so loja
  python3 Aqui/evolucoes-a-385/provar_locais.py "$ed" /tmp/mgba.so base --roms /caminho/duplas-galactic \
    --caso bosque-dia-159 --caso gelo-noite-159 --caso feebas-beleza
done
```

Para isolar um caso, acrescente `--caso gelo-noite-160` ao comando do roteiro. A [lista completa](../../tools/hoenn/locais_385.py) também identifica os controles e as pedras.
