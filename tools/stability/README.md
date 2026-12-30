# Game Stability

A [rotina do GitHub Actions](../../.github/workflows/game-stability.yml) usa as ROMs finais do PR. A primeira etapa combina as reservas e os testes dos treinadores, da passagem entre bancos, do cais de Lavender, do inventário e das provas da Galactic. A segunda executa o mGBA nas duas edições. Arquivo ausente, asserções desativadas, divergência ou tempo esgotado interrompem a validação. A proteção da branch é configurada separadamente no GitHub.

O [ensaio de câmeras](../../mods/hoenn/gen1-4-vistas-376/README.md) usa a entrada (8,0) em Coast23 e Coast01. Preserve (0,0) nos controles históricos. Os [arquivos das duas edições](../../Aqui/vistas-376/) incluem o relatório de estabilidade e as imagens do mesmo passo antes e depois da correção.

## Reprodução

Na raiz do projeto com Python 3, Pillow, compilador C e libmgba-dev. Use uma pasta de saída vazia.

```sh
export PYTHONPATH=tools/hoenn:tools/stability
python3 -m unittest tools/stability/test_monitor.py tools/hoenn/test_gen1_4_passagem_segura.py tools/hoenn/test_gen1_4_visao_surf.py tools/hoenn/test_gen1_4_estabilidade_c.py tools/hoenn/test_gen1_4_cameras_376.py tools/hoenn/test_gen1_4_mochila.py tools/hoenn/test_gen1_4_stability.py
cc -O2 -shared -fPIC tools/rom_hacks/mgba_bridge.c -lmgba -o /tmp/mgba.so
python3 tools/stability/run.py /tmp/mgba.so Normal logs
python3 tools/stability/run.py /tmp/mgba.so Hard logs
```

## Leitura dos relatórios

- `374.json` identifica a ROM histórica reconstruída com os patches de volta. Antes da correção, a sequência esperada é 1, 2, 3, 4 e 5 buffers, com falha na quinta travessia. Apenas Sea120 e Sea440 devem exibir a tela de falta de memória. O mesmo teste rejeita essas falhas na edição final.
- `final.json` identifica a ROM entregue, as oito séries e a sessão combinada. Dentro das subpastas, cada JSON inclui leituras do anel de blocos a intervalos de até oito quadros quando o heap existe, ações e coordenadas. `field` marca os pontos de conferência estáveis. Cabeçalhos de 16 bytes são contados à parte. O pico é amostrado. `allocation_errors` conta ocorrências observadas da tela de erro de AllocInternal, identificada pelo cabeçalho. Não mede pedidos internos que falhem silenciosamente entre amostras.
- O contador temporário pode subir durante a troca. Deve voltar a zero em campo. O teste compara as voltas pelo mesmo lado após a estabilização. Em warp ou reinício, uma única leitura do cabeçalho preenchido com FF durante a limpeza fica anotada como `reset_after`. Uma segunda leitura consecutiva ou a mesma leitura no campo interrompe o teste.
- O mGBA avança sem esperar o tempo real. O roteiro copia as baterias de 24 insígnias e de Lilycove, ativa texto rápido, prepara cada início com warp e Repel e usa os controles do jogo para os passos, menus, lutas e SAVE. Não força o resultado das batalhas. Após cada Continue confere os dois slots da Flash, localização, Surf, equipe, insígnias, cinco bolsos, flags e variáveis acompanhadas.

## Registro de endereços

[O registro inicial](addresses.json) cobre os símbolos do monitor, as reservas do carregador do #375 e as camadas relacionadas. Cada origem indica responsável, dependências e finalidade. Os intervalos de ROM são offsets em bytes, os de RAM são absolutos e os de IDs usam unidades do próprio identificador. O fim exclusivo é início mais tamanho. Os IDs dos encontros e as coordenadas estão em [guardas.tsv](../../mods/hoenn/gen1-4-visao-surf/guardas.tsv).

Todos os intervalos listados estão reservados. Espaços não registrados ainda precisam de auditoria antes de qualquer uso. O validador recusa sobreposições, IDs repetidos, colisões de posição, dependências fora de ordem e divergências de assinatura ou da cadeia de hashes desde o #374. Para substituir uma reserva, documente a razão e atualize o registro e o teste da origem no mesmo PR. Os símbolos nativos são conferidos com o ELF do projeto.

[Provas da execução](../../Aqui/estabilidade-b/README.md) · [Aviso #376](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/376)
