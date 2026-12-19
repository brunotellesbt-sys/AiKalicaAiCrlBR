# Caso 14 · Onde as duas revisões de desníveis coincidem

**18/12 · Histórico após o #290.** Os saltos foram removidos. O verificador recupera a última etapa que ainda tinha os desníveis para conferir os percursos antigos. Um teste separado compara as salas e os desvios da edição sem saltos com o par de praias e encontros.

A [triagem da IA 2](../recuo/README.md) encontrou 42 pares de áreas com entradas e sentido único local em 22 mapas. A [IA 4](../../provas-gen1-4/ia4/desniveis/README.md) verificou o retorno após saltar em posições individuais. Os critérios são diferentes. O jogador pode voltar por outro andar ou entrar na sala por outra porta.

## Após o #290

O [nivelamento](../../../mods/hoenn/gen1-4-sem-ledges/README.md) reuniu os patamares. Nas duas ROMs, o verificador compara as grades dos sete mapas com as mudanças registradas, preserva objetos, portas, gatilhos e conexões e exige um caminho em ambos os sentidos entre as nove duplas de coordenadas. A verificação usa o terreno, sem simular o movimento de personagens.

Os trajetos abaixo são históricos. O verificador usa o par anterior ao nivelamento para validar as gravações do #258 e os quatro desvios.

## Histórico dos nove pares nos sete mapas com alterações de grade

A [comparação com a origem](origem-264/README.md) reduziu a análise a nove pares dos 42. Nas duas edições, os registros existentes mostram **cinco pares com passagens nos dois sentidos**. Os outros quatro têm desvios calculados. O [caso 14](../../alerta-visual-234/README.md) segue aberto. Nenhum salto foi removido.

### Passagens no arquivo do #258

O [verificador](circuitos.py) autentica o ZIP da IA 4 e a ROM de gravação. Compara terreno, comportamento das células, objetos, portas, gatilhos e conexões dos percursos com os dados de `806c4fa`. Os números dos patamares identificam a primeira casa de cada região da triagem, contando a partir de zero. Cada linha conta mudanças entre dois patamares na ordem gravada, inclusive quando a passagem percorre outro andar.

| Mapa | A | B | A → B | B → A |
| --- | ---: | ---: | ---: | ---: |
| 24.1 · Meteor Falls | 68 | 469 | 11 | 11 |
| 24.1 · Meteor Falls | 68 | 488 | 6 | 6 |
| 24.1 · Meteor Falls | 488 | 469 | 6 | 5 |
| 24.7 · Granite Cave 1F | 138 | 272 | 3 | 6 |
| 24.9 · Granite Cave B2F | 43 | 33 | 3 | 3 |

As onze voltas de Meteor Falls ocorreram em uma sessão. A contagem termina no último registro, sem ligar o fim ao começo. Em Granite Cave cada saída é independente. Três começam em um patamar intermediário e em B2F a volta depende da Mach Bike. Os números reutilizam os ensaios com recursos preparados do #258. O total histórico de 120 voltas em 166 posições acionadas por edição permanece igual. As duas posições sem ensaio em 1F seguem pendentes.

### Quatro desvios a confirmar

Cada [sequência](desvios.tsv) começa sobre uma casa anterior ao salto, cruza o desnível e volta à coordenada de origem. As letras L, O, N e S indicam leste, oeste, norte e sul. A coluna final indica a passagem para a próxima linha. O total considera os deslocamentos do modelo após o primeiro salto, inclusive as transições entre mapas. A duração de animações e os comandos de menu ficam de fora.

| Mapa e partida | Volta calculada | Deslocamentos |
| --- | --- | ---: |
| 0.19 · Rota 104 (29, 51) | Pelas duas entradas de Petalburg Woods | 66 |
| 37.33 · Rota 15 (71, 8) | Entrar na Rota 14, usar Cut em (1, 47) e voltar a oeste | 10 |
| 24.49 · Shoal Cave (19, 3) | Com maré baixa, pelas escadas de 24.47 e 24.48 | 160 |
| 26.14 · Battle Frontier (28, 8) | Usar Surf, descer a cachoeira e passar por Artisan Cave | 236 |

O teste confere o sentido do salto, alturas, colisão, portas recíprocas, conexões, obstáculos e chegada. O objeto de Cut precisa ter o ID completo 386. A busca admite o uso das habilidades e ignora o movimento futuro de NPCs. A execução de scripts e a volta jogável ainda dependem de prova. Consulte também os [desvios da IA 4 para as 46 posições remanescentes do #258](../../provas-gen1-4/ia4/desniveis/retornos/README.md).

### Repetir sem abrir o jogo

Na raiz atual, o verificador da IA 4 recupera a versão #256 e a primeira triagem da IA 2 recupera o #257 em memória. O cruzamento dos percursos usa a edição distribuída e a versão de gravação. Arquivos em `roms/` e baterias são apenas lidos.

```bash
p=Aqui/provas-ia2-gen1-4/retornos-258
a=Aqui/provas-gen1-4/ia4/desniveis
(cd "$p" && sha256sum -c SHA256SUMS)
python3 "$p/conferir.py"
python3 "$a/conferir.py"
python3 "$p/circuitos.py"
python3 -m unittest discover -s tools/hoenn -p 'test_gen1_4_retornos.py'
```

## Cruzamento inicial por posição

A tabela a seguir retrata o levantamento anterior ao cruzamento por patamar acima.

O [cruzamento](mapas.tsv) combina o número do mapa e as coordenadas. Os oito mapas presentes nas duas fontes têm a mesma grade nas bases dos dois ensaios, em Normal e Hard. O teste compara também os resultados de conectividade das duas edições. As quantidades abaixo valem por edição.

| Mapa | Volta observada pela IA 4 | O que falta confirmar |
| --- | --- | --- |
| 24.1 · Meteor Falls | 10 no andar e 44 pelo circuito entre entradas | Os três pares locais, inclusive os patamares intermediários |
| 24.7 · Granite Cave 1F | 6 por outros andares | Duas posições sem ensaio e o par de entradas |
| 24.9 · Granite Cave B2F | 3 por outros andares | O par com os mesmos recursos de deslocamento |
| 4.1 · Lavaridge Gym | 7 saltos acionados com volta pendente | As passagens entre os dois andares e o efeito do quebra-cabeça |
| 24.86 · Magma Hideout | 3 saltos acionados com volta pendente | A presença do NPC no caminho pelo mapa 24.91 |
| 35.103 · Ruby Path | 6 saltos acionados com volta pendente | O trajeto entre as portas |
| 35.111 · Icefall Cave | 9 saltos acionados com volta pendente | Os três pares e os pisos de gelo |
| 35.115 · Dotted Hole | 6 saltos acionados com volta pendente | As passagens entre andares |

São **63 posições com retorno demonstrado, 31 com salto confirmado e volta pendente e duas sem ensaio** nesses oito mapas. Os outros 14 mapas da triagem não aparecem na tabela do #258. A contagem de 120 retornos no #258 inclui mapas fora desta interseção. Preservar todos os saltos até confirmar em jogo se algum par só admite uma direção. Não usar Fly, derrota ou teleporte como retorno.
