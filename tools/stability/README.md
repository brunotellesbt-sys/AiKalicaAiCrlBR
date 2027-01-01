# Game Stability

A [rotina do GitHub Actions](../../.github/workflows/game-stability.yml) usa as ROMs finais do PR. Após as decisões vigentes, a rotina confere o porto de Celadon e os habitats. Depois combina as reservas e os testes dos treinadores, da passagem entre bancos, do cais de Lavender, do inventário e das provas da Galactic. A segunda executa o mGBA nas duas edições. Arquivo ausente, asserções desativadas, divergência ou tempo esgotado interrompem a validação. A proteção da branch é configurada separadamente no GitHub.

O [ensaio de câmeras](../../mods/hoenn/gen1-4-vistas-376/README.md) usa a entrada (8,0) em Coast23 e Coast01. Preserve (0,0) nos controles históricos. Os [arquivos das duas edições](../../Aqui/vistas-376/) incluem o relatório de estabilidade e as imagens do mesmo passo antes e depois da correção.

## Decisões vigentes

> “O que vale é o que eu solicitei por último agora pra vc” — [autor, registro no #368](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/368#issuecomment-8272321514)

1. Antes de começar, consulte o [registro](decisoes.json), o último pedido do autor e os avisos da área. Anuncie o escopo no #368 ou no aviso da tarefa. Compare o estado do jogo, o mapa e os PRs abertos. Em caso de divergência, aplique a instrução mais recente do autor que trate daquele ponto. A data do merge ou de uma mensagem de outra IA não decide a questão.
2. Uma mudança de decisão exige novo pedido explícito do autor. Anexe uma entrada com o mesmo `assunto`, próxima `revisao`, resumo fiel em `pedido`, link permanente em `fonte` para o comentário que documenta a solicitação e nome do `teste`. Um assunto novo começa em 1. Preserve as entradas anteriores. Registre no aviso somente a parte do pedido necessária para rastrear a decisão. A IA deve conferir o conteúdo da fonte. A CI verifica seu formato e a sequência, sem interpretar a conversa.
3. Vincule o comportamento a uma função de [TESTES](decisoes.py) com o mesmo assunto. Inclua um caso que falha no defeito anterior e passa na correção. Ajuste também [os controles no mGBA](campo_decisoes.py) se o trajeto mudar. Um aviso geral de preservação de Surf não autoriza reabrir uma rota retirada pelo autor. Na dúvida sobre outro trecho, mantenha-o intacto e registre a pendência.
4. Ao atualizar o PR, compare o registro com a base. Rode novamente após integrar outra IA. Anote revisões, hashes finais das duas edições, provas e pendências no PR e no aviso. A [galeria da 129](../../docs/design/canal-unico/README.md) mostra o primeiro caso.

```sh
python3 -m unittest -v tools/stability/test_decisoes.py
python3 tools/stability/decisoes.py
cc -O2 -shared -fPIC tools/rom_hacks/mgba_bridge.c -lmgba -o /tmp/mgba.so
python3 tools/stability/campo_decisoes.py /tmp/mgba.so /tmp/prova-surf
```

Em PRs, Game Stability lê também o registro da base quando já existe e rejeita histórico apagado ou reescrito, revisões concorrentes e assunto sem teste. A última revisão de cada assunto governa a entrega. Os testes das camadas #357 e #404 reproduzem suas versões com `rom_at_layer`. A validação vigente lê diretamente os dois arquivos em `roms/`. O Pages repete a conferência dos mapas e dos hashes em `games/` antes de enviar o pacote. Para testar a pasta montada, use `python3 tools/stability/decisoes.py --roms /tmp/player-site/games`.

## Reprodução

Na raiz do projeto com Python 3, Pillow, compilador C e libmgba-dev. Use uma pasta de saída vazia.

```sh
export PYTHONPATH=tools/hoenn:tools/stability
python3 -m unittest tools.hoenn.test_gen1_4_porto_celadon.Porto.test_pier_and_harbor tools.hoenn.test_gen1_4_habitats_234.HabitatAlertTests.test_area_encounters_and_continue
python3 -m unittest tools/stability/test_monitor.py tools/stability/test_require_check.py tools/hoenn/test_gen1_4_passagem_segura.py tools/hoenn/test_gen1_4_visao_surf.py tools/hoenn/test_gen1_4_estabilidade_c.py tools/hoenn/test_gen1_4_cameras_376.py tools/hoenn/test_gen1_4_mochila.py tools/hoenn/test_gen1_4_stability.py tools/hoenn/test_gen1_4_vistas_376.py
python3 -m unittest tools/hoenn/test_gen1_4_fechamento_376.py tools/hoenn/test_gen1_4_habitats_385.py
cc -O2 -shared -fPIC tools/rom_hacks/mgba_bridge.c -lmgba -o /tmp/mgba.so
python3 tools/stability/run.py /tmp/mgba.so Normal logs
python3 tools/stability/run.py /tmp/mgba.so Hard logs
python3 tools/stability/habitats_385.py /tmp/mgba.so Normal logs/habitats
python3 tools/stability/habitats_385.py /tmp/mgba.so Hard logs/habitats
```

## Leitura dos relatórios

- `374.json` identifica a ROM histórica reconstruída com os patches de volta. Antes da correção, a sequência esperada é 1, 2, 3, 4 e 5 buffers, com falha na quinta travessia. Apenas Sea120 e Sea440 devem exibir a tela de falta de memória. O mesmo teste rejeita essas falhas na edição final.
- `final.json` identifica a ROM entregue, as 20 séries de 30 travessias e a sessão combinada com 20 visitas ao barqueiro de Celadon. Dentro das subpastas, cada JSON inclui leituras do anel de blocos a intervalos de até oito quadros quando o heap existe, ações e coordenadas. `field` marca os pontos de conferência estáveis. Cabeçalhos de 16 bytes são contados à parte. O pico é amostrado. `allocation_errors` conta ocorrências observadas da tela de erro de AllocInternal, identificada pelo cabeçalho. Não mede pedidos internos que falhem silenciosamente entre amostras.
- O contador temporário pode subir durante a troca. Deve voltar a zero em campo. O teste compara a memória livre e o maior bloco contíguo nas voltas pelo mesmo lado após a estabilização. Em warp ou reinício, uma única leitura do cabeçalho preenchido com FF durante a limpeza fica anotada como `reset_after`. Uma segunda leitura consecutiva ou a mesma leitura no campo interrompe o teste.
- O mGBA avança sem esperar o tempo real. O roteiro copia as baterias de 24 insígnias e de Lilycove, ativa texto rápido, prepara cada início com warp e Repel e usa os controles do jogo para os passos, menus, lutas e SAVE. Não força o resultado das batalhas. Após cada Continue confere os dois slots da Flash, localização, Surf, equipe, insígnias, cinco bolsos, flags e variáveis acompanhadas.

[Percursos e resultados por edição](../../Aqui/estabilidade-b/expansao/README.md) · Os 12 pares adicionais só entram na ROM atual. Em Four Island, a primeira entrada exige concluir a chamada e recuperar o controle. O teste recusa um deslocamento diferente do previsto ou uma conversa que não termina.

## Batalha 1884

Na [reprodução do #394](../../docs/design/estabilidade-394/README.md), o último PP de Rock Smash acabou antes de enfrentar Poliwag. O seletor usa os PP lidos a cada turno e prioriza Ice Beam sobre Surf para evitar Water Absorb. Preserve a ordem das dez lutas e o limite de 250 iterações.

## Mirage Tower e habitats

O comando `run.py` também executa duas séries de 30 passos no contato sul 112 ↔ 111. O teste distingue a presença do efeito da torre, exige o retorno da memória e registra a comparação bruta das fases. O comando `habitats_385.py` confere AREA, realiza os sorteios nativos em uma sessão, anda em outra e procura encontros na Seafloor Cavern sem Repel em três sessões novas. As posições iniciais, as insígnias e a semente dos sorteios são preparadas em cópias temporárias.

[Provas e limites da cobertura](../../Aqui/estabilidade-b/fechamento-385/README.md) · Compare os arquivos `especies.tsv` e `revisao.tsv` gerados em `logs/habitats/Normal` e `logs/habitats/Hard`. Os dois comandos de cada edição podem rodar em paralelo, com saídas separadas como na CI.

## Proteção de main

A execução do workflow e a regra de merge são independentes. Confira o estado atual com o GitHub CLI autenticado.

```sh
python3 tools/stability/require_check.py
```

Para ativar, uma conta com acesso de escrita em Administration no repositório precisa executar o comando abaixo. O workflow de PR não recebe essa permissão.

```sh
python3 tools/stability/require_check.py --apply
```

O script confere o sucesso do GitHub Actions na última versão de main. Se necessário, cria uma regra separada para `refs/heads/main`, vinculada ao aplicativo GitHub Actions, e consulta a regra efetiva. Preserva as proteções existentes. Se houver uma regra de mesmo nome com outra configuração, consulte as [regras do repositório](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/settings/rules).

Para comprovar o bloqueio, use um PR aberto para main com falha real em Game Stability. Confira `gh pr checks NUMERO --required` e o motivo do bloqueio no painel de merge. Registre o PR, o commit e o resultado no #376. Os testes simulados do script não demonstram o bloqueio no servidor.

## Registro de endereços

[O registro inicial](addresses.json) cobre os símbolos do monitor, as reservas do carregador do #375 e as camadas relacionadas. Cada origem indica responsável, dependências e finalidade. Os intervalos de ROM são offsets em bytes, os de RAM são absolutos e os de IDs usam unidades do próprio identificador. O fim exclusivo é início mais tamanho. Os IDs dos encontros e as coordenadas estão em [guardas.tsv](../../mods/hoenn/gen1-4-visao-surf/guardas.tsv).

Todos os intervalos listados estão reservados. Espaços não registrados ainda precisam de auditoria antes de qualquer uso. O validador recusa sobreposições, IDs repetidos, colisões de posição, dependências fora de ordem e divergências de assinatura ou da cadeia de hashes desde o #374. Para substituir uma reserva, documente a razão e atualize o registro e o teste da origem no mesmo PR. Os símbolos nativos são conferidos com o ELF do projeto.

[Provas da execução](../../Aqui/estabilidade-b/README.md) · [Aviso #376](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/376)
