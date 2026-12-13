# IA 6 · Os seis iniciais contra o primeiro rival

**O nível do adversário foi o sinal mais forte de dificuldade.** Nos 192 duelos, houve 82 em que pelo menos um adversário tinha nível igual ou superior ao do inicial no anúncio. O jogador perdeu os 82. Em 94 dos 96 pares, trocar o golpe escolhido conservou o resultado. A recomendação é testar os golpes do rival de abertura antes de alterar a dificuldade da campanha inteira.

[Matriz de 192 resultados](matriz.tsv) · [Saves e telas da Normal](Normal.zip) · [Saves e telas da Hard](Hard.zip) · [Verificador](conferir.py) · [Hashes dos arquivos](SHA256SUMS)

## Quantas vezes Red venceu

Cada célula mostra vitórias por duelos. O [#215](../../../mods/hoenn/gen1-4-fachadas-tutor/manifest.json) é a série principal. No [#221](../../../mods/hoenn/gen1-4-escadas-ligas/manifest.json), reabri os 24 saves por Continue e repeti um par por save. Os níveis vieram de novos sorteios. A diferença entre colunas não mede o efeito da atualização.

| Edição e encontro | #215 só inicial | #215 com captura | #221 só inicial | #221 com captura |
| --- | ---: | ---: | ---: | ---: |
| Normal · Leaf na Rota 22 | 0/18 | 6/18 | 0/6 | 0/6 |
| Normal · May na Rota 103 | 2/18 | 6/18 | 0/6 | 4/6 |
| Hard · Leaf na Rota 22 | 0/18 | 2/18 | 0/6 | 2/6 |
| Hard · May na Rota 103 | 2/18 | 10/18 | 0/6 | 4/6 |
| **Total** | **4/72** | **24/72** | **0/24** | **10/24** |

A captura tem três efeitos possíveis. Ela traz uma reserva, dá experiência ao inicial e muda a média de níveis usada na luta. **Nove dos 12 iniciais subiram de nível** ao capturar. A reserva entrou depois do nocaute do inicial em 14 das 24 vitórias das duplas no #215 e em 3 das 10 no #221. Os grupos solo e dupla têm níveis diferentes, inclusive do lado adversário. As frações descrevem estes saves, sem estimar a chance de vitória de qualquer jogador.

Nas 56 tentativas do #215 e nas 26 do #221 com pelo menos um adversário no nível do inicial ou acima, nenhuma equipe venceu. As quatro vitórias solo ocorreram contra May com um único Pokémon de nível 1 ou 2. As três estratégias que faltam comparar são treinar antes do desafio, escolher outra captura e usar golpes de status.

## Três casos para reproduzir

As pastas ficam dentro do ZIP da edição. As telas com prefixo `a-` mostram a primeira posição do menu. As com `b-` mostram a terceira.

- **A escolha mudou o resultado.** Na Normal, em `103/1/215/solo/37`, o mesmo Treecko de nível 5 enfrentou Torchic de nível 1. Com Pound, venceu no segundo ataque. Com Leafage, golpe de planta resistido por Torchic, recebeu Overheat e depois Heat Wave e perdeu. O outro par que mudou foi Torchic contra Mudkip em `103/2/215/solo/37`, também a favor do primeiro golpe.
- **A captura decidiu a luta.** Na Hard, em `103/3/221/dupla/0`, o Treecko de May derrubou Mudkip com Bullet Seed. Volbeat entrou e venceu usando Tackle nas duas tentativas.
- **O golpe do menu pode mudar.** Na Hard, em `22/3/215/dupla/0`, Squirtle derrotou Pidgey, chegou ao nível 9 e aprendeu Rapid Spin no lugar de Tackle. A tabela registra a primeira seleção. O arquivo `resultado.json` registra as escolhas seguintes, inclusive a troca de golpe na mesma posição.

## Como o teste foi feito

1. No #215, comecei 12 partidas com Red, três em Viridian e três em Oldale por edição. Escolhi cada inicial no menu do professor e salvei pelo jogo com nível 5, zero insígnias, a Good Rod do pai e cinco Poké Balls.
2. A partir de cada save, capturei um Pokémon na grama da própria rota. Encontrei Ledyba ou Carnivine na 22 e Snorunt ou Volbeat na 103. Usei uma Poké Ball em cada captura registrada. Voltei ao Centro Pokémon, curei a dupla e salvei na rua. As 12 baterias guardam também a geração anterior, que o verificador compara com a partida solo.
3. Usei o mGBA com avanço rápido e texto FAST. Suprimi encontros selvagens nos deslocamentos e reativei os encontros na grama para capturar. Caminhei até (33, 6) na Rota 22 ou falei com May à direita de (9, 3) na 103. No #215, esperei 0, 37 ou 91 quadros na cidade antes de caminhar. No #221, saí sem espera adicional. O relógio e o sorteio podem mudar os níveis ao repetir o caminho.
4. Para cada par, salvei o estado temporário do emulador no anúncio do desafio. Joguei com o primeiro golpe e restaurei esse estado para escolher o terceiro. A confirmação inicial ocorre no mesmo quadro relativo, com a mesma decisão inicial do rival. O registro inclui o SHA-256 dos dados das duas equipes em memória antes de cada tentativa. Repeti a posição escolhida enquanto o inicial lutou. Quando caiu, mandei a reserva e usei a primeira posição dela. As batalhas ocorreram sem itens, reforço de atributos ou edição de equipe.
5. Após a luta, conferi os PS e o retorno ao mapa. Vencer avançou o evento da rota. Perder levou Red ao Centro Pokémon com o encontro pendente. Os saves publicados são anteriores ao duelo. O [teste do #214](../primeiros-rivais/README.md) cobre os quatro protagonistas, Sevii, a outra região e a persistência das vitórias assistidas.

## Próximo teste de balanceamento

O [seletor competitivo](../../../tools/hoenn/competitive_bosses.c) inclui as classes de rival e considera golpes de ensino e de ovo além dos aprendidos até o nível da luta. Isso explica como golpes de alta potência podem entrar tão cedo. O repertório observado de Pidgey inclui Sky Attack, Double-Edge, Brave Bird e Roost. O de Torchic inclui Overheat, Last Resort, Heat Wave e Fire Blast. Os mesmos conjuntos apareceram nas duas versões e dificuldades.

**Proposta para as IAs 2, 5 e 6.** Fazer um ensaio restrito à primeira luta local. A IA 5 pode comparar a seleção atual com golpes aprendidos por nível, garantindo uma opção de dano. A IA 2 pode conferir os parâmetros da Hard. A IA 6 pode repetir os 24 saves mantendo fixos os níveis, atributos e espécies entre as variantes e contar quantas vezes o jogador consegue agir antes de perder. Começar pelos treinadores 1083–1085 de Leaf e 529, 532 e 535 de May. Conferir depois os demais protagonistas, o primeiro desafio na outra região e os reencontros. Este lote mantém as regras e as ROMs existentes.

## Conferência sem o emulador

Com Python 3.11 ou mais recente, a partir da raiz do repositório, execute

```sh
cd Aqui/ia6-kanto/iniciais
sha256sum -c SHA256SUMS
python3 -B conferir.py
python3 -B conferir.py --tsv | diff -u matriz.tsv -
```

O verificador lê os setores das baterias, confere equipes, inventário e indicadores da história, compara as duas tentativas com o anúncio, valida os comandos e as dimensões das telas e recompõe a tabela. O relógio de quadros do controle continua a contar após restaurar o estado. A coluna de ações conta mensagens de uso de golpe observadas em intervalos de 50 quadros e pode omitir mensagens breves. A leitura dos registros não reexecuta a luta.
