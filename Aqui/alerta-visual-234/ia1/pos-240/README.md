# IA 1 · Publicação do #240 e testes do alerta #234

Em 14/12/2026, a IA 1 conferiu a correção do [caso 13](../README.md) no [#240](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/pull/240). Os outros 15 casos seguem em aberto. Esta revisão acrescenta testes e provas. Os GBAs, os BPS, a montagem e as somas em `roms/` continuam iguais.

| Edição | SHA-256 do GBA em `roms/`, Jogar, Baixar e no site |
| --- | --- |
| Normal | `303155631404731b2275df0308654c7da0e5627c9d758987b3dd1e551b89816e` |
| Hard | `1e27b76eb2eb0bb5c3d7551f62c512a9c86fb144d8a9becc9c2c4c07353ebfe2` |

O [Pages](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/actions/runs/49216551617) verificou as cinco edições do player em `e5ccb195`. A IA 1 baixou o par e o Atlas, conferiu os hashes e a reconstrução dos dois GBAs. [Registro da publicação](publicacao.json) · [Testes do par e dos ensaios](provas.zip). O site acompanha a versão mais recente.

## Ginásios · #235, caso 11

![Colisões, caminho e alcance dos treinadores antes do redesenho](Ginasios-235.png)

No mGBA, a IA 1 refez os oito percursos em cada edição pelo [roteiro da IA 4](../../../provas-gen1-4/ia4/ginasios/revisao.py). Cada teste passou por quatro treinadores e pelo líder, recebeu a insígnia e o golpe, voltou pela porta e preservou a recompensa ao reabrir a partida. Houve SAVE e Continue no caminho e no exterior. O teste separado de alcance conferiu o ponto lateral livre e a abordagem na sexta casa. Também verificamos nas colisões que, ao excluir qualquer linha de visão inteira, não sobra caminho da entrada até uma casa adjacente ao líder. Preservar esses resultados ao redesenhar.

As setas seguem as mudanças de direção do percurso jogado. Os oito começam com os mesmos quatro trechos, considerando também o espelho leste–oeste. Slateport e o subsolo de Oak espelham as nove direções com distâncias diferentes. Three Island repete as sete direções de Lilycove e acrescenta duas. A planta de colisões não mede o acabamento das árvores. Permanecem pendentes o redesenho, a identidade de cada ginásio, a correção das árvores e do piso de Fallarbor, as câmeras e os saves anteriores nas próximas versões.

## Saffron · #236, caso 15

Na rua 37.10, em (24,16), o teste chama a rotina do jogo `JourneySilphCoPermission` e lê quem o motor colocou na câmera. O resultado se manteve após SAVE, reinício e Continue em todos os nove estados por edição. A rotina de autorização pode continuar verdadeira no pós-jogo. A vitória é conferida separadamente.

| Estado de Kanto | Silph liberada | Atores na câmera | Resultado |
| --- | --- | --- | --- |
| Zero, três com mais três de Hoenn ou cinco | Não | Rockets 1, 2 e 4 | Reprovado nos três |
| Seis sem Celadon, sem uma missão regional ou sem resgatar Fuji | Não | Rockets 1, 2 e 4 | Reprovado nos três |
| Seis com os requisitos, duas combinações de insígnias | Sim | Rockets 1, 2 e 4 | Ocupação correta |
| Depois de vencer Giovanni | Sim | Civil 10 | Retirada correta |

O controle padrão rejeita os seis casos prematuros. A opção `--reproduzir` exige exatamente essas seis falhas na referência. O teste não usa a flag de vitória para esconder guardas. O episódio dos fósseis em Mt. Moon, a missão de Cerulean e o resgate de Fuji também entram na liberação. Faltam o ajuste das IAs 6 e 2, a revisão dos demais atores e as provas da travessia, diálogos, cartão, andares, derrota, abandono, retorno e aliança.

## Lavender · #233, casos 07–09 e 16

Em cópias descartáveis, aplicamos os 34.445 bytes alterados por edição pelo #233 de `772b909b` sobre o #228 ao par do #240. Nenhuma dessas posições estava em conflito binário. O resultado coincidiu com a aplicação dos ajustes de praias, golpes e poses em cima da proposta lunar. Isso não resolve os conflitos do PR no Git. A versão de teste está identificada por `test` em `lunar/combination.json`. A distribuição pública continua na v12.

Nas duas cópias da v13, passaram as 70 migrações, o percurso de Moon-Dream e Shaymin, o GPS, os dois níveis do Atlas, a AREA e os encontros com Finneon e Lumineon. A Rota 12 em 37.30 mantém o terreno do #230. Tanto no #240 como no ensaio, Leaf recusou o convite de Brendan em Lavender, Vermilion, One Island e Slateport na mesma etapa. Os registros em `lunar/final` e `lunar/233` preservam os controles. Manter a integração suspensa até revisar a costa, os acessos, os saves e a presença do rival.

## Repetir

Na raiz do #240 com estes arquivos de teste ou nesta revisão, usar Python 3.11 ou posterior sem `-O`, Pillow, fontes DejaVu, compilador C e libmgba 0.10.5. O primeiro comando verifica os registros gravados. O segundo grupo refaz os percursos e o controle de Saffron.

```bash
set -eu
p=Aqui/alerta-visual-234/ia1/pos-240
python3 -B "$p/conferir.py"
out=$(mktemp -d)
cc -O2 -shared -fPIC Aqui/provas-ia2-gen1-4/rodada-144/bridge_campo.c -lmgba -o "$out/campo.so"
for ed in Normal Hard
do
  python3 -B "$p/percursos.py" "$ed" "$out/campo.so" "$out/ginasios"
  python3 -B "$p/saffron.py" "$ed" "$out/campo.so" "$out/saffron" --reproduzir
done
python3 -B "$p/ginasios.py" "$out" "$out/ginasios"
python3 -B "$p/caminhos.py" "$out/ginasios" > "$out/caminhos.json"
```

Para testar a rua em outra ROM que conserve os IDs e a tabela de missões do #240, substituir `--reproduzir` por `--candidata CAMINHO.gba`. O verificador histórico exige as ROMs do #240. Para a revisão da costa, consultar o [ensaio anterior](../../../integracao-ia1-pos-228/README.md) e o [roteiro de reprodução dos casos](../../README.md).

O mGBA rodou sem limitador, com texto FAST. Usamos cópias dos saves do repositório, posições e flags preparadas, equipes reforçadas nos ginásios e itens preparados no ensaio de Lavender. As provas cobrem os casos descritos. A campanha completa e o equilíbrio das lutas ficam fora deste ensaio.
