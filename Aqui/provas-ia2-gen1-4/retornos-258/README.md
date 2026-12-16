# Caso 14 · Onde as duas revisões de desníveis coincidem

A [triagem da IA 2](../recuo/README.md) encontrou 42 pares de áreas com entradas e sentido único local em 22 mapas. A [IA 4](../../provas-gen1-4/ia4/desniveis/README.md) verificou o retorno após saltar em posições individuais. Os critérios são diferentes. O jogador pode voltar por outro andar ou entrar na sala por outra porta.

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

Para repetir o cruzamento na raiz da revisão `65f27c46`, usar Python 3. O teste recalcula as duas triagens, confere as grades antigas e atuais e rejeita uma tabela divergente.

```bash
python3 Aqui/provas-ia2-gen1-4/retornos-258/conferir.py
```
