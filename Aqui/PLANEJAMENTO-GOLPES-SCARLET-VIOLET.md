# Planejamento de golpes e repertórios de Pokémon Scarlet e Violet

**[Quarto golpe](ia5-camaras-e-treino/golpes/quarto/README.md)** · Após o #371, nove Pokémon de seis treinadores mantêm a alternativa quando o golpe histórico entra no quarto espaço. O Magnemite de Aidan conserva Swift e recebe Sonic Boom no nível 17.

**[Revisão dos 73 registros](ia5-camaras-e-treino/golpes/legado/README.md)** · Após o #370, 39 das 384 ocorrências por edição receberam alternativas abaixo do nível. Das 345 preservadas, 266 têm fonte histórica por nível, 60 passaram por Sketch, 17 vieram da linhagem de Victreebel e duas têm marca de transferência. A [tabela](ia5-camaras-e-treino/golpes/legado/decisoes.tsv) registra a decisão de cada caso.

**15/12 · [Nicolas após o #252](ia5-camaras-e-treino/golpes/nicolas/README.md).** O registro 3358 agora conserva Slam só quando Victreebel já pode tê-lo aprendido como Bellsprout. O golpe provisório é Knock Off por máquina. Nas 5.220 equipes por edição, a única troca ocorreu no nível 37. Restam 384 sinalizações em 73 registros. Conferir a retenção de Acid, Stun Spore, Wrap e Slam ao evoluir antes de alterar os 17 casos compatíveis por nível.

**14/12 · [Linhagens no #248](ia5-camaras-e-treino/golpes/manuais/README.md#o-que-falta-após-o-248).** As 385 sinalizações por edição correspondem a 66 combinações de espécie e golpe. A consulta completa encontrou 17 ocorrências de Victreebel com fonte por nível e uma de Slam antes do nível 47. Preservar a contagem até validar a regra no jogo.

**13/12/2026 · Após o #232.** A IA 5 [revisou os 144 registros da Gen 1–4](ia5-camaras-e-treino/golpes/manuais/README.md). O jogo agora considera o nível da equipe e corrige os repertórios de Dianne e Owen. Restam 385 das 766 ocorrências em 73 registros, com fontes históricas, pré-evoluções ou Sketch. Frustration foi medido com três valores de amizade. Seguem pendentes os percursos normais, selvagens, presentes, demais efeitos e fontes oficiais.

**Em andamento desde 12/12/2026.** A IA 5 [comparou as duas Gen 1–4 do #205](ia5-camaras-e-treino/golpes/README.md) e mediu a divisão por golpe nos 30 turnos de controle. Na base do #210 corrigiu o [tutor de Two Island](ia5-camaras-e-treino/golpes/menus/README.md) e validou o aprendizado de Swampert, os ícones das três categorias, a cobrança, Surf e os PP em 16 saves. O #215 integrou o tutor.

**13/12/2026.** A [revisão de formas e equipes da Gen 1–4](ia5-camaras-e-treino/golpes/formas/README.md) cobre as 305 exceções, os 249 golpes fora da amostra direta e 208 formas alternativas. Por edição, a IA 5 conferiu 192 equipes e executou sete turnos de controle com três golpes históricos. Naquela etapa o PWT ficou para a rodada seguinte.

**13/12/2026 · Após o #221.** A IA 5 [corrigiu a criação de Metapod e conferiu o PWT](ia5-camaras-e-treino/golpes/torneio/README.md). Por edição, testou 3.600 criações e 5.220 equipes. Os 17 Metapod antes sem golpes receberam Harden. Os 61 adversários do torneio conservaram os golpes e os PP. Naquela rodada ficaram pendentes a [revisão de 144 registros de treinadores](ia5-camaras-e-treino/golpes/torneio/revisar.tsv), Frustration, os demais efeitos, selvagens, presentes e a referência oficial completa. A IA 1 [integrou Harden após a progressão dos rivais](integracao-ia1-pos-221/README.md) e repetiu a prova nas duas edições.

**Responsável pela implementação e pelos testes nas cinco ROMs** — [IA 5](ia5-camaras-e-treino/README.md). A IA 1 recebe as alterações validadas para integração e publicação.

A atribuição considera as entregas da IA 5 nas duas dificuldades da Gen 1–4. Ela classificou os [105 IDs de câmaras](ia5-camaras-e-treino/camaras.tsv), percorreu as 35 aplicáveis em cada edição, validou os [ajustes de IVs e a herança](ia5-camaras-e-treino/ivs/README.md) e conferiu as [contagens de localização das 493 espécies](ia5-camaras-e-treino/area/README.md).

## Regra para as cinco ROMs

Atualizar os golpes, os repertórios que cada espécie e forma pode aprender e os conjuntos de golpes usados em batalha conforme a versão mais recente de **Pokémon Scarlet e Violet**, incluindo as expansões e atualizações oficiais. Registrar a versão e as fontes consultadas para permitir a reprodução da auditoria.

Aplicar a mesma referência à Gen 1–4 Normal e Hard, à Gen 1–9 Normal e Hard e à edição TESTE. **Na Gen 1–4, o limite de geração vale para os Pokémon disponíveis.** Um Pokémon dessas edições pode aprender um golpe introduzido depois da quarta geração quando seu repertório atual permitir. Preservar os limites de espécies e as diferenças de dificuldade de cada edição.

## O que implementar

- Conferir por espécie e forma os golpes iniciais, por nível, evolução, TM, reprodução, reaprendizagem e demais métodos aplicáveis. Revisar os quatro golpes efetivamente usados por Pokémon selvagens, presentes, encontros especiais, treinadores, rivais, líderes, Liga e PWT.
- Aplicar a divisão moderna **por golpe** entre físico, especial e de status. Conferir a categoria exibida nos menus e os atributos usados no cálculo de dano, inclusive quando o golpe tiver uma regra própria.
- Atualizar tipo, poder, precisão, PP, prioridade, alvo, contato, efeitos secundários e condições de uso e falha. Implementar o efeito real de cada golpe novo, incluindo interações com habilidades, itens, terreno, clima e batalhas em dupla quando aplicáveis.
- Inventariar à parte espécies, formas e golpes ausentes de Scarlet e Violet. Documentar a última referência oficial disponível e propor o tratamento de cada lacuna antes de alterar esses casos. Preservar os golpes de campo necessários à progressão e a compatibilidade dos saves antigos.

## Critérios de aceite

1. Comparar os dados compilados nas cinco ROMs com a referência e listar divergências, exceções e pendências por edição.
2. Testar cada golpe novo em batalha no emulador. Registrar o resultado esperado e o observado, incluindo condições de falha e interações relevantes. Um nome ou uma animação sem o efeito correto deixa o golpe pendente.
3. Confirmar a divisão moderna com golpes do mesmo tipo. Por exemplo, testar **Waterfall** como físico, **Surf** como especial e **Rain Dance** como status. Variar Ataque, Ataque Especial e as defesas separadamente para conferir o cálculo real.
4. Testar aprendizado, troca de golpes, reaprendizagem, gasto de PP e persistência após SAVE e Continue. Reabrir saves anteriores e verificar os golpes já conhecidos e os acessos de campo.
5. Executar as suítes obrigatórias e anexar as provas à compilação correspondente de cada edição antes da publicação.
