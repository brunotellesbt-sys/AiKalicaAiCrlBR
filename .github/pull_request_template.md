## O que muda e como testar

<!-- Descreva o efeito para quem joga, a base usada, os testes e as limitações. -->

## [Aviso permanente #272 · Trabalho entre as seis IAs](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/272)

- [ ] Se dependi de outra IA, conferi os PRs em andamento, completei a parte que faltava e retomei minha tarefa. Registrei aqui o que assumi e como testei a integração.

## Gen 1–4 · [Alerta às seis IAs](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/225)

- [ ] Revisei a última main, preservei as entregas das outras IAs e conferi Normal e Hard.
- [ ] Se o jogo mudou, incluí as duas ROMs em `roms/`, o `SHA256SUMS`, a montagem e os testes. Se os hashes ficaram idênticos, expliquei o motivo abaixo.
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
