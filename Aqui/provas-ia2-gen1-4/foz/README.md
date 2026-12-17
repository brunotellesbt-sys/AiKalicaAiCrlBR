# Rota 114 · Do rio ao mar sob a cachoeira

**A saída oeste foi aberta em Normal e Hard.** De Surf na água abaixo da cachoeira, desça uma casa na extremidade oeste, siga à esquerda e contorne a ponta de pedra. O canal ao sul chega à linha de Surf que atende Cinnabar e a Rota 115. É possível voltar pelo mesmo caminho. Waterfall não é necessário para sair da parte baixa do rio.

[ROMs e orientação para saves](../../../roms/README.md) · [Montagem](../../../mods/hoenn/gen1-4-foz/README.md) · [Imagens, comandos e baterias do mGBA](provas.zip) · [Verificações](../../../tools/hoenn/test_gen1_4_foz.py)

## Percurso com controle

Repetido no par final do #264 sobre o cartão de insígnias do #263. Normal `cf732c4d` e Hard `73610dd5`. A comparação com a primeira montagem do #264 encontrou somente os 19 bytes do cartão alterados em cada edição.

| Edição | Abertura do rio | Curva | Canal | Encontro com o mar |
| --- | --- | --- | --- | --- |
| Normal | ![Entrada](Normal-boca.png) | ![Curva](Normal-curva.png) | ![Canal](Normal-canal.png) | ![Recife](Normal-mar.png) |
| Hard | ![Entrada](Hard-boca.png) | ![Curva](Hard-curva.png) | ![Canal](Hard-canal.png) | ![Recife](Hard-mar.png) |

Usei os [saves de origem da IA 3](../../provas-gen1-4/ia3/rota114/provas.zip) com zero insígnias, Surf e uma equipe preparada de nível 5. O núcleo do mGBA rodou sem limite de velocidade. Após carregar a bateria, o percurso usa o controle. A cada etapa o jogo grava pelo menu, o núcleo é encerrado e o Continue carrega o novo save. A coleta registra a posição, a altura, o modo Surf, a equipe e as insígnias.

| Edição | Waterfall | Passos de ida e volta | SAVE e Continue | Tentativas interrompidas por encontro |
| --- | --- | ---: | ---: | ---: |
| Normal | Sem | 252 | 12 | 2 |
| Normal | Com | 294 | 12 | 4 |
| Hard | Sem | 252 | 12 | 6 |
| Hard | Com | 294 | 12 | 3 |

As quatro partidas somaram **1.092 passos e 48 reinícios**. As 15 tentativas interrompidas ficaram no ZIP. Quando começou uma batalha, o teste voltou ao último SAVE e repetiu a etapa com outra espera. Os encontros permaneceram ativos. Este percurso não avaliou a distribuição das espécies, a pesca, a página AREA ou o balanceamento das batalhas.

Cada edição cruzou as duas aberturas da Rota 114, as cinco colunas da divisa interna e as quatro saídas do canal nos dois sentidos. O [limite do percurso](caminho_foz.py) é conferido antes do comando. O teste começa e termina em (0,16) da Rota 114. Fica nas duas casas liberadas logo abaixo, nos mapas novos 96.7 e 96.8 e nas quatro casas abertas em 92.69, x=2–5 na fileira 0. Os antigos percursos para o norte e o sul permanecem [arquivados](../../provas-gen1-4/ia3/rota114/README.md). Nenhuma cidade ou rota pronta foi revisitada.

## Atlas e terreno

O verificador leu a grade das duas ROMs. As 705 casas navegáveis das duas salas e as seis antigas pedras formam um único caminho com a posição inicial. As **711 casas liberadas por edição** apontam para o azul em (14,77), (15,77) ou (16,77) na projeção local. A posição inicial na margem, antes da entrada, fica em (16,76). Essa conferência combina o cálculo por coordenada com 96 telas do Atlas registradas no mGBA em 1× e 2× nos pontos de salvamento. Os 2.438 passos dirigidos possíveis no recorte mantêm o marcador no lugar ou o movem no sentido do passo. O teste exige os quatro quadrantes de cada uma das 32 pedras grandes.

A imagem abaixo é uma vista composta de câmeras do mGBA. O percurso e os salvamentos usam as partidas separadas acima.

| Foz da Rota 114 · 96.7 | Canal · 96.8 |
| --- | --- |
| ![Foz na Normal](Normal-96-7.png) | ![Canal na Normal](Normal-96-8.png) |
| ![Foz na Hard](Hard-96-7.png) | ![Canal na Hard](Hard-96-8.png) |

## Surf, pesca e Pokédex

As duas salas novas usam a tabela da Rota 114. As 563 casas aquáticas da foz e as 142 do canal têm gatilho de encontro. As duas espécies aparecem na AREA com o pino regional da Rota 114 em (26,71). Esse pino indica a rota inteira. O marcador do jogador no Atlas acompanha a curva local da foz.

| Insígnias simuladas | Espécies sorteadas em Surf e na pesca | Capturas pelo controle em cada mapa e edição |
| --- | --- | --- |
| 0 | Chinchou | Chinchou em Surf, Old Rod e Good Rod |
| 6 | Chinchou e Lanturn | Somente sorteios nesta fase |
| 12 | Lanturn | Lanturn com Super Rod |

As **16 capturas** usaram cópias das baterias gravadas durante a travessia sem Waterfall. O teste começa em (23,15) da foz ou (2,3) do canal. No Surf só vai até a casa à direita e volta. Na pesca o jogador permanece na casa inicial. Em cada tentativa bem-sucedida, o mGBA gravou pelo menu, reiniciou, carregou com Continue e confirmou a espécie capturada e a posição em Surf. Para acelerar, o teste habilitou a Pokédex e o texto rápido, preparou insígnias, varas e uma Master Ball e retirou o repelente na busca. Os saves de origem ficaram intactos.

As rotinas de seleção do jogo fizeram 48 sorteios por fase, método, mapa e edição, totalizando **1.152 sorteios** em amostra separada. O teste da AREA percorreu as 12 posições de cada ficha nos dois sentidos pelo menu, sem viajar aos mapas indicados. Não medimos raridade, dificuldade ou acesso às varas na campanha.

[Script de reprodução](pesca.py) · [16 baterias, telas e resultados por edição](pesca.zip). As subpastas 0, 709, 710 e 711 correspondem a Surf, Old Rod, Good Rod e Super Rod. O arquivo de cada edição identifica a bateria de origem no ZIP da travessia.

## Reprodução

Na raiz do repositório, com Python 3, Pillow, um compilador C e libmgba, usar uma pasta temporária vazia. O primeiro teste lê as provas gravadas e recupera em memória o par do #264. Para reproduzir as partidas da foz nas versões originais, use os três scripts seguintes no commit `88d713d1` quando o trecho voltar a ser editado.

```bash
set -eu
g=Aqui/provas-ia2-gen1-4/foz
export PYTHONPATH="$PWD/tools/hoenn"
(cd "$g" && sha256sum -c SHA256SUMS)
python3 -m unittest discover -s tools/hoenn -p test_gen1_4_foz.py -v
tmp=$(mktemp -d)
cc -O2 -shared -fPIC tools/rom_hacks/mgba_bridge.c -lmgba -o "$tmp/mgba.so"
for ed in Normal Hard; do
    for modo in sem com; do
        python3 "$g/jogar.py" "$tmp/mgba.so" roms "$tmp/partidas" "$ed" "$modo"
    done
    python3 "$g/pesca.py" "$tmp/mgba.so" "$ed" "$tmp/pesca"
    python3 "$g/quadros.py" "$tmp/mgba.so" roms "$tmp/vistas" "$ed"
done
```
