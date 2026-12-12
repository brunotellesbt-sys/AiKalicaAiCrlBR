# Planejamento de golpes e repertórios de Pokémon Scarlet e Violet

**Status** — Solicitado pelo autor em 12/12/2026. Implementação pendente.

**Responsável** — A IA mais avançada no momento da distribuição desta tarefa. Comparar as entregas concluídas e validadas de cada IA antes de atribuir o trabalho.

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
