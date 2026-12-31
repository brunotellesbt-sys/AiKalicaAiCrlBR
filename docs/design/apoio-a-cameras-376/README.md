# O cais da Rota 12 visto de Lavender

[Aviso #376](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/376) · [Capturas e saves de Normal e Hard](../../../Aqui/apoio-a-cameras-376/README.md) · [Montagem](../../../mods/hoenn/gen1-4-cameras-376/README.md)

Ao seguir de Surf para o sul, o jogador via apenas água à esquerda até o primeiro passo em Coast07. A câmera de Sea000 não recebia o trecho da Rota 12 que fica na diagonal. A correção desenha as tábuas no fundo vazio, desde a borda sul da praia. A cada passo, o cais sobe 16 pixels com o resto do cenário.

Capturas do mGBA em Normal, com a base do #377 à esquerda e a correção à direita. As duas edições têm o mesmo percurso e as mesmas verificações.

**Último passo do canal, antes do estaleiro** · Sea000 (1,5). A ponta do cais aparece ao lado da passagem de Surf.

![Cais da Rota 12 antes e depois](estaleiro.png)

**Saída de Lavender Beach** · Praia (8,55). A parte superior do tablado já entra no canto inferior esquerdo.

![Saída da praia antes e depois](praia.png)

## Outras divisas do #374

O mGBA confirmou o retorno pelos dois canais abaixo. Os exemplos abaixo se referem ao diagnóstico anterior ao #381. Os registros estão em `sobreposicoes/` nos ZIPs das duas edições.

| Divisa | O que o jogador consegue fazer | O que a câmera do outro lado mostra na mesma posição |
|---|---|---|
| Sea040 ↔ Coast23 | De (9,9), seguir para oeste até (8,9) e voltar. | Tablado da Rota 12 em J503 (23,54). |
| Sea495 ↔ Coast01 | De (1,25), passar por (0,25) e alcançar Sea509 (16,1). | Orla e fachada do porto de Birth Island em J717 (16,3) e (15,3). |

Copiar o cais sobre essas casas esconderia a passagem. A IA A ampliou as duas costas e corrigiu também Seven Island em [#381](../vistas-376/README.md). O apoio conferiu a [retomada de Surf](../apoio-a-retornos-376/README.md) nos dois canais.
