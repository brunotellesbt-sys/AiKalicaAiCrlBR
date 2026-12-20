# IA 2 · Rota 97, trecho sul do canal

[Comparação visual](../../../docs/design/encostas-mata/README.md) · [Normal](../../../mods/hoenn/gen1-4-encostas-mata/provas/Normal.zip) · [Hard](../../../mods/hoenn/gen1-4-encostas-mata/provas/Hard.zip)

No mGBA, carregue uma cópia de `anterior.sav` com a edição correspondente. O personagem aparece em Surf em (23,75). A bateria é do #310 e o Continue deve mostrar a vegetação nova. Para retomar a primeira versão do PR #311, use `primeira.sav`. Vá até (25,73) e siga duas casas para a direita. Devem aparecer três troncos no alto da mata direita. Volte para (25,75) e confira a árvore junto à encosta leste. Siga para (18,75) para ver a encosta oposta.

O [ensaio](../../../mods/hoenn/gen1-4-encostas-mata/provar.py) percorre apenas o trecho editado e a primeira fileira da divisa. A única preparação em memória é repelente na cópia de teste. Os passos, a travessia e o salvamento usam controles do jogo.

| Verificação por edição | Normal | Hard |
| --- | --- | --- |
| Continue dos dois lados, #307, #308, #310 e primeira versão do #311 | 8 de 8 | 8 de 8 |
| Passagem pela água em (27,73) e volta | OK | OK |
| Tentativas bloqueadas de desembarque em x=18 e x=25 | 10 de 10 | 10 de 10 |
| Travessias consecutivas com retorno pelas oito colunas | 16 de 16 | 16 de 16 |
| Buffers gráficos pendentes após cada transição | 0 | 0 |
| Salvar pelo menu, reiniciar e retomar em Surf em (23,75) | OK | OK |

Cada ZIP contém as capturas, as baterias e `prova.json`. Em cada edição, a cena vista da Rota 18 após Continue ficou idêntica nas quatro revisões de origem. O [teste](../../../tools/hoenn/test_gen1_4_encostas_mata.py) confere o hash da ROM, os slots do save e as flags. A revisão trata da composição de mata e de encosta e da ida e volta na divisa. Nenhum dos 16 locais originais do alerta #234 foi reaberto.
