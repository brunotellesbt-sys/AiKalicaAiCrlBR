# IA 2 · Pós-jogo no par do #228

**Depois das duas Ligas e de Porygon, o único destino oferecido em Lilycove foi Slateport.** O S.S. Ticket estava na bolsa. O Eon Ticket e o Old Sea Map ainda não tinham chegado às quatro partidas. Os atalhos de posição levam à escada do Centro Pokémon de Oldale e ao exterior do porto. Não foi preparada nenhuma distribuição na primeira etapa.

Para continuar, abra uma cópia do SAV da sua edição pelo Continue. A ordem A começou por Hoenn e escolheu vermelho na TV. B começou por Kanto e escolheu azul. Os quatro percursos usam Red.

| Etapa | Normal | Hard | Qual arquivo extrair em A ou B |
| --- | --- | --- | --- |
| Sem os itens das ilhas | [Oldale e Lilycove](balcao/Normal.zip) | [Oldale e Lilycove](balcao/Hard.zip) | `oldale.sav` ou `lilycove.sav` para conferir a campanha |
| Com os requisitos preparados | [Viagens](viagem/Normal.zip) | [Viagens](viagem/Hard.zip) | `eon.sav` para Southern Island, `mapa.sav` para Faraway Island ou `retorno.sav` após ambas |
| Controle de Lorelei com um título | [Duelo](lorelei/Normal.zip) | [Duelo](lorelei/Hard.zip) | Os ZIPs guardam os resultados. A gravação `entrada.sav` vem do [teste do #215](../../../../mods/hoenn/gen1-4-regiao-continue/README.md). |

## Viagens assistidas

Em cada cópia de `lilycove.sav`, preparei a distribuição pendente em Oldale. O atendente entregou o Eon Ticket. Depois de voltar de Southern Island, preparei o mapa e a autorização de Faraway Island. Acrescentei uma Master Ball após cada desembarque. Os percursos das ilhas, o esconde-esconde e os embarques foram feitos pelos controles. As cenas do [cartógrafo e da marinheira](../../../roteiros-gen1-4/decisoes.md) seguem em revisão. A entrega dos dois itens pela história permanece em aberto.

| Antes da preparação | Em Faraway Island | Após as duas viagens |
| --- | --- | --- |
| ![Slateport ou sair](balcao/destinos.png) | ![Mew após a perseguição](viagem/batalha-151.png) | ![Menu preservado após reiniciar](viagem/destinos.png) |

Ao salvar e reabrir, `lati.sav` manteve Latios em A e Latias em B. `porto.sav` registra a volta antes de acrescentar o Old Sea Map. `mew.sav` conserva as duas capturas. O último SAVE em Lilycove manteve as duas ilhas no menu e sete espécies no PC, incluindo Castform e o quarteto da Creation Cave. O controle de Lorelei repetiu a estreia 1164 em A e a revanche 1470 em B.

## Versões e reprodução

Os resultados repetem os [12 testes do #226](../ilhas-226/README.md) no [par do #228](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/blob/6b8a9bc9878c44f1fc2a6c24ec7fcec2b3330593/roms/README.md), com 32 gravações e 172 telas por versão. A etapa `viagem` lê a bateria produzida por `balcao` na mesma versão. Os controles de Lorelei e os pontos de partida do epílogo são os mesmos nos dois lotes. O [ensaio de dificuldade](../niveis-228/README.md) usa cópias independentes dos saves anteriores aos oito duelos.

| Edição | SHA-256 do arquivo de jogo do #228 |
| --- | --- |
| Normal | `37d8fa0f6fb2332a310e9101e1d35cdb792cd4900231c3b8be101ade8be84e0e` |
| Hard | `1c5db7d2aff073953805429242929e3b35187baf1701dd89f97d702df206787a` |

O manifesto e os dois GBAs baixados do [Pages do #228](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/actions/runs/49172428775) coincidiram com as somas da tabela. A comparação byte a byte com a raiz de `roms/` passou para os dois jogos.

O [alerta #225](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/225) exige conferir os dois arquivos em `roms/` em cada PR. Este lote de testes e documentação mantém os bytes do jogo e o arquivo de somas. As bases 172, a Gen 1–9 e a TESTE seguem intactas.

Para conferir sem emulador, a partir de `crise-sootopolis`, use Python e Pillow.

```sh
set -eu
for caso in balcao lorelei viagem
do
    python3 conferir_ilhas.py --harden "$caso"
    (cd "ilhas-228/$caso" && sha256sum -c SHA256SUMS)
done
python3 conferir_niveis.py
python3 test_provas.py
```

Para repetir no mGBA 0.10.5 com avanço rápido e texto FAST, siga a [receita do #226](../ilhas-226/README.md#versão-e-reprodução) com os GBAs do #228. Adicione `--harden` logo após `ilhas.py` e após `conferir_ilhas.py`. Empacote `balcao` antes de jogar `viagem`. Trabalhe em uma cópia separada para preservar os arquivos históricos.
