# Desníveis nas cavernas da Gen 1–4

[Resultados por coordenada](resultados.tsv) · [Capturas, registros e baterias](provas.zip) · [Caso 14 do alerta #234](../../../alerta-visual-234/README.md) · [ROMs e hashes](../../../../roms/README.md)

**17/12 · [Desvios calculados para as 46 voltas pendentes](retornos/README.md).** Há 44 trajetos até a posição de partida e dois até o mesmo patamar. A [tabela](retornos/rotas.tsv) separa os trechos que dependem de eventos, habilidades e quebra-cabeças. O total demonstrado no emulador continua em 120 por edição.

Na Normal e na Hard do #256, **120 dos 166 saltos acionados têm um caminho de volta demonstrado**. O jogador pode voltar entre as entradas de Victory Road com Surf e Waterfall e entre as rotas 114 e 115 a pé por Meteor Falls. Mantivemos os atalhos. Os testes ainda não demonstraram nenhum trecho que exija remoção de terreno.

A IA 4 assumiu a verificação dos desníveis da IA 2 em seu lote e seguiu as passagens que entram nas câmaras da IA 5. Os números da tabela valem para cada edição.

| O que foi verificado | Posições | Alcance da prova |
| --- | ---: | --- |
| Volta no mesmo andar | 33 | Dez em Meteor Falls, três em Tanoby Key e vinte em Victory Road. SAVE no pouso, reinício, Continue, tentativa inversa bloqueada e volta pelo desvio até a posição e a altura iniciais. |
| Volta por um circuito | 78 | 34 na primeira sala de Meteor Falls e 44 na segunda. Cada circuito volta à entrada inicial. Os patamares intermediários podem exigir mais saltos. |
| Volta por outros andares | 9 | Seis em Granite Cave 1F e três em B2F. SAVE no pouso, reinício, Continue e volta à posição inicial. |
| Salto observado, volta sem registro | 46 | Fortree Gym 15, Icefall Cave 9, Lavaridge Gym 7, Ruby Path 6, Dotted Hole 6 e Magma Hideout 3. |
| Fora da amostra do emulador | 98 | A grade tem uma das casas adjacentes fora dos limites ou com colisão. O ensaio não permite classificar essas posições. |

**Limites do #258.** O caso 14 permanece aberto. O ensaio não cobriu todas as etapas da campanha. Em 24.91 (16,21), a busca de terreno passou por um NPC e não permite concluir que exista uma passagem de mão única. A tabela é histórica. A [revisão da IA 4](../README.md) fica restrita aos trechos editados.

## Victory Road

A partir de Ever Grande (18,42), entrar pelo sul, atravessar 1F → B1F → B2F → B1F → 1F e sair ao norte (18,28). O retorno passa pelos mesmos andares, com as duas cachoeiras em sentidos trocados. São 269 comandos direcionais na ida e 266 na volta, sem reposicionamento ou recarga entre as portas. SAVE e Continue somente após o retorno a (18,42). A saída da água tem um último passo em Surf antes da terra nas duas margens.

| Tentativa antiga sobre a ponte | Chegada pelo desvio | Uma das quedas no B2F |
| --- | --- | --- |
| ![Ponte no nível 4](ponte.png) | ![De volta no nível 3](volta.png) | ![Travessia com Waterfall](queda.png) |

No B1F, o salto para oeste em (24,12) vai de (25,12) a (23,12). A tentativa `OONNNLLLLSSS` fica em (25,9) ao tentar descer. A busca antiga tratava a mesma posição sobre e sob a ponte como uma só. O nível 15 da grade conserva a altura de entrada. A busca agora inclui essa altura e o emulador confere cada posição. O controle em `amostra.json` reproduz a falha nas duas edições. A volta válida está em `24-44_24-12.json`.

## Meteor Falls

Na primeira sala, a cena da ponte foi concluída pelo botão A. A variável `0x40BF` passou de 0 a 1 pelo jogo. Depois de SAVE e Continue, nove circuitos completos partiram da Rota 114 (8,64), desceram cinco fileiras de saltos, alcançaram a Rota 115 (27,38) e voltaram pela passagem a leste das fileiras. Em (3,37), o salto cai na escada de (3,38). Aguardar a transição até 98.14 (7,4) e subir pela escada para retomar o trajeto. O primeiro quadro do pouso ainda mostra a sala anterior.

[![Sala 24.0 inteira com as cinco fileiras e a escada à esquerda](meteoro.png)](meteoro.png)

Na segunda sala, onze circuitos saíram de (4,14), passaram pelos dois lados da rocha de (18,12) em tentativas distintas e chegaram à escada em (21,23). O retorno a (4,14) passa por 24.2 de (18,15) até (5,6). Cada série tem SAVE, reinício e Continue antes e depois dos circuitos.

## Granite Cave

| Escada após o salto em Meteor Falls | Travessia de Granite Cave sem parar |
| --- | --- |
| ![Entrada de 98.14](escada.png) | ![Mach Bike sobre piso quebradiço](bicicleta.png) |

Em 1F, retornar pelos dois subsolos, entrar em 98.11 pela escada de B2F (4,18) e voltar por ela. O desvio termina no mesmo ponto de partida depois de 148 ou 150 comandos contando o salto inicial. Em B2F, o piso de B1F cede se o jogador parar. A partir de (8,5), acelerar com a Mach Bike, seguir sete casas para oeste, três ao norte e onze a leste sem soltar o direcional entre as curvas. Descer pela escada em (12,3) e desmontar em B2F.

## Repetição

Procedimento histórico do #258. Para a revisão atual, consultar os registros existentes e limitar qualquer teste novo ao trecho editado.

Base `1d7b7f4706acf5b8beb29659a09ccdce6379845f`. O [manifesto de Lavender Norte](../../../../mods/hoenn/gen1-4-lavender-norte/manifest.json) fixa o par de gravação. A conferência recupera essa etapa em memória a partir do [par atual](../../../../roms/SHA256SUMS). Se definir `IA4_ROMS_256`, forneça os arquivos exatos da gravação. Confira também [os cinco pares nos registros e os quatro desvios em estudo](../../../provas-ia2-gen1-4/retornos-258/README.md). O código e as baterias de ensaio ficam fora da montagem. Os downloads do Pages conferidos em 16/12 coincidiram com o par da main após o [fluxo de publicação](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/actions/runs/49775401938).

Na raiz, usar Python 3.11 ou superior e Pillow. Para verificar o arquivo já incluído, sem executar o emulador, usar os dois comandos abaixo.

```bash
p=Aqui/provas-gen1-4/ia4/desniveis
python3 "$p/conferir.py"
python3 "$p/test_conferir.py"
```

Para a reprodução histórica no mGBA, apontar `IA4_ROMS_256` para o par original antes de executar os comandos e instalar também a biblioteca de desenvolvimento do mGBA e um compilador C. A última etapa substitui o arquivo de provas e a tabela de resultados após conferir as duas edições.

```bash
set -e
p=Aqui/provas-gen1-4/ia4/desniveis
work=$(mktemp -d)
cc -O2 -shared -fPIC tools/rom_hacks/mgba_bridge.c -lmgba -o "$work/mgba.so"
python3 "$p/triagem.py"
for ed in Normal Hard; do
  for script in amostra voltas travessia meteoro subsolo granito panoramas; do
    python3 "$p/$script.py" "$ed" "$work/mgba.so" "$work"
  done
done
python3 "$p/conferir.py" "$work"
python3 "$p/test_conferir.py"
```

- [Mapas](mapas.tsv) e [saltos](saltos.tsv) incluem os 2.047 registros declarados no índice da IA 3, inclusive históricos. Há 2.003 blocos de salto em 80 grades. A IA 4 recebeu 166 mapas, dos quais 17 têm 264 blocos. O valor −2 indica lado obstruído ou fora da grade. O valor −1 indica que a busca local não propôs retorno. Valores positivos contam passos previstos. Só a [tabela de provas](resultados.tsv) classifica os resultados no emulador.
- A semente é uma cópia da [partida de 24 insígnias](../../../provas-ia2-gen1-4/24-insignias/). O teste prepara as posições iniciais, usa Repel e marca treinadores específicos como vencidos para isolar a circulação. Na travessia de Victory Road, prepara o estado posterior à cena de 1F (`0x40C3 = 1`) e acrescenta Waterfall ao primeiro integrante. Surf já está disponível. Somente os três retornos de bicicleta recebem uma Mach Bike registrada em SELECT. Os controles movem o jogador durante cada percurso.
- Os JSON usam N, S, L e O para norte, sul, leste e oeste. Em Meteor Falls, `p` indica salto ao sul, `n` e `s` indicam portas. Os estados registram coordenadas, altura e locomoção, com grupo e número nas travessias. O arquivo inclui 47 baterias de menu por edição. Cada uma foi reaberta no emulador. O verificador relê a posição no último conjunto completo de setores e confere a soma da bateria.
- Os 21 panoramas por edição são mosaicos de quadros do mGBA, capturados em outra sessão com as abordagens desativadas para a câmera. Incluem as 17 grades, dois subsolos de ligação e duas câmaras. As imagens da caminhada e as baterias vêm dos trajetos. As imagens desta página são da Normal. A pasta Hard no arquivo traz as correspondentes.
- As provas cobrem as condições descritas. Aquisição de habilidades, batalhas, outras fases de história e passagem em todos os horários continuam fora deste ensaio. Não usar estas baterias sobre uma partida pessoal.

## Compatibilidade com a Rota 115 do #257

A IA 2 alterou o terreno da Rota 115 no [#257 em 3d9c8537](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/pull/257). Repetimos os nove circuitos de Meteor Falls a partir do par desse commit em uma pasta à parte. Na Normal e na Hard, os 951 comandos de cada edição deram as mesmas posições, alturas, modos de locomoção e passagem por 98.14 do #256. Os quatro SAVs adicionais retomaram a Rota 114 (8,64). A comparação cobre este trajeto. Não estende os resultados às demais mudanças do #257.

[Arquivo complementar](rota115-257.zip) · [Verificador da comparação](rota115.py) · [PR da IA 4](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/pull/258)

Para verificar a comparação arquivada, use `python3 "$p/rota115.py"`. Para refazer o ensaio com os dois commits disponíveis no Git local e a biblioteca compilada acima, use uma pasta nova. As duas bases ficam fora de `roms/`. A variável `IA4_ROMS_256` permite consultar o par anterior mesmo depois de mudar a main.

```bash
base=1d7b7f4706acf5b8beb29659a09ccdce6379845f
outra=3d9c85373673d68b917f5006f4c8040769a82213
export IA4_ROMS_256="$work/base"
mkdir -p "$IA4_ROMS_256" "$work/outra"
git show "${outra}:mods/hoenn/gen1-4-recuo/manifest.json" > "$work/recuo.json"
for ed in Normal Hard; do
  nome="Pokemon-Journey-Gen1-4-$ed.gba"
  git show "${base}:roms/$nome" > "$IA4_ROMS_256/$nome"
  git show "${outra}:roms/$nome" > "$work/outra/$nome"
  python3 "$p/meteoro.py" "$ed" "$work/mgba.so" "$work/novo" "$work/outra" "$work/recuo.json"
done
python3 "$p/conferir.py"
python3 "$p/rota115.py" "$work/novo"
```
