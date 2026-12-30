# Reprodução da revisão de Surf · IA A

**[Continuação de Hoenn e do Atlas](../apoio-surf-b/LEITURA.md)** · A coluna de altura incorpora os seis pares de Sea412 e os sete da cidade junto a Coast04. A coluna Passo #363 preserva os dois lotes históricos. As novas travessias estão no [índice por rumo](../apoio-surf-b/divisas.tsv).

**As fotos e baterias desta pasta são do #367.** A [continuação em Kanto e Sevii](../../mods/hoenn/gen1-4-orla14/README.md) inclui as novas câmeras e o percurso. O inventário valida cada lote contra a camada de ROM que gerou suas provas e agrega os passos dos dois lotes.

[Resultados e imagens](../../docs/design/revisao-surf-a/README.md) · [Lista](../../docs/AVISO-REVISAO-PORYMAP-SURF.md) · [Divisas](divisas.tsv)

Base `e58559b89e87d3e47d39e35a065757e0ac9c03f7`. O comando `python3 tools/porymap/migrar.py conferir` conferiu 11.741 arquivos do projeto com as duas ROMs, com 2.127 mapas, 1.751 layouts e 10.688 eventos.

| Edição | Rota 14 e Sea091 | Água profunda | SHA-256 da ROM |
|---|---|---|---|
| Normal | [Trajeto e baterias](Normal.zip) | [Cinco pontos](mergulho/Normal.zip) | `80f1b6e1b9f41399021e79d9bf8afb3447034788e60ac2e8d92076ac5e682aa7` |
| Hard | [Trajeto e baterias](Hard.zip) | [Cinco pontos](mergulho/Hard.zip) | `c1da431745159658886455a0667acd75207a9f0b25d8892b540e4d854be8feed` |

## Ler os registros

Cada linha de `passos` em `trajeto.json` guarda ação, grupo, mapa, x, y e nome do PNG quando há captura. U/D/L/R correspondem a cima, baixo, esquerda e direita. Um comando pode apenas testar a barreira. O roteiro verifica mapa, posição, disponibilidade dos controles e modo de locomoção.

Por edição, a costa tem 186 comandos de direção, 48 PNGs, duas gravações pelo menu e dois reinícios. O jogador parte de uma cópia da bateria de Lilycove, com texto rápido, repelente e mGBA sem limitador. Há um posicionamento inicial em Surf e dois em terra para as vistas da 14 e da 13. Os arquivos `oeste.sav` e `leste.sav` retomam um passo antes da troca de câmera em cada sentido. O teste de mergulho começa na superfície de cada mapa, com 201 comandos de direção e 30 PNGs no total por edição. Não repete a visita aos interiores.

A repetição em outra execução reproduziu os quatro registros de posições e ações. Os arquivos de bateria e alguns quadros da animação da água e do personagem variaram. Os hashes registrados conferem a integridade das baterias arquivadas. Para comparar novas sessões, use a sequência de `passos`, a vista das duas margens e o estado após Continue.

## Repetir na raiz do repositório

Use Python 3.11, Pillow, um compilador C e os cabeçalhos e a biblioteca do mGBA 0.10. O diretório de saída deve permitir carregar a biblioteca compartilhada.

```sh
a=Aqui/revisao-surf-a
out=$(mktemp -d)
cc -O2 -shared -fPIC tools/rom_hacks/mgba_bridge.c -lmgba -o "$out/mgba.so"
for ed in Normal Hard; do
  python3 "$a/provar.py" "$out/mgba.so" roms "$ed" "$out"
  python3 "$a/provar.py" "$out/mgba.so" roms "$ed" "$out/mergulho" --mergulho
done
python3 tools/antes_depois.py "$out/Normal.png" \
  --par "$out/Normal/oeste-continue.png" "$out/Normal/leste.png" \
  --par "$out/Normal/leste-continue.png" "$out/Normal/volta.png"
```

## Inventário do Atlas

`python3 Aqui/revisao-surf-a/atlas.py` confere as provas arquivadas contra as ROMs da revisão e refaz [divisas.tsv](divisas.tsv) a partir do ZIP do Porymap. Para repetir depois de uma mudança nas ROMs, use a revisão deste PR. O teste lê as 18 entradas da [prova das fachadas](../provas-gen1-4/ia4/fachadas/README.md), a colisão nos [15 limites retirados](../../mods/hoenn/atlas-route-pruning/evidence/navigation.json), as conexões recíprocas, os deslocamentos e as posições dos dois percursos.

- Cada linha começa **no mapa da primeira coluna**. N, S, L e O indicam norte, sul, leste e oeste. Uma emenda entre dois mapas do conjunto aparece nos dois sentidos.
- **Extensão** conta as casas em contato. **Pares livres alt. 1** conta os pares com elevação 1 e colisão zero dos dois lados. Um zero pode indicar a borda fechada de um recife. Só os dados de altura e colisão não demonstram Surf.
- **Referência** sugere a primeira casa livre na altura 1 ou, se não existir, o início do contato para inspecionar a borda. As coordenadas são locais, antes e depois da seta.
- **Par #154** aponta para [amostras anteriores](../provas-gen1-4/ia3/fechamento/divisas-154-corrigida.json.gz) nas mesmas coordenadas nas duas edições. **Passo #363** usa só os passos reais entre mapas desta sessão, também nas duas edições. Um traço indica ausência nessa fonte. Outras entregas aparecem na lista principal.

**Controle de regressão.** O verificador exige as duas casas de água na primeira linha de Sea080 e as 24 de Sea091. Em três ensaios negativos, a leitura em memória substituiu uma casa por pedra de cada vez em Sea080 (0,0), Sea080 (1,0) e Sea091 (12,0). Os três ensaios foram rejeitados. O arquivo do Porymap permaneceu intacto.
