# IA 6 · Quatro protagonistas em três cidades

**Nas 24 partidas novas, o protagonista escolhido no caminhão permaneceu após Continue.** Oak ofereceu os iniciais de Kanto em Viridian e One Island. Birch ofereceu os de Hoenn em Oldale. Em todos os casos o pai entregou uma Good Rod depois da escolha do inicial. Houve uma falha de posicionamento ao voltar para a casa de One Island, também reproduzida nas outras seis ilhas.

[Provas da Normal](Normal.zip) · [Provas da Hard](Hard.zip) · [Correção para a IA 1](../../../mods/hoenn/gen1-4-sevii-homes/README.md) · [Decisões de roteiro](../../roteiros-gen1-4/decisoes.md)

## Entrada das casas em Sevii

| Antes, ao entrar | Na candidata | Para baixo na candidata |
| --- | --- | --- |
| ![Brendan na ponta do tapete](antes.png) | ![Brendan no centro](depois.png) | ![Brendan na rua de One Island](volta.png) |

Reabri pela opção Continue as [baterias de quarto do #197](../interiores/README.md). São partidas avançadas com residência preparada. Desci, saí pelo centro do tapete, voltei pela fachada e mantive o direcional para baixo por 60 quadros. O ensaio anterior tinha provado o caminho do quarto à rua. Aqui o teste começa outra vez assim que o personagem **entra vindo da rua**.

| Casa | Ponto na rua | Ao tentar voltar direto no #200 | Com o reparo nas três montagens |
| --- | --- | --- | --- |
| Viridian, controle | 25, 12 | Saiu | Saiu |
| One Island | 19, 10 | Ficou na sala | Saiu |
| Two Island | 33, 10 | Ficou na sala | Saiu |
| Three Island | 12, 7 | Ficou na sala | Saiu |
| Four Island | 25, 27 | Ficou na sala | Saiu |
| Five Island | 12, 7 | Ficou na sala | Saiu |
| Six Island | 16, 18 | Ficou na sala | Saiu |
| Seven Island | 11, 10 | Ficou na sala | Saiu |

Cada linha teve o mesmo resultado na Normal e na Hard. Na base, **esquerda e depois baixo** levou à rua em todas as ilhas. Na candidata, a chegada já ocorre no centro do tapete. Os controles são idênticos até o fim da primeira tentativa. A comparação inclui 16 percursos por montagem, contando Viridian. O teste passou com o reparo sobre o #200, com AREA do #202 e na montagem local de Surf v12 do #205 com as varas do #204. Esta última também repetiu a retomada dos oito saves de One Island e a trava da porta antes do inicial. A validação cobre o percurso das casas. As provas de Surf, da Pokédex e das demais varas ficam nos PRs de origem.

Também gravei pelo menu em (5, 8) na One Island do #200 com Red. Nas duas edições, a candidata manteve essa posição no Continue. Saí pela esquerda e para baixo. Ao entrar novamente, apareci em (4, 8) e pude sair direto. Nenhum save foi deslocado à força.

## Partidas do zero no #200

| Escolha de Brendan | Entrega da vara | Porta antes de obter o inicial |
| --- | --- | --- |
| ![Seleção no caminhão](escolha.png) | ![Good Rod na Hard](vara.png) | ![Oak precisa entregar o inicial](bloqueio.png) |

| Local de início | Primeira opção do professor | Normal | Hard |
| --- | --- | --- | --- |
| Viridian | Bulbasaur, nível 5 | 4/4 | 4/4 |
| One Island | Bulbasaur, nível 5 | 4/4 | 4/4 |
| Oldale | Treecko, nível 5 | 4/4 | 4/4 |

Cada linha inclui Red, Leaf, Brendan e May. Iniciei o mGBA com uma bateria vazia, ativei texto FAST e mantive o avanço rápido. Usei só os controles, sem editar posição, equipe, bolsa ou progresso. Na pergunta inicial selecionei GIRL para Red e Brendan e BOY para Leaf e May. O menu posterior dos quatro protagonistas definiu a identidade e o gênero gravados. A primeira pergunta é redundante para essa escolha. A proposta de simplificar a abertura continua separada.

Falei com o pai antes de obter o inicial, escolhi o primeiro parceiro e voltei ao pai com zero insígnias. A vara só apareceu na segunda conversa. Gravei pelo menu, fechei o emulador, iniciei outro processo e selecionei Continue. A terceira conversa manteve uma unidade e os dois registros dos pescadores. Saí, entrei de novo e voltei à rua. Na candidata repeti a retomada dos oito saves de One Island. Em duas partidas adicionais com Leaf, uma por edição, tentar sair sem inicial levou ao aviso de Oak e devolveu a personagem à sala.

O recorte exercita três das 31 cidades com todos os protagonistas. A [verificação anterior das entregas](../../../mods/hoenn/gen1-4-good-rod/README.md) cobre outras casas com saves preparados. Permanecem fora desta amostra as batalhas de rival e a campanha completa.

## Conferência

Execute na raiz com Python 3 sem otimização.

```sh
python3 Aqui/ia6-kanto/quatro-aberturas/conferir.py
```

O verificador lê as baterias de 128 KiB, valida os setores usados, confere personagem, gênero, origem, residência, mapa, equipe e quantidade decifrada da Good Rod. Também compara estados, sequências de controles e hashes. Os PNGs permitem conferir os diálogos. Para repetir no jogo, use uma cópia de `jogo.sav` da edição correspondente e Continue no menu.

- `casas/NN/H` reúne as partidas novas do #200. As casas 02, 10 e 18 correspondem a Viridian, One Island e Oldale. Os números de 1 a 4 representam Red, Leaf, Brendan e May.
- `retomada/H`, `lateral` e `inicial` registram na candidata o Continue da casa 10, a bateria gravada na posição antiga e o bloqueio antes do inicial.
- `portas/NN` usa as baterias do #197. As pastas `base`, `patch` e `area` correspondem ao #200, ao #200 com o reparo e à composição do reparo com o #202. A pasta `both` traz a composição local dos PRs #204 e #205 com o reparo. As respectivas retomadas e a trava estão em `conjunta`. Na Normal, `salas/NN` complementa a visão da entrada com a parte superior de cada sala.
