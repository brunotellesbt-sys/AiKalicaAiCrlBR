# Caso 14 · Desvios pelos outros andares

A [tabela de rotas](rotas.tsv) cobre os 46 saltos que ainda estavam sem registro de volta no [ensaio do #258](../README.md). Nas duas edições, a busca chega à coordenada de partida em 44 casos e ao mesmo patamar em dois. **São caminhos calculados. Continuam comprovadas no emulador 120 voltas em 166 saltos por edição.** Os 98 blocos fora da amostra permanecem fora desta análise.

A IA 4 estendeu a [triagem local da IA 2](../../../../provas-ia2-gen1-4/retornos-258/README.md) para incluir escadas, poços e condições dos eventos. Dos 46 saltos, 31 correspondem a oito dos 42 pares com sentido único local. As três fileiras de Fortree formam um circuito dentro do ginásio e ficam fora desses 42 pares. Nenhum caso justifica remover terreno com as provas disponíveis.

| Local | Saltos | Pares da triagem | O que o desvio exige |
| --- | ---: | ---: | --- |
| Lavaridge, 4.1 | 7 | 2 | Para a fileira de y=13, combinar a aproximação com os comandos arquivados dos oito poços. Para y=15, projetar um passo a leste ao sair do poço de (5,14). |
| Fortree, 12.1 | 15 | 0 | Usar os outros dois saltos para completar o circuito. A posição dos portões giratórios ainda precisa de prova. |
| Magma Hideout, 24.86 | 3 | 1 | Chegar a Maxie em 24.91 e separar a volta antes e depois do evento. |
| Ruby Path, 35.103 | 6 | 1 | Passar pelas escadas de 35.104 a 35.108. Os saves têm a flag de ocultação das pedras `0x1ABB` ativa. |
| Icefall Cave, 35.111 | 9 | 3 | Três rotas exigem Surf e Waterfall em 35.110. Seis supõem queda na segunda passagem sobre gelo fino, três delas também exigem deslizar em 35.112. |
| Dotted Hole, 35.115 | 6 | 1 | Combinar os acessos locais com as seis transições arquivadas. Seguir norte, oeste, leste e sul nos subsolos e usar a escada de (11,7) para voltar a (13,5). |

## Ida e volta entre entradas

A [tabela por par de áreas](pares.tsv) parte de uma casa para dentro de cada porta. Há nove combinações de portas para oito pares de áreas, pois a área 158 de Magma Hideout tem duas entradas. Cada ida cruza um dos saltos da triagem. A volta começa no fim da ida com o mesmo conjunto de objetos, as mesmas habilidades admitidas e as rachaduras produzidas no gelo. Os comandos da tabela por par podem diferir dos percursos individuais de cada salto.

Com as condições registradas nos [saves do canal do #266](../../paginas-estojo/README.md#cartão-na-saída-do-canal-com-o-par-integrado), a grade admite ida e volta nos oito pares. Com os saves usados no #258, sete pares mantêm os mesmos caminhos. O oitavo é o de Magma Hideout. Os dois conjuntos de saves são amostras independentes. O teste lê o estado dos objetos em cada uma, sem levar o jogador aos locais.

## Magma Hideout

O [ensaio antigo da missão](../../../../../tools/hoenn/validate_submarine_story.py) colocou o jogador em (16,22) para iniciar a conversa. Há colisão ali nas duas edições Gen 1–4. A [vitória registrada](../../../../../mods/hoenn/playable-validation/submarine-story/submarine-story.json) é de outra versão e não demonstra a aproximação atual.

Para os três saltos de (20–22,24), o caminho começa no pouso em y=25. Passa por 24.87 e 24.89 e chega a **24.91 (15,21), a oeste de Maxie**. O objeto 6 ocupa (16,21) nos dois saves. A busca com todos os objetos presentes para nessa passagem.

O script do objeto contém a batalha com o treinador 601, a remoção do objeto 6 e a ativação de `0x359`. No segundo cálculo, liberar só (16,21) permite continuar por 24.92 e 24.93 até a posição de partida em 24.86. A marca `[Maxie]` na tabela separa os dois cálculos. A vitória e a posição do jogador após a cena ainda dependem do jogo. **Essa hipótese envolve mudança de etapa e não comprova volta na mesma etapa.**

Em outra verificação, os saves do #266 já têm o treinador 601 vencido, a flag `0x359` ativa e as variáveis `0x4058` e `0x40A0` em 2. Mantendo essas condições desde o início, a ida sai de (20,23), cruza (22,24) e alcança tanto (10,33) quanto (25,33). Os dois retornos passam por 24.87, 24.89, 24.91, 24.92 e 24.93 até (20,23). Recolocar apenas Maxie no modelo impede ambos os retornos. O teste separa o efeito do evento do efeito do salto.

## Como conferir

O [verificador](rotas.py) lê as coordenadas de partida e pouso de `amostra.json` em [provas.zip](../provas.zip), valida as somas das ROMs do #256 e dos [saves de 24 insígnias](../../../../provas-ia2-gen1-4/24-insignias/) e compara pisos transitáveis, desníveis, objetos e passagens dos 26 andares com a [Normal e a Hard](../../../../../roms/SHA256SUMS) de `b354b168`. As somas atuais começam com `b0607e50` e `148f29e7`. Nenhum arquivo de jogo ou save é gravado.

Em cada linha, `par_IA2` identifica as áreas antes e depois do salto. O desvio começa no pouso. N, S, L e O indicam deslocamentos na grade. Cada `>` indica uma chegada ou a pausa para o evento. A busca respeita colisões, altura, sentido dos saltos e posições iniciais dos objetos. Não simula batalhas, tempo dos comandos ou todo o estado dos quebra-cabeças. Exclui viagens rápidas, recargas e saídas para outras localidades.

Os [oito poços](../../ginasios/flannery.py) usam os registros da [Normal](../../ginasios/revisao/Normal/lavaridge/percurso.json) e da [Hard](../../ginasios/revisao/Hard/lavaridge/percurso.json). A simulação confere os comandos desde a entrada, inclusive o passo para salvar. A volta calculada encontra a trilha em (13,17) sem sair do ginásio. O poço de (12,12) desembarca em (13,12). Para o de (5,14), o desembarque em (6,14) é uma hipótese. A coluna `fim` distingue esses dois patamares da posição de origem. As portas de Dotted Hole vêm dos registros da [Normal](../../mapas/dotted-Normal.json) e da [Hard](../../mapas/dotted-Hard.json).

Na raiz do repositório, execute com Python 3.12 e sem `-O`.

```sh
pasta=Aqui/provas-gen1-4/ia4/desniveis/retornos
python "$pasta/rotas.py"
python -m unittest discover -s "$pasta"
```

Os [testes](test_rotas.py) conferem a tabela e rejeitam, entre outros erros, a passagem por Maxie antes da batalha, um pouso ocupado, uma escada ausente e o desembarque sobre a boca do poço. Os registros do #258 continuam intactos. O [caso 14](../../../../alerta-visual-234/README.md) segue aberto. Só repetir controles no trecho efetivamente editado.
