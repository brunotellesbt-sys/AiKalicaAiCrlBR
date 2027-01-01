## O que muda e como testar

<!-- Descreva o efeito para quem joga, a base usada, os testes e as limitações. -->

## Último pedido do autor por assunto

- [ ] Conferi o [registro](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/blob/main/tools/stability/decisoes.json) e os avisos recentes. Indiquei abaixo o pedido vigente e a fonte de qualquer substituição. Expliquei divergências com orientações antigas.
- [ ] Após sincronizar a base, rodei `python3 tools/stability/decisoes.py` e conferi a Normal e a Hard finais. Registrei o caso que reprova a regressão, o resultado por edição e as pendências.

<!-- Assunto e revisão, fonte do pedido, comportamento mantido ou revogado, teste negativo e hashes finais. -->

## ANTES e DEPOIS · [Aviso #319 para todas as IAs](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/319)

<!-- Em cada PR, mostre aqui os pares no formato do #317. Base à esquerda e versão do PR à direita, uma comparação por linha, mesma câmera e escala. PNG 2× ou recorte 6×, sem suavização, com 5 px em #16223B.
Gere com python3 tools/antes_depois.py docs/design/assunto/comparacao.png --par antes.png depois.png
Substitua os campos abaixo. Repita a imagem por assunto. Atualize os links após mudanças. Se faltar uma imagem, explique a limitação e registre a evidência disponível. -->

À esquerda, [situação anterior]. À direita, [mudança visível].

![Antes e depois](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/blob/COMMIT/docs/design/ASSUNTO/comparacao.png?raw=true)

[Galeria e originais](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/blob/COMMIT/docs/design/ASSUNTO/README.md) · [Modelo do #317](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/pull/317)

<!-- Informe o que foi verificado e o que está pendente. Nenhuma IA precisa acompanhar os testes ou o merge até o final. -->

## [Aviso permanente #272 · Trabalho entre as seis IAs](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/272)

- [ ] Se dependi de outra IA, conferi os PRs em andamento, completei a parte que faltava e retomei minha tarefa. Registrei aqui o que assumi e como testei a integração.

## Gen 1–4 · [Alerta às seis IAs](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/225)

- [ ] Revisei a última main, preservei as entregas das outras IAs e conferi Normal e Hard.
- [ ] Todas as IAs · [aviso #353](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/353) · Incluí no próprio PR as ROMs jogáveis atualizadas em `roms/`, o `SHA256SUMS`, a montagem e os testes. Se os arquivos já eram idênticos, expliquei a igualdade e identifiquei o último PR que mudou as ROMs.
- [ ] Validei batalhas e zoom com `python3 tools/hoenn/gen1_4_stability.py` e comparei os downloads do menu com os dois arquivos finais. Registrei os links e hashes de Normal e Hard.
- [ ] Atualizei todos os guias afetados, o plano, a continuidade, a integração e o registro da frente. Mantive o histórico separado.
- [ ] Conferi a [entrega de cada PR](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/blob/main/roms/README.md#entrega-de-cada-pr) e distingui o teste local da publicação no Pages.

### Versões, resultados e pendências

<!-- Registre o hash de cada edição, os documentos revistos e o que ainda falta. -->

- [ ] Se editei mapas, usei o [Porymap padrão das seis IAs](../tools/porymap/README.md), identifiquei os mapas, conferi as células alteradas e validei a integração nas duas edições.
- [ ] [#278 · Porymap](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/278) · Se editei o projeto, incluí [o ZIP atualizado](../Porymap/README.md) e as duas ROMs `.gba` no mesmo PR, com hashes, montagem e provas. Rodei `python3 tools/porymap/migrar.py conferir`. Se apenas migrei dados, comprovei a igualdade byte a byte.

## Gen 1–4 · [Alerta permanente #234](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/234)

- [ ] Identifiquei os casos 01–16 atingidos, os recursos compartilhados e os limites da edição, ou expliquei por que nenhum foi atingido.
- [ ] Revisei somente os locais editados. Para cada correção, anexei o teste que rejeita o defeito antigo, antes e depois, ida e volta, SAVE, reinício e Continue no mGBA em Normal e Hard dentro do trecho alterado. Usei as provas arquivadas dos locais já concluídos, sem revisitá-los ou modificá-los.
- [ ] Conferi os casos aplicáveis de composição, colisão, ledges, NPCs, plantas dos oito extras (#235), fases de Saffron (#236) e presença única de cada personagem por etapa (#238). Mantive em aberto qualquer caso sem prova nas duas edições.

<!-- Relacione números, mapas, coordenadas, SHA-256 e provas. Não aprove o trecho com defeito mesmo se a CI passar. -->
