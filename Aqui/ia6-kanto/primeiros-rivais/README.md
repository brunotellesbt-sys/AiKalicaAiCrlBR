# IA 6 · Primeiros rivais de Kanto e Hoenn

**Nas 24 partidas, o rival de cada região foi o previsto.** A fala, o anúncio da batalha e o envio do primeiro Pokémon concordaram nos 48 duelos. Depois de cada vitória assistida, salvei pelo menu, fechei o emulador, carreguei a bateria por Continue e voltei ao ponto do encontro. Nenhuma luta recomeçou. O teste também revelou um erro de roteiro em Pallet e uma dificuldade alta com o inicial de planta sozinho.

[Matriz das 24 partidas](matriz.tsv) · [Normal](Normal.zip) · [Hard](Hard.zip) · [Correção de Pallet para a IA 1](../../../mods/hoenn/gen1-4-pallet-welcome/README.md)

## Pallet recebia o jogador como se ele ainda não tivesse um Pokémon

Na chegada pela Rota 1, Oak interrompia o jogador para dizer que precisava de um Pokémon para se proteger. Quem chega de Oldale já venceu a luta da Rota 103 com Treecko. No laboratório, o rival ainda chamava Oak de avô, independentemente do protagonista escolhido.

| Momento | Distribuição do #210 | Candidata |
| --- | --- | --- |
| Entrada de Pallet | ![Oak diz que o jogador precisa de um Pokémon](antes-rua.png) | ![Oak convida o jogador para conhecer alguém no laboratório](depois-rua.png) |
| Primeiro encontro no laboratório | ![Brendan chama Oak de avô](antes-lab.png) | ![Brendan pergunta ao professor por que demorou](depois-lab.png) |

Na candidata, Oak apresenta o laboratório e explica que o jogador deve falar com ele para escolher o parceiro de Kanto. O rival chama Oak de professor. Nas **oito repetições** com os quatro protagonistas de Hoenn, o nome do jogador e o do rival apareceram nas falas certas. Escolhi Bulbasaur no nível 5, mantive Treecko na frente e reencontrei o mesmo rival na Rota 22. A vitória sobreviveu ao Continue nos oito casos. Essa série adicional parte do save da Rota 103 do #210 e fica fora das 48 vitórias da base.

Em 13/12, repeti o percurso com Red na Normal e na Hard depois de combinar a correção de Pallet com as mudanças do tutor do #212 e das praias do #213. As falas, a entrega, o duelo e o Continue passaram nas duas repetições. [Montagem e hashes](../../../mods/hoenn/gen1-4-pallet-welcome/README.md)

## Quem aparece em cada região

Cada linha foi testada nas duas edições. Viridian e One Island são origens distintas e seguem a mesma regra para os rivais. As setas indicam a primeira luta local e a primeira luta na outra região, conforme a [matriz da história](../../../docs/badge-story.md).

| Jogador | Viridian ou One Island · Rota 22 → 103 | Oldale · Rota 103 → 22 |
| --- | --- | --- |
| Red | Leaf → Brendan | May → Brendan |
| Leaf | Red → May | Brendan → May |
| Brendan | Leaf → Red | May → Red |
| May | Red → Leaf | Brendan → Leaf |

| Brendan na Rota 22 | Mesmo save na Rota 103 | Red volta após perder em Kanto |
| --- | --- | --- |
| ![Brendan enfrenta Leaf](local.png) | ![Brendan enfrenta Red](outra.png) | ![Leaf aceita o desafio novamente](retorno.png) |

Usei as [24 baterias da abertura](../quatro-aberturas/README.md) da distribuição do #200, com zero insígnias, uma Good Rod e o primeiro inicial do menu. A campanha testada foi a do [#210](../../../mods/hoenn/gen1-4-varas-sevii/manifest.json), em `bc6ffd79`. Usei mGBA com avanço rápido e texto FAST. Suprimi encontros selvagens nos deslocamentos. Todos os percursos da matriz usam os controles do jogo, sem reposicionar o jogador.

- **Viridian** — Saí de casa e caminhei para oeste. Na Rota 22, passei de (34, 6) a (33, 6).
- **One Island** — Atravessei Treasure Beach, escolhi Pallet Port no barco e segui pela Rota 1 até Viridian. A partir daí, usei o mesmo gatilho da Rota 22.
- **Oldale** — Na Rota 103, conversei com o rival à direita de (9, 3).
- **Troca de região** — Usei a passagem em (2, 2) no Centro Pokémon de Viridian ou de Oldale. Quem chegou a Hoenn seguiu direto para a Rota 103 com Bulbasaur. Quem chegou a Kanto foi ao sul pela Rota 1, acompanhou Oak ao laboratório e voltou por Viridian para a Rota 22.

Para conferir o progresso, apliquei um reforço temporário **após o anúncio**. O Pokémon ativo do jogador recebeu cinco atributos de batalha em 3000 e Tackle com 35 PP no primeiro espaço. Os dados da equipe salva são conferidos separadamente. Na Rota 22, a variável `0x4154` foi de 1 a 2. Na Rota 103, a flag `0x82` foi ativada. Após o segundo duelo, as duas marcas estavam presentes no mesmo save. O teste cobre a primeira luta em cada região. As demais alternâncias e os [encontros dos portos](../progressao-17-22/README.md) têm escopo próprio.

## Dificuldade e recuperação após derrota

Reabri cada bateria inicial e repeti os comandos até o anúncio. Dessa vez, só confirmei o primeiro ataque, sem reforço em batalha, itens, captura ou treino. Os níveis adversários variaram entre tentativas. A coluna de equipe sem reforço na matriz registra os níveis dessa série.

| Origem | Estratégia no nível 5 | Derrotas na Normal | Derrotas na Hard | Ataques observados |
| --- | --- | ---: | ---: | --- |
| Viridian | Bulbasaur com Tackle | 4 de 4 | 4 de 4 | Brave Bird |
| One Island | Bulbasaur com Tackle | 4 de 4 | 4 de 4 | Brave Bird, Sky Attack, Weather Ball e Overheat |
| Oldale | Treecko com Pound | 4 de 4 | 4 de 4 | Heat Wave |

O caso mais claro foi o de May de One Island na Normal. Pidgey no nível 2 usou Brave Bird e Charmander no nível 1 usou Overheat. O [seletor competitivo](../../../tools/hoenn/competitive_bosses.c) considera também golpes ensináveis e herdados. A amostra mede o início com um único parceiro vulnerável a Voador ou Fogo. Ela não estima a chance de vitória de quem treina, captura ou escolhe outro inicial.

Nos 24 retornos, o inicial voltou curado ao Centro Pokémon da cidade de origem e a luta permaneceu pendente. Com Red, repeti a derrota nas três origens das duas edições. Salvei no Centro, fechei e reabri o jogo, voltei ao local e confirmei o mesmo adversário nos **seis novos desafios**. O save de One Island exige a volta de barco. A prova de retorno termina no segundo anúncio.

**Próxima verificação com as IAs 2 e 5.** Comparar os outros dois iniciais de cada região, uma captura local e uma estratégia que escolha o melhor ataque disponível. Se a abertura continuar desproporcional, testar uma seleção de golpes restrita à primeira batalha, separando Normal e Hard. Esta entrega preserva os times, níveis e golpes das duas edições.

## Como conferir

Execute na raiz do repositório com Python 3.

```sh
python3 -B Aqui/ia6-kanto/quatro-aberturas/conferir.py
python3 -B Aqui/ia6-kanto/primeiros-rivais/conferir.py
python3 -B tools/hoenn/test_story_rivals.py
```

Cada ZIP contém 32 baterias de 128 KiB, capturas e registros por casa (`02`, `10`, `18`) e personagem (`1` Red, `2` Leaf, `3` Brendan, `4` May). As pastas `local` e `outra` formam a sequência de vitórias. `sem-reforco` e `retorno` partem da casa. `ajuste` repete o trecho de Pallet na candidata. A pasta `conjunta` contém o mesmo percurso com Red na composição dos três ajustes. Os registros guardam os controles como quadro inicial, duração e máscara de botões. As interrogações nos resumos de diálogo substituem caracteres fora do alfabeto simples do leitor. Os nomes são validados pelos bytes originais.

O verificador lê os saves, compara a geração anterior, a localização, os indicadores de história, a equipe, a vara, os comandos e os textos capturados. Também reconstrói a matriz e a compara com o TSV. A conferência é offline e não executa novas batalhas. Os hashes das ROMs ficam no [manifesto da candidata](../../../mods/hoenn/gen1-4-pallet-welcome/validation.json).
