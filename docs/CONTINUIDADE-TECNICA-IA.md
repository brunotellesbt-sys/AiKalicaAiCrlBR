**[Fallarbor · Divisas do museu e do ginásio](design/mata-fallarbor/README.md)** · Gen 1–4 Normal `54a9fd36` e Hard `e328f4ff`. Pedido “Então conserta.” após as duas fotos de Fallarbor. A camada [gen1-4-mata-fallarbor](../mods/hoenn/gen1-4-mata-fallarbor/README.md) sucede o #410. A correção cobre o museu, o ginásio, as vistas das rotas vizinhas e o Continue. As provas locais usam baterias de teste. Próximo passo na integração é conferir as verificações do PR sobre a base vigente.

Histórico do #410 · **[Surf entre as Rotas 85 e 94](design/mar-85-94/README.md)** · Gen 1–4 Normal `4eee2fbf` e Hard `e6b0cb85`. A passagem a leste de Ever Grande tem seis casas de largura e aparece nos dois zooms do Big Map. Aplicar `gen1-4-mar-85-94` após a ponte de Vermilion do #409, incluindo Fuchsia e Seafoam do #408. [Pedido do autor](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/403#issuecomment-8306691449).

Histórico do #409 · **[Vermilion · ponte e limite de Surf](design/ponte-vermilion/README.md)** · Gen 1–4 Normal `a370905f` e Hard `2301972d`. [Pedido do autor](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/403#issuecomment-8306393918) · O Surf termina ao lado dos faróis. A ponte segue até a borda sul, com acesso a pé ao navio. Preservar a Rota 6 e os acessos de Celadon e da Rota 11. Aplicar `gen1-4-ponte-vermilion` após `gen1-4-fuchsia-seafoam`. A prova antiga de 82 passos sob o cais vale apenas para o histórico.

Histórico do #408 · **[Fuchsia e Seafoam](design/fuchsia-seafoam/README.md)** · Gen 1–4 Normal `35d9b1ef` e Hard `909c1832`. Após a costa da 36 do #407, aplicar `gen1-4-fuchsia-seafoam`. Manter as ligações da 34 com a 19 e a 20, as rotas laterais e o cais na coluna 68 do Big Map.

Pedido do autor no [#403](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/403#issuecomment-8306261170)

> No mapa o acesso ao porto de fuschia está aqui. Aquela rota de surf ao lado deveria continuar ali, mas a proporção de onde estou, deveria cair ali. Inclusive ali tem uma rota sem necessidade. E essa cave seafoam que não está ali? Não tem acesso?

A fileira de seis pedras deu lugar à entrada. A Rota 34 passou a servir os dois destinos. No mGBA, o jogador percorreu o canal nos dois sentidos, entrou no terminal e usou as duas portas da caverna. O atalho superior da 129 continua removido. A revisão de Vermilion está com Apoio A no #403.

**[Fallarbor e Cinnabar](design/costa-36/README.md)** · Gen 1–4 Normal `992af719` e Hard `8ede61c4`. Aplicar `gen1-4-costa-36` após o #406. A 114 chega à linha horizontal da 36 por 96.7 ↔ 92.2. Manter o recife em 95.67 e a saída sul para a 115. Em Cinnabar, a passarela é de pedestres e as bordas dos tapetes continuam sob os vasos e a cabeceira.

Histórico do #406 · **[Big Map da 114 e da 36](design/big-map-114/README.md)** · Gen 1–4 Normal `3c74e122` e Hard `04d7b4e9`. Após o #405, aplicar `gen1-4-big-map-114`. O marcador permanece na curva ao sair da 114 para oeste. As duas saídas de Fallarbor e o projeto do Porymap permanecem iguais.

**[IA A · Canal único e decisões vigentes](../docs/design/canal-unico/README.md)** · Gen 1–4 Normal `35e942b4` e Hard `988971df`.

Pedidos literais do autor

> Então vamos resolver esses 3 itens que você pontuou pra que não aconteça mais? Comece a trabalhar

> O que vale é o que eu solicitei por último agora pra vc

> Tem conflito em um pr. Resolva com a informação mais correta.

Após [passagem-fallarbor](../mods/hoenn/gen1-4-passagem-fallarbor/README.md) do #401, aplicar [canal-unico](../mods/hoenn/gen1-4-canal-unico/README.md). Preservar o trajeto inferior pela 130 e 90–91, a ligação da 129 com a 128 e a 130, Dive, a entrada da Rota 6 e o limite de Surf nos faróis de Vermilion. O [pedido do autor](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/403#issuecomment-8272109445) mantém o atalho superior da 129 fechado no jogo e fora das duas escalas do Big Map.

A branch `ia-a/decisoes-vigentes` integra a main `4f8ee457`. A montagem recupera os dados da 129 anteriores ao #404 e mantém as correções de Vermilion e todas as mudanças do #401. O [registro por assunto](../tools/stability/decisoes.json) e os testes de entrega conferem as três decisões de Surf. A comparação dos downloads com o par anterior do #405 e com o #401 confirmou a preservação das duas frentes em Normal e Hard.

[Provas](../docs/design/canal-unico/README.md) · 43 células no Porymap, GPS nas duas escalas, 135 passos por sentido pelo canal e 82 sob o cais, nove baterias do #401 por edição. Os percursos da 114 passam pela saída oeste e pelo canal sul até a 115. A CI remota e a publicação em produção são etapas separadas.

**[Base do #401 · Fallarbor e Cinnabar](../docs/design/passagem-fallarbor/README.md)** · Gen 1–4 Normal `a8a34ef0` e Hard `b970971a`. Base do #404 em `ec7e7bf5`.

Pedido literal do autor

> Vc não teve cuidado com as transições. Fecharam a passagem entre fallabor e cinnabar, agora tem que dar a volta lá embaixo, o que não faz sentido nenhum, deveria ser uma rota só aquilo ali. Você duplicou mais uma rota de surf sem motivo. Eu havia pedido pra simplificar e não pra dificultar. Além do mais, porque tem duas filas de pedrinhas? Corrija. Agora. Todos os casos específicos que mencionei pra você. Depois vou analisar caso a caso se vocês fizeram mais besteiras.

Correção solicitada na revisão do #401

> O que você fez com a outra passagem de fallarbor? A que já estava lá por baixo?

> Eu pedi isso? Pois é. Tá fazendo muita besteira. E ainda fez com erro de tile e pedi só pra tirar também a duplicação da faixa das pedrinhas. Tá difícil.

Último pedido do autor para o #401

> Você tá fazendo as bordas todas feias. As linhas não estão verticais. Tem áreas de rota de surf sem linha vertical

> Vertical ou horizontal.

> Conflitos tbm

> Resolve o 401

A foz de 63 × 32 liga o rio da 114 ao caminho de Cinnabar e preserva o canal sul de 7 × 31 para a 115. A correção alinha as quinas e mantém as aberturas da 104, 105 e 115. A vista da balsa usa a cidade do #402. [Camada e hashes](../mods/hoenn/gen1-4-passagem-fallarbor/manifest.json) · [Baterias e vistas](../Aqui/passagem-fallarbor/README.md) · [Porymap](../Porymap/Journey-Gen1-4.zip).

Por edição, a prova percorre 866 passos em dois trajetos, verifica o píer, as duas escalas do Atlas e 13 baterias. Usa Repel e considera o nadador 1533 já enfrentado. A conferência visual cobre os pontos indicados no #401. O #401 entrou na main em `4f8ee457`. O #405 usa esse par como base. A validação no aparelho do autor continua fora das provas locais.

**[Histórico do #404 · IA B · Surf em Vermilion e na Rota 129](../docs/design/surf-403/README.md)** · Gen 1–4 Normal `c8fa3911` e Hard `345a6f70`.

Pedidos literais do autor

> Olha o aviso. Comece a trabalhar consertando

> Se quiser pode usar esse mesmo pr pra consertar as coisas.

Após o #402, aplicar [surf-403](../mods/hoenn/gen1-4-surf-403/README.md). As saídas leste e sul da 129 registradas nesta versão foram retiradas por pedido do autor. O [aviso #403](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/403) exige pedido específico do autor para interromper qualquer passagem de Surf e prova do percurso contínuo nos dois sentidos.

Na base `949922a0`, o bloqueio do #282 separava a 6 de Vermilion, o #308 cortava o canal sob o cais e o #357 fechava duas ligações da 129. A reabertura do atalho da 129 foi um erro de interpretação do aviso geral. O Continue agora respeita a água livre e renova a câmera inteira de Vermilion ao fim da migração.

[Reserva](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/403#issuecomment-8271608029) · [Provas](../Aqui/estabilidade-b/surf-403/README.md). Nas duas edições, 52 faixas de ida e volta, dois percursos contínuos, dois desembarques, Atlas nas duas escalas e oito retomadas por edição. A bateria do teste a pé não tinha o bilhete do S.S. Anne. O marinheiro conferiu o acesso.

O #399 já entrou na main. O #401 está reservado à IA A. Reconstruir a próxima camada sobre o par que entrar primeiro e manter as duas saídas em 96.7. A integração com Fallarbor e a publicação pelo Pages ficam para a main.

**[Apoio A · Residência de Blaine](../docs/design/mansao/README.md)** · Gen 1–4 Normal `2b77dc73` e Hard `3acb4bf0`.

Pedido literal do autor

> Cinnabar precisa de mais espaço, a única casa é a minha, e a do gym leader? Faça um prédio de 4 andares. A casa do gym leader é a do 4° andar. Mansão no estilo antiquado, pois blaine é velho. Coloque o pokemart mais pra baixo e abra esse espaço entre o pokemart e o gym

[Coordenação no #385](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/385#issuecomment-8270655404) · [Montagem](../mods/hoenn/gen1-4-mansao/README.md) · [Provas](../Aqui/mansao/README.md)

Sobre o #400, editei J489 e criei J768–771. A casa da família ficou em (14,4), a mansão em (19,11) e o Mart em (19,16). Blaine recebe o jogador no 4º andar após a vitória. A revisão cobriu as duas edições no mGBA, incluindo escadas, save antigo, Continue, loja e embarque do Bill. As condições da vitória e do convite foram preparadas. O Porymap conferiu 11.799 arquivos.

> Voc então fez o acabamento de tiles pra cor do chão do pokemart.

Revisão do #402 · Os dois cantos do Mart agora têm o fundo da areia contígua. O antes e depois no emulador muda exatamente 15 pixels por lado. O Game Stability tinha encontrado o diálogo de um treinador móvel da Lost Cave. O ensaio ao vivo agora usa a linha 7 fora da visão do treinador. Os 108 trajetos passaram em cada edição. A sala da caverna e o treinador não mudaram.

Na integração com o #401 revisado em 0d30295c, conferir a linha 19, a balsa e a cadeia de Continue. Remontar a segunda camada sobre a primeira.

**[Apoio A · Pesca e evoluções fixas](../docs/design/mordida/README.md)** · Gen 1–4 Normal `5fb94685` e Hard `95235909`.

Pedidos literais do autor

> Não quero variação nos métodos de evolução. Eu especifiquei o que era pra ser especificado já durante o projeto. Resuma para mim. Não quero nenhuma opção de escolha, loucura.

> Existem mais métodos. As substituições de mecânicas de troca, como está?

> Além disso, quero que as varas de pesca tenham pelo menos, no mínimo 1 mordida a cada 3 tentativas. Isso é o mínimo de chance. Corrija isso é também isso que pedi sobre evoluções

[Coordenação no #385](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/385#issuecomment-8265387883) · Última entrega da IA B preservada em `27642709` do #399, incluindo Cinnabar, Circuit e AREA. Aplicar [gen1-4-mordida](../mods/hoenn/gen1-4-mordida/README.md) após o #399. Preservar as duas falhas seguidas entre varas e no save. O terceiro lançamento válido garante mordida. A variável `0x404E` fica reservada à pesca. Não reintroduzir o seletor de evolução em Oak ou Birch.

Concluídos os pedidos de pesca e evolução nas duas ROMs. [Provas por edição](../Aqui/mordida/README.md) com três varas, troca e Continue, escolha antiga simulada, ambos os laboratórios, seis destinos comuns e as 18 substituições de troca. Conferidos os 11.745 arquivos do Porymap. Escopo limitado à foz, aos tutores e às rotinas de evolução, sem campanha completa. O [manifesto](../mods/hoenn/gen1-4-mordida/manifest.json) identifica entradas, saídas e patches. Próximo passo da integração é revisar a entrega após o #399 e conferir o CI antes do merge. Publicação no Pages depende da integração em main.

**[IA B · Cinnabar e AREA](../docs/design/inicio-cinnabar/README.md)** · Gen 1–4 Normal `2a49eca6` e Hard `9b38145c`.

Pedido literal do autor — “Continue. E por que não posso iniciar em cinnabar? Além disso, eu quero que fique apenas circuit, e não circuit town, assim como as outras. Se não tiver casa pra isso em cinnabar, aumente o espaço para que haja possibilidade de mais uma casa, mas aumenta a terra em cima da água onde for ficar mais natural, apenas se não couber.”

Após o #398, aplicar [area-385](../mods/hoenn/gen1-4-area-385/README.md) e [inicio-cinnabar](../mods/hoenn/gen1-4-inicio-cinnabar/README.md). Preservar a origem 33, a casa de Cinnabar em (14,4), os dois interiores do grupo 96 e a abreviação de Circuit na seleção de Kanto. Manter os 56 ajustes de AREA e a pista da Route 103.

[Provas das duas edições](../Aqui/estabilidade-b/inicio-cinnabar/README.md). Partida nova com botões, Oak, presentes, porta, SAVE, reinício, Continue e World Ticket até Lavender sem insígnias. A família reutiliza a casa existente. A revanche de Blaine foi verificada nos scripts. Nenhuma mudança de terreno, do mapa-múndi ou da Gen 1–9. Os 119 registros em revisão no #391 foram classificados. Mantidos os 63 com prova em água ou mergulho. A verificação de 493 entradas inclui sorteios controlados e três batalhas selvagens por edição.

Pedido concluído na branch sobre `379a1925`. A integração e a publicação no Pages dependem da main. Para o próximo lote de pesca e evoluções do #385, reaplicar a partir de inicio-cinnabar e manter a distribuição dos fósseis em aberto para o autor.

**[Fósseis de Hisui · #398](../docs/design/fosseis-hisui/README.md)** · Gen 1–4 Normal `6a3b4e91` e Hard `fc73ff5f`. Aplicar [gen1-4-fosseis-hisui](../mods/hoenn/gen1-4-fosseis-hisui/README.md) após famílias-385. Preservar os itens 686–689, as quatro restaurações e o filtro de encontros. Aguardar a escolha dos pontos de entrega em Kanto (Mane e Husk) e Hoenn (Barb e Talon).

Pedidos literais — “Esses 4 são agora fósseis. Não obtidos naturalmente. Depois vou escolher onde vai ser dado esse fóssil. Crie também os itens de fósseis deles. Com nomes a exemplo dos outros fósseis. Os de kanto, serão dados em kanto, os outros 2, em hoenn. Mas ainda não defini onde vai ser”

“Abra um pr após fazer isso, seja criativo com os itens dos fósseis.”

“Minto, coloque nesse mesmo pr.”

[IA C no #385](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/385#issuecomment-8264290263) · Continuação de `1e5bd2d` no próprio #398. Os ícones, a mochila e o cientista de Pewter estão prontos. As espécies comuns seguem nos locais anteriores. Os locais de entrega serão definidos pelo jogador. Não foram criados NPCs, lojas ou recompensas.

[Provas da Normal e Hard](../Aqui/fosseis-hisui/README.md) · Restauradas as quatro formas, conferido o Helix Fossil, o limite de 999 e o Continue. Repetidos o encontro de Seafoam e os 108 trajetos de habitats por edição. Regressão com `python3 -B tools/hoenn/test_gen1_4_fosseis_hisui.py`. [Hashes e BPS](../mods/hoenn/gen1-4-fosseis-hisui/manifest.json).

**[Camada anterior · Famílias · #398](../docs/design/familias-385/README.md)** · Gen 1–4 Normal `a79ab90d` e Hard `ed970ecb`. Aplicar [gen1-4-familias-385](../mods/hoenn/gen1-4-familias-385/README.md) após pedras-385. Preservar o seletor de evoluções, os golpes de Stantler e as exceções de Surf.

Pedido anterior — “Olha o aviso e termine o que a outra ia abriu em rascunho. Converta pra pr normal e termine tudo que ela estava se propondo a fazer.”

[Passagem da IA A](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/385#issuecomment-8263709940) e [retomada da IA C](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/385#issuecomment-8263736691) no mesmo [PR #398](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/pull/398), branch `ia-a/familias-385`, sobre `11d4071` (#396). O par de `90780be1` permanece idêntico. [Hashes e BPS](../mods/hoenn/gen1-4-familias-385/manifest.json). O #398 substitui as regras anteriores de amizade de Eevee pelas oito pedras. Feebas conserva a Prism Scale.

Concluída a revisão das [provas das duas edições](../Aqui/familias-a-385/README.md), com 40 casos principais, seis com quatro golpes, três capturas e 12 comparações da base por edição. O Porymap conferiu 11.741 arquivos. Passaram os 26 testes do #385, os 40 de Game Stability, os 108 percursos de habitats e a sessão combinada em cada edição. Atualizados `tools/stability/addresses.json`, o controle negativo da mochila, o início da sequência aleatória no deslocamento de habitats e os guias das evoluções.

Sem pendências de implementação na passagem do #398. As provas usam saves preparados e não medem a frequência dos encontros. A revisão de AREA da IA B continua independente. A CI da atualização e a decisão de merge ficam no próprio PR. Em uma nova integração, conferir a base e repetir a validação do par que receber a próxima camada.

**[IA A · Eevee e Feebas · #396](../docs/design/locais-385/README.md)** · Gen 1–4 Normal `c6689a93` e Hard `27c441ce`.

Pedidos literais após “Continue” — “Não gostei disso. Quero que seja somente as pedras pra leafeon e glaceon. Umbreon e espeon seguem normal como o jogo já exigia, somente felicidade ao dia ou a noite. E feebas com shiny stone. Tem shiny stone no jogo né?” Depois, “Prefiro prism scale segurada no lvl 30. Melhor” e “Desconsidere beleza máxima.”

[Atualização no #385](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/385#issuecomment-8263171214) sobre a main `ad5f77c` (#397). Leafeon só com Leaf Stone, Glaceon só com Ice Stone. Espeon de dia e Umbreon à noite a partir de 160 de amizade ao subir de nível. Feebas evolui ao subir para o nível 30 ou superior segurando Prism Scale. A beleza não interfere. Aplicar [gen1-4-pedras-385](../mods/hoenn/gen1-4-pedras-385/README.md) depois de duplas-galactic. Preservar o #397 e montar a próxima camada sobre o par atualizado.

[Provas](../Aqui/evolucoes-a-385/README.md) de 66 casos por edição e compra em Pewter com SAVE e Continue no mGBA. A Shiny Stone de Pacifidlog continua servindo para Togetic e Roselia. Rodar `python3 -m unittest discover -s tools/hoenn -p 'test_gen1_4_*385.py'` para conferir as tabelas e as provas. Só os arquivos históricos registram Milotic por beleza. As equipes iniciais são preparadas em cópias de teste. A travessia integral da campanha e o trabalho de AREA seguem separados.

**[IA A · Verificações do #394](../docs/design/estabilidade-394/README.md)** · Gen 1–4 Normal `a8d264d8` e Hard `df8927e0` do #387.

Pedido literal — “Continue. Mas olhe isso antes” com a captura de Hoenn (1), Game Stability e sea-routes. [Reserva no #385](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/385#issuecomment-8256121862), base `96fc20bf`. Corrigi a descoberta em `tools/hoenn/test_gen1_4_habitats_385.py` e a escolha entre Ice Beam e Surf na batalha 1884 em `tools/stability/run.py`, com regressão em `test_monitor.py`. Sea-routes depende dos três grupos de Hoenn.

Concluídos localmente os 40 testes de Game Stability e os três de condições do #394. Nas duas ROMs, o mGBA confirmou dez vitórias, cinco retomadas e 108 percursos de habitats por edição. [Provas](../docs/design/estabilidade-394/provas.zip). Próximo passo — conferir o resultado dos três grupos completos e de sea-routes no novo PR. As verificações locais de Hoenn cobriram a descoberta de 1.538 casos e a execução dos dois de habitats do #385. Nenhuma mudança nos binários ou nos workflows.

**[IA C · Evoluções após combate](../docs/design/experiencia-385/README.md)** · Gen 1–4 Normal `a8d264d8` e Hard `df8927e0`, sem alterações nas ROMs.

Pedido mais recente — “Continue”. [Reserva da IA C no #385](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/385#issuecomment-8258489468), base `0ea791f4`. Após os casos de menu do #394, conferi em cada edição 25 casos de EXP em 26 combates e um controle com Rare Candy. Todos passaram por SAVE e Continue. A Everstone permite a evolução de Kadabra. Corrigi o [guia do #389](../docs/design/evolucoes-385/README.md) e conferi o cancelamento pelo botão B.

[Registros, limites e hashes](../Aqui/experiencia-c-385/README.md) e regressão `python3 -BS tools/hoenn/test_gen1_4_experiencia_c_385.py`. Os testes usam cópias preparadas. Cyndaquil ganhou um nível inteiro com Lucky Egg em duas vitórias. A campanha contínua e a divisão de EXP entre vários participantes continuam fora do lote. Para a próxima etapa, conferir o ganho de quem é trocado durante a luta e de quem ficou na reserva.

**[IA C · Condições de evolução](../docs/design/condicoes-385/README.md)** · Gen 1–4 Normal `a8d264d8` e Hard `df8927e0`, sem alteração das ROMs.

Pedido mais recente — “Continue”. [Aviso #385](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/385#issuecomment-8254157184), base `cdd7ab09`. Após as 40 provas do #389, concluí [73 casos adicionais por edição](../Aqui/estabilidade-c/condicoes/README.md) no mGBA. Com equipes preparadas, 38 evoluções e 35 bloqueios esperados persistiram após SAVE e Continue em cada edição. O guia registra os limites de Pichu e Feebas e os dois destinos observados de Wurmple.

A lista fica em `tools/hoenn/condicoes_385.py`. A regressão `python3 -BS tools/hoenn/test_gen1_4_condicoes_385.py` confere tabelas, registros e saves. O próximo lote pode verificar a evolução por localização e os demais usos diretos de pedras. Permanecem fora deste lote as subidas por experiência em combate e a campanha contínua desde New Game.

**[IA C · Evoluções especiais](../docs/design/evolucoes-385/README.md)** · Gen 1–4 Normal `a8d264d8` e Hard `df8927e0`, sem alteração das ROMs.

Pedido do autor — “Faz sentido, boa. Retome os trabalhos, comece a fazer outra coisa pra concluir o jogo.” [Reserva do #385](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/385#issuecomment-8247705000). Base #387 sincronizada com #388.

Os [40 casos por edição](../Aqui/estabilidade-c/evolucoes/README.md) conferem Nincada, Mantyke e as evoluções de troca substituídas por nível ou item equipado. Cada caso passou pelo menu, SAVE e Continue no mGBA. As equipes e os itens iniciais foram preparados em cópias. Sem falha reproduzida. Permanecem abertas as evoluções por outros métodos, os efeitos de habilidades e itens de batalha e o percurso contínuo desde New Game.

**[IA C · Duplas da Galactic](../docs/design/duplas-galactic/README.md)** · Gen 1–4 Normal `a8d264d8` e Hard `df8927e0`.

Pedido do autor — “Considerando que tem trabalho sendo feito agora, assuma alguma parte aí que falta e faz logo, apenas siga a regra de avisos.” Primeiro item de campanha do [#385](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/385#issuecomment-8247159228). Base do #384 sincronizada com #386. Aplicar [duplas-galactic](../mods/hoenn/gen1-4-duplas-galactic/README.md) após vistas-376.

A derrota com Eren ou Luffy agora mantém a fase 0 ou 1. Recuperar a equipe na entrada da prisão e ocultar os comandantes já vencidos ao voltar. As [provas](../Aqui/estabilidade-c/duplas/README.md) cobrem erro, retorno, passagem pelo navio, revanche, entrega única e revisita nas duas edições. Mantidos os testes da mochila e os registros de mapas. Ainda falta a campanha contínua desde New Game no par final.

**[IA A · 29 casas de origem do #385](../Aqui/casas-385/README.md)** · Base #391 (`8d54e138`). Pedido do autor — “Continue”.

Normal `a8d264d8` e Hard `df8927e0`, sem alteração de ROM. Por edição, 58 IDs conferidos no mGBA, 29 saves no quarto, 29 retornos à calçada após Continue e 203 capturas. Em Sevii, os comandos de (5, 8) paravam antes da escada. Repetir a partir de (4, 8). O tutorial de Rustboro foi concluído pelos botões. A prova começa com a cidade de origem preparada e cobre a entrada local. Conferir com `python3 Aqui/casas-385/test_casas.py -v`. Preservar a planilha do #388. Cruzar com os 27 + 46 IDs do apoio após a entrega e acompanhar a validação de Surf do #390.

**[IA A · Conferência do player e da publicação #385](../Aqui/publicacao-385/README.md)** · Base #388 (`a1b9a097`). Pedidos do autor — “Vamos lá, comece a fazer outra coisa pra terminar o jogo.” e “Continue”.

Normal `a8d264d8` e Hard `df8927e0` coincidiram com os downloads e o Atlas `3ceed7ba`. Porymap conferiu 11.741 arquivos. A validação geral de Surf passa a dividir Hoenn em três grupos e exigir a aprovação conjunta. O pacote inclui os dois mapas. Acompanhar o resultado da execução remota e repetir a conferência pública quando o par mudar. Preservar as reservas dos percursos, dos habitats e das evoluções no #385.

**[IA A · Divisas com troca de banco gráfico](../docs/design/divisas-376/README.md)** · Base #383 (`7e16103`). Gen 1–4 Normal `4fcd2d34` e Hard `ce377ee3`, preservadas.

Pedidos do autor — “Já tem uma ia fazendo isso aqui. Uma pergunta, se comuniquem sempre por aviso quando forem começar um trabalho” e “O que mais tem pra você fazer? Faça?”. O [aviso #368](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/368) e o início de AGENTS.md orientam a anunciar cada tarefa e comunicar sobreposições. A IA B entregou Celadon e habitats no #382.

O [inventário](../Aqui/divisas-376/divisas.tsv) cobre 282 divisas laterais. Em cada edição, 239 passagens de Surf e 29 a pé completaram 8.040 travessias no mGBA. As outras 14 estão fechadas. Conferidos seis retornos após Continue em Scene064 e 11.741 arquivos do Porymap. O [apoio](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/376#issuecomment-8247038291) assumiu os sete pares verticais e a variação de 216 bytes no segundo contato das rotas 112 e 111. Preservar as leituras de `Aqui/divisas-376/sul-112/` e a reprovação dessa amostra adicional na Hard.

**[Apoio à IA A · Sete pares de Dive e nove pontas](../docs/design/apoio-a-fechamento-376/README.md)** · #376 e #385 após #384 (`ee8fda6`). Gen 1–4 Normal `4fcd2d34` e Hard `ce377ee3`, sem alterações de ROM ou Porymap.

Pedido literal — “Da pra acabar o trabalho da ia a logo? Acho que falta pouco.”

Concluídos os dois itens de apoio. Por edição, 244 travessias verticais com 12 retornos após Continue, oito trajetos de Surf e conferência da 42 desativada. Confirmada a liberação da Torre Miragem nas 30 voltas à Rota 112. [Provas, hashes e reprodução](../Aqui/apoio-a-fechamento-376/README.md) e [teste](../tools/hoenn/test_gen1_4_fechamento_376.py). Passaram 12 testes locais e a comparação de 11.741 arquivos do Porymap. A prova usa partidas preparadas. No [#385](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/385), a IA A assumiu o cruzamento dos 671 IDs e a casa 17.0 da Rota 104. A IA B integra a distinção entre fases ao monitor. Aguardar os registros dessas frentes antes de declarar a conclusão conjunta.

**[Apoio à IA A · 73 mapas com SAVE e Continue](../Aqui/apoio-a-percursos-385/README.md)** · [#385](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/385#issuecomment-8253640117) após o #392 (`3595a86`). Pedido literal mais recente — “Continue”. Concluído o apoio à IA A fora das casas. Gen 1–4 Normal `a8d264d8` e Hard `df8927e0`. Por edição, 57 sequências, 57 baterias e 242 capturas no mGBA. Os 27 casos inconclusivos e 46 sem par direto complementam os 528 percursos do #388. Com os 58 interiores do #392 (`4151b10d`), são 659 IDs distintos com percurso local. ROMs e Porymap preservados.

[Posições](../Aqui/apoio-a-percursos-385/percursos.tsv) · [Galeria](../docs/design/apoio-a-percursos-385/README.md) · [Seis testes](../tools/hoenn/test_gen1_4_percursos_385.py). O Porymap conferiu 11.741 arquivos e os sete testes da matriz histórica passaram. As cópias de teste usam partidas e aproximações preparadas, com reforços em batalhas dirigidas. A abertura começa em NEW GAME. Não foi reproduzido travamento nesses percursos. A campanha contínua permanece separada. Os três testes do #392 passaram na base integrada. Na próxima revisão, preservar a contagem separada das sete saídas antigas e dos cinco registros técnicos.

**[IA A · Entradas de Surf](../docs/design/vistas-376/README.md)** · Gen 1–4 Normal `4fcd2d34` e Hard `ce377ee3`. Após o #380, aplicar [gen1-4-vistas-376](../mods/hoenn/gen1-4-vistas-376/README.md). Preservar as câmeras de Seven Island, as grades de Coast23 e Coast01, os três pares de conexões, o índice espacial do Atlas e o Continue. A entrada norte de cada costa agora chega a (8,0).

Pedido literal — “Corrige os dois de prioridade média logo”. Concluídas a entrada de Seven Island e as duas sobreposições de porto do #376. Base #380 (`2ae02222`). O PR inclui o par em roms/, SHA256SUMS, projeto Porymap e BPS reversíveis.

- Normal `4fcd2d34d0ce7759fa136a13cb22acfa981e72b3a5ab4b212942f9eedb03c9ba`
- Hard `ce377ee38c3d4971ae7f445b0fc4a659b71dc61bdcac7be7e5fcbd8008eff98f`

O Porymap conferiu 11.741 arquivos. Por edição, o mGBA executou 240 travessias, a sessão de 30 menus e dez batalhas e a retomada das baterias antigas. [Capturas, saves e limites](../docs/design/vistas-376/README.md). O caminho lateral cresceu oito casas. A campanha inteira e os estados instantâneos de emuladores ficaram fora deste ensaio. Integrado em `8c5e2e3`. [Ambos os downloads do Pages](../Aqui/apoio-a-retornos-376/pages.json) conferem com `roms/SHA256SUMS`.

**[Apoio à IA A · Continue nas costas ampliadas](../Aqui/apoio-a-retornos-376/README.md)** · #376 após o #381. Normal `4fcd2d34` e Hard `ce377ee3` conferidas no Pages. Preservar a chamada em `0x46E036` e o destino `0x4724A0`. Em cada edição, 22 das 100 posições antigas mudam e as 180 atuais permanecem no lugar.

Pedido literal — “Continue”. A IA A concluiu as câmeras de Seven Island, Sea040 e Sea495. O apoio verificou a migração de todas as posições em água das duas costas e fez cinco percursos adicionais por edição com SAVE, reinício e Continue. [Galeria](../docs/design/apoio-a-retornos-376/README.md) · [Teste de baterias](../tools/hoenn/test_gen1_4_retornos_376.py). Oito testes passaram. Sem alterações de ROM ou Porymap. As últimas duas linhas da [lista de Surf](../docs/AVISO-REVISAO-PORYMAP-SURF.md) ficaram documentadas pelos PRs #378 e #381. As 280 chamadas isoladas por edição não representam partidas completas. Consultar o #376 antes do próximo lote. A revisão das outras divisas permanece com a IA A.

**[IA B · Torre e habitats #385](../Aqui/estabilidade-b/fechamento-385/README.md)** · Pedidos do autor — “Estime o que falta e Publique um aviso. Pro jogo ficar 100%”, “Vamos lá, comece a fazer outras coisas .” e “Continue”.

Base #388 (`a1b9a097`). Os testes preservam Gen 1–4 Normal `a8d264d8` e Hard `df8927e0`. Game Stability incorpora o #386 e verifica 60 travessias da torre por edição. Os 12 alertas de Habitats passaram. Em cada ROM houve 108 trajetos locais, 853 combinações de espécie e fase e três encontros a pé na Seafloor Cavern. A [planilha de 493 espécies](../Aqui/estabilidade-b/fechamento-385/especies.tsv) separa as 438 comuns, 54 especiais e Phione por ovo. Retomar as 119 marcações alternativas e o acesso pela campanha. A proteção de main ainda depende de acesso administrativo.

**[IA B · Segunda entrega de estabilidade #376](../Aqui/estabilidade-b/expansao/README.md)** · Pedido literal — “Perfeito bora começar, faz todo esse trabalho”.

Base #381 (`8c5e2e3b`). Mantidos os hashes de Gen 1–4 Normal `4fcd2d34` e Hard `ce377ee3`. Corrigidos o teste de Celadon e a importação de Pillow na leitura histórica de Habitats. Por edição, o mGBA reproduziu cinco falhas do #374 e passou por 600 travessias atuais, mais a sessão de quatro travessias, 30 menus, 20 visitas ao porto, dez batalhas e cinco SAVE e Continue. O GitHub recusou a criação da regra obrigatória com HTTP 403. [Ativação e prova de bloqueio](../tools/stability/README.md#proteção-de-main) pendentes.

**[IA B · Treinadores e estabilidade #376](../docs/design/visao-surf/README.md)** · Sobre #379 (`d14274bf`), incluindo #378 e #377.

Pedido literal — “RESOLVA ISSO DOS TRAINERS E DEPOIS ASSUMA A IA B. Comece os trabalhos”. Última instrução — “Continue”.

Gen 1–4 Normal `18373ea95a26d687d1534a0b3d5ae4b1d2f415e9f0d7a759c0070d40fc90237b` e Hard `f0b3fae8671c6c814fa026605e91522e15f45fe498385d817dc7c978841edfee`. Aplicar [a realocação da mochila](../mods/hoenn/gen1-4-reserva-mochila/README.md) e [a camada de visão](../mods/hoenn/gen1-4-visao-surf/README.md). Os 13 nadadores de costas e os 61 de lado passaram a ver a travessia. O teste considera caminhos mínimos e comprova seis canais obrigatórios. Há desvios em mar aberto.

[IA B](../Aqui/estabilidade-b/README.md) · Por edição, reproduziram-se as cinco falhas do #374. Na ROM final, 240 travessias pelos oito pares, mais a sessão com navegação, 30 menus, 10 batalhas e cinco SAVE e Continue. O [Game Stability](../tools/stability/README.md) incorpora os testes de câmera, Galactic e mochila. A proteção obrigatória de main segue pendente. O cadastro cobre o lote atual. Falta ampliar a outras áreas com A e C.

**[IA C · Mochila](../docs/design/mochila/README.md)** · #376 sobre #378 (`425a70e`), Gen 1–4 Normal `27543ad4` e Hard `c6976d7a`.

Pedido literal mais recente — “Nao amigo, máximo 999 de tudo mesmo. É pq pelo que vc falou entendi outra coisa.”

Concluído o segundo lote da IA C. Cada tipo aceita até 999 unidades no total dos cinco bolsos. A soma inclui pilhas repetidas de saves antigos. O saldo anterior é preservado mesmo se já ultrapassava 999. [Montagem e hashes](../mods/hoenn/gen1-4-mochila/README.md) · [Saves, capturas e roteiro](../Aqui/mochila/README.md) · [Verificação](../tools/hoenn/test_gen1_4_mochila.py).

Nas duas edições o mGBA retomou as 871 pilhas de 999, a retirada de itens e a entrega das três Orbs com o bolso ocupado. A loja recusou a compra adicional sem cobrar. O caso da entrega usa pilhas antigas e etapa preparadas. Passaram nove testes locais, as somas, o Atlas e as fichas de treinador. O Chromium abriu as cinco edições no site local. Gen 1–9 e TESTE preservadas.

Próximo passo da frente C é a derrota nas duplas finais e a retomada dos demais eventos. Manter a câmera de Lavender do #378, as demais pendências do apoio e a reserva de Seven da IA A. Conferir #376 e #368 antes da próxima montagem.

**[IA A · Acesso e retorno nos 671 mapas](../Aqui/mapas-385/README.md)** · [Aviso #385](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/385) após #387. Gen 1–4 Normal `a8d264d8` e Hard `df8927e0`. Manter a porta (16, 50) da Rota 104 para Petalburg 76.49. A casa 17.0 e o alojamento 76.30 compartilham J102 e têm saídas distintas. O teste de Continue confere a gravação anterior, as posições, a equipe, as insígnias e os bolsos. A matriz de 671 IDs distingue as 70 câmaras de espécies posteriores à Gen 4 da prova de captura.

**[Apoio à IA A · Cais de Lavender](../docs/design/apoio-a-cameras-376/README.md)** · Gen 1–4 Normal `13d56beb` e Hard `e176aed8`. Após o #375, aplicar [gen1-4-cameras-376](../mods/hoenn/gen1-4-cameras-376/README.md). Preservar as 55 câmeras e a sentinela em `0x46EB18`. Coordenar a próxima montagem no [aviso #376](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/376).

Pedidos literais — “Continue” e “Se coordene com ela por meio de avisos, pede pra ela avisar também.”

A IA A confirmou a divisão e a ordem no #376. Sobre `646b946` (#377), o apoio conferiu as três divisas do mesmo banco. Corrigida a vista do estaleiro no canal Sea000 e na praia. Em Normal e Hard, o mGBA carregou a bateria anterior, cruzou nos dois sentidos e retomou do cais e do canal. O recife lateral continuou fechado. As provas incluem os passos laterais nas duas pendências. [Capturas e logs](../Aqui/apoio-a-cameras-376/README.md) · [Teste](../tools/hoenn/test_gen1_4_cameras_376.py) · [Hashes](../roms/SHA256SUMS).

Passaram 12 testes, a auditoria de estabilidade, 664 mapas conectados e a comparação de 11.741 arquivos do Porymap. O Chromium abriu as cinco edições no site local com Gen 1–9 e TESTE preservadas. A publicação no Pages continua separada.

Para a próxima rodada conferir main, #368, #376 e os PRs das IAs A e C. A IA A cuida de Seven e a C da mochila. Restam ao apoio as câmeras de Sea040 e Sea495, onde a imagem do porto coincidiria com água navegável. Preservar a saída para Sea509 e a passagem ao longo da Rota 12.

**[IA C · Progresso da Galactic](../docs/design/estabilidade-c/README.md)** · #376 sobre #375, Gen 1–4 Normal `05937239` e Hard `c801a0ba`.

Pedido literal — “Assuma a IA C, comece.”

Primeiro lote concluído. Em cada edição, duas baterias antigas, 23 batalhas e cinco ciclos de SAVE, reinício e Continue. A derrota não contou como vitória. A saída com 17 recrutas vencidos preservou o bloqueio. A vitória sobre o último liberou a sequência final. A revisita preservou os prêmios antigos ou as três Orbs, conforme a bateria. Nenhuma falha reproduzida nesse percurso. As ROMs continuam as do #375.

[Registros e reprodução](../Aqui/estabilidade-c/README.md) · [Auditoria](../tools/hoenn/test_gen1_4_estabilidade_c.py). A preparação limitou os PS antes da derrota e posicionou o jogador entre trechos. Continuam pendentes na frente C a derrota nas duplas finais, a entrega com a mochila cheia e outros eventos. A IA B pode ligar as duas execuções ao Game Stability.

**[IA B · Travessias sem travar](../docs/design/passagem-segura/README.md)** · Gen 1–4 Normal `05937239` e Hard `c801a0ba`. Após o #374, aplicar [gen1-4-passagem-segura](../mods/hoenn/gen1-4-passagem-segura/README.md). Preservar o carregador de campo em `0x46F340` e o ponteiro em `0x477FD0`. Nenhuma mudança de terreno.

Pedido literal — “Verifique travamentos e bugs e corrija.”

A IA B reproduziu falhas em cinco divisas. Em cada edição, 240 travessias de oito pares corrigidos ou de controle e uma rodada separada de 90 travessias com seis SAVE e Continue passaram no mGBA. [Provas do teste](../Aqui/passagem-segura/README.md) · [Hashes das ROMs](../roms/SHA256SUMS). Passaram 12 testes, a revisão de estabilidade e a conferência dos 11.741 arquivos do Porymap. O Chromium abriu as cinco edições em site local montado dos arquivos finais e do conjunto anterior de Gen 1–9 e TESTE, com hashes verificados.

O #374 já integrou o apoio anterior ao #363. O reparo de memória não fecha as quatro pendências visuais da IA A nem certifica a campanha inteira. A conferência local do player não recompôs toda a cadeia histórica de publicação. Aguardar integração e confirmação no Pages. Ao retomar, conferir main e PRs conforme #368.

**[IA A · Surf, apoio da B e integração do #373](../docs/design/apoio-surf-b/README.md)** · Gen 1–4 Normal `96d43b34` e Hard `fd2c4eaa`.

Pedido literal — “Continue”. Retomar o #363, consultar os PRs simultâneos conforme [#368](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/368) e registrar o progresso por área.

A IA B preparou a primeira correção em `b42d885` e o guia em `3e9b14c`. A IA A adaptou a câmera após #369, validou os percursos sobre #371 e montou o par após #373 com [gen1-4-curvas-surf](../mods/hoenn/gen1-4-curvas-surf/README.md). Preservar a verificação independente do #372. A integração corrige a elevação em Ever Grande, o recorte na costa de Mossdeep e a vista da Rota 132. [Provas e saves](../Aqui/apoio-surf-b/LEITURA.md).

Das 26 linhas iniciais, 24 têm verificação concluída. Restam as mudanças de cenário de Sea000, 040, 472 e 495 nas linhas Margens e Mar aberto. Não repetir a campanha nem reabrir os casos das outras IAs.

**[Quarto golpe dos treinadores](../docs/design/quarto-golpe/README.md)** · Normal `45957bab` e Hard `6ae4338e` sobre o #371. [Somas completas](../roms/SHA256SUMS) e [montagem](../mods/hoenn/gen1-4-quarto-golpe/manifest.json).

Pedido literal concluído — “Sim, corrija todos esses casos e use o 4° slot por favor.” O Magnemite de Aidan já tinha Supersonic no nível 4. No 17, conserva Swift, Thunder Shock e Tackle e recebe Sonic Boom na quarta posição. A mesma regra cobre os seis Voltorb, o Shellder e o Meditite que também começaram com três golpes.

[Provas nas duas edições](../Aqui/ia5-camaras-e-treino/golpes/quarto/README.md) · 7.300 equipes e 18 verificações de limite por edição. Nenhuma mudança nos mapas, nos repertórios do jogador ou nas fichas que sempre tinham quatro golpes. As pendências sobre outros efeitos e transferências do #371 permanecem separadas. A conferência dos downloads públicos depende da integração.

**[Golpes históricos e interações](../Aqui/ia5-camaras-e-treino/golpes/legado/README.md) · Gen 1–4 após o #370** · Normal `bac9cdde` e Hard `508748e9`. [Somas completas](../roms/SHA256SUMS) e [montagem](../mods/hoenn/gen1-4-niveis-legado/manifest.json).

Pedido literal — “"Restam 384 ocorrências para analisar em 73 registros de treinadores. Algumas podem ser legítimas. Vamos cuidar disso agora." E disso aqui tambem: Existem testes extensos, mas ainda faltam verificações individuais de determinados efeitos e interações. Comece.”

Concluído nas duas edições — 384 decisões por edição, 39 trocas abaixo do nível e 345 preservações. A varredura dos mesmos registros cobre níveis do jogador de 1 a 100. No mGBA, 19 cenários de batalha, cópia e uso dos 16 golpes de Smeargle, 80 combinações de pedras e uma evolução com Continue. Preservados os itens do #370, os mapas do #369, os ginásios e o rival do #366. [Comparação](../docs/design/niveis-legado/README.md).

Limites e próximo passo — Starmie de Paul mantém Bubble Beam nos dois casos de transferência `7V`. A origem não indica nível nem comprova uma transferência dentro do jogo. Ampliar os efeitos individuais ainda sem controle, começando pelas demais condições de evolução. O roteiro não cobre todos os sorteios ou todos os efeitos do jogo.

**[IA C · Itens da Gen 1–4](../mods/hoenn/gen1-4-itens-galactic/README.md)** · Normal `e2cee69a` e Hard `aeeb1c31`. Após o #369, aplicar `gen1-4-itens-galactic`. Mantidos o ZIP do Porymap e os avanços da Rota 14, de Birth Island e de Navel Rock. [Provas nas duas edições](../docs/design/itens-galactic/README.md).

Pedido literal concluído “Acho que o nome do item do dialga, e alguns outros, estão errados, não? Pode corrigir? Não eram esses os nomes corretos.”, “De outros pokemon.” e “Também”. Adotei o conjunto clássico para as recompensas da missão Galactic. O mGBA confirmou as três entregas e a permanência dos seis itens após Continue em ambas as edições. Conferi MysticTicket e AuroraTicket nos textos compilados, os guias de itens, a estabilidade e a identidade dos downloads locais. O ensaio começou na etapa 4. Falta conferir os links públicos da main depois da integração. Permanecem as pendências das demais áreas abaixo.

**[IA A · Rota 14, Birth Island e Navel Rock](../docs/design/orla14/README.md)** · Gen 1–4 Normal `202bae59` e Hard `56ff24d4`. Após o #366, aplicar [gen1-4-orla14](../mods/hoenn/gen1-4-orla14/README.md). J505 e suas vistas laterais usam o mesmo contorno. Os dois cais compartilham J717, com fundos distintos para as saídas leste e norte.

Pedido literal mais recente — “Fiz o merge, tem mais coisa pra fazer? Se sim faça no próximo pr. Publique um aviso, pra caso uma ia publicar um pr, pra ela ver se tem outro já publicado e se adequar a ele, pra evitar conflitos, mas sempre atualizar o progresso correto de cada área  já que o trabalho é simultâneo”

Publicado o [aviso permanente #368](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/368) e registrado em AGENTS.md. Concluída a correção visual pendente do #367 e a revisão de campo de Kanto e Sevii. Fotos, gravações, coordenadas e testes no diretório da camada. Na [lista de Surf](../docs/AVISO-REVISAO-PORYMAP-SURF.md), 17 das 26 linhas de partida têm prova. Faltam cinco frentes de Hoenn e duas do Atlas, com a IA B, além de cruzar essas provas com Passagens e Margens. Ao integrar, conferir o último registro no #363 e preservar os dois conjuntos de provas.

**[IA B · Ginásios e retornos](../Aqui/revisao-b/README.md) · #363** · Pedido literal concluído “Você é a IA B. COMECE. Já resolvi o que te pedi antes, siga as orientações do último aviso e último pr”. No par do #362 preservado pelo #364, Normal `80f1b6e1` e Hard `c1da4317`, os oito interiores conferem com o #345. O mGBA confirmou 42 pares com SAVE e Continue e os 46 pontos do #274 nas duas edições. Ver [tabelas e provas](../Aqui/revisao-b/README.md) e [comparações](../docs/design/revisao-b/README.md). As partidas tinham 24 insígnias. Os percursos locais não validam a jornada inicial nem os desvios longos. Não houve edição do jogo ou dos mapas. Casos 11 e 14 cobertos nesse escopo. A fachada de Fallarbor fica com A e as condições de acesso ficam com C. Repetir os controles dos trechos afetados se mudarem terreno, eventos ou acessos.

**[Revisão em três IAs · aviso #363](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/363)** · Pedido concluído “Beleza faz um aviso e divide tarefas pra 3 ias, você não será nenhuma delas.” A divisão consta em `AGENTS.md` e `Aqui/PLANO-SEIS-IAS-GEN1-4.md`. O aviso distribui os 16 casos do #234 entre A (mapas e Surf), B (ginásios e desníveis) e C (Saffron e rival). A execução e a comprovação de cada caso ficam com as três outras IAs. Preservar a revisão manual do jogador. As ROMs e as marcações das listas permanecem como no #362.

**#366 · IA C** · Pedido “Tem conflito sim”. Integrei a main `2698de7e` com os registros das revisões A (#367) e B (#365). Em `errors/README.md` mantive tanto a orientação dos ginásios e retornos quanto a correção do rival. As duas ROMs seguem idênticas às testadas em `d02702a9`. A regressão de habitats do #234 falhava com `python3 -BS` porque a camada do rival importava Pillow ao desfazer o patch. Restrigi essa dependência à exportação do Porymap. Passaram localmente os três testes de habitats e os dois do rival. Continuam pendentes as cenas externas ao roteiro do #363 e a conferência dos downloads da main após o merge.

**[Rival de Pallet · IA C](../Aqui/revisao-ia-c/README.md)** · Gen 1–4 Normal `1c3cf676` e Hard `266ce0bc`. Após o #362, aplicar [gen1-4-reencontro-unico](../mods/hoenn/gen1-4-reencontro-unico/README.md). Com 21 insígnias e vitória em Pallet, o rival local passa para a Rota 19. Os mapas e a Rota 107 foram preservados.

Pedido literal “Você é a IA C. COMECE. Já resolvi o que te pedi antes, siga as orientações do último aviso e último pr ”. Concluída a revisão do #363 sobre o #364 com provas em `Aqui/revisao-ia-c/`. O mGBA confirmou a exceção de sete de Hoenn na Silph, o circuito, as 24 entradas e os três reencontros. O comparativo reproduz a duplicação com 21 insígnias nas duas edições. A revisão usou progresso preparado e manteve o Porymap idêntico. Resta conferir a identidade em cada cena nativa externa ao roteiro do #363 antes de propor o fechamento integral do #238. Após integração, comparar os hashes da main com o manifesto desta camada.

**[Capítulos lendários](../docs/design/lendas/README.md)** · Gen 1–4 Normal `80f1b6e1` e Hard `c1da4317`. Após o #361, aplicar [`gen1-4-lendas`](../mods/hoenn/gen1-4-lendas/README.md). Preservar as variáveis 0x4076 a 0x407A, os eventos dos 13 mapas e os bilhetes compartilhados. Os capítulos são opcionais. As aparições de Sevii e Lilycove ficam nas praias.

**[Mata do lago](../docs/design/mata-lago/README.md)** · Gen 1–4 Normal `4ba3e84c` e Hard `5c2e29b3`. Após o #360, aplicar [`gen1-4-mata-lago`](../mods/hoenn/gen1-4-mata-lago/README.md). Na margem sul da Rota 120, manter as fileiras de árvores pequenas e a curva de terra sob o lago. Ao cruzar para a Rota 121, conferir a sombra até a curva da água e os dois degraus da encosta junto à mata. A mata fica no fundo da câmera, fora da área jogável de J36.

**[Costas e florestas](../docs/design/limites-costa/README.md)** · Gen 1–4 Normal `07eac43f` e Hard `38e82ca4`. Após o #359, aplicar [`gen1-4-limites-costa`](../mods/hoenn/gen1-4-limites-costa/README.md). O motor lê os vizinhos antes de tratar células vazias. Preservar essa ordem e usar a grade editada ao copiar a quina de Lilycove para a Rota 121.

**[Mata de Dewford](../docs/design/mata-dewford/README.md)** · Gen 1–4 Normal `24ae6799` e Hard `8b219531`. Após o #358, aplicar [`gen1-4-mata-dewford`](../mods/hoenn/gen1-4-mata-dewford/README.md). Na 106, J22 termina em y=19. A câmera precisa manter a mata em x=40–59 e a encosta em x=27–39 abaixo dessa linha. O Continue do #358 já renova as duas vistas.

**[Praia de Dewford](../docs/design/dewford-praia/README.md)** · Gen 1–4 Normal `e958f883` e Hard `26425e7e`. Após o #357, aplicar [`gen1-4-dewford-praia`](../mods/hoenn/gen1-4-dewford-praia/README.md). Manter as rotinas de câmera e Continue em costa.s. A ponte preserva os dois níveis e a água lateral usa o comportamento de mar.

**L1 · [Rota 90 e Artisan Cave](../docs/design/rota90/README.md)** · Gen 1–4 Normal `f9cae2ff` e Hard `ca681f42`. Após o #356, aplicar [`gen1-4-rota90`](../mods/hoenn/gen1-4-rota90/README.md).

> Não tô conseguindo entender esse caminho aqui, e ali próximo às duas caves a esquerda, só consegui achar uma. Onde está a outra? E sobre esse caminho onde está o cursor vermelho, tá muito confuso, quero condizente. Com o mapa mundi

A 90 terminava em recife onde o Atlas mostrava a continuação sul. A 91 obrigava a contornar uma parede. A grade física do Atlas ainda deixava seis casas vazias depois de J1546 mesmo após abrir a borda no editor. A correção alinha a grade global, os deslocamentos, a câmera e o GPS. O PR inicialmente traçou no Atlas o atalho superior da 129. A revisão mantém apenas a passagem pela 90 e 91. Os dois lados do atalho recebem recifes e os saves nessas bordas voltam uma casa para a água. Conferir as seis faixas nos dois sentidos e as baterias anteriores antes de publicar outra edição deste trecho.

**L1 · [Surf no sul de Hoenn](../docs/design/sul-hoenn/README.md)** · Gen 1–4 Normal `3b04876d` e Hard `c92da857`. Após o #355, aplicar [`gen1-4-sul-hoenn`](../mods/hoenn/gen1-4-sul-hoenn/README.md).

> Veja se tem algum branch lá? Tinha pedido isso pra outra ia, mas ela não terminou. Primeira foto, exclua essa rota no big map e no jogo. Onde está o cursor com quadrado vermelho. Segunda foto, que isso? Terceira foto, essa rota abaixo também não é necessária, a de cima já é suficiente pra chegar aos locais conectados.

> Não po, onde pintei de branco deve ter rota de surf, mas só ali, pra completar os caminhos.

Na 90, use Surf para a direita a partir de 94.27 (27,16). A câmera convertia os recifes de Hoenn em flores e repetia partes de outros tiles nos vazios. Corrigimos as quatro projeções e a água acima e abaixo de J1573. Conferir no mGBA entrando dos dois lados.

O primeiro recorte do PR #356 deixava dois intervalos no Atlas. A correção abre seis posições de Surf entre a 126 e a 89 a leste de Sootopolis e aproveita só a curva final sob Mirage Island para conectar a 130 à 91. O GPS acompanha os dois trechos em 1× e 2×. A saída da 131 (29,36) para a antiga 42 e o ramal horizontal da 128 para Ever Grande continuam fechados. Os dois nadadores seguem nas rotas de cima.

Na base #355, carregar 94.49 (0,11) e alternar esquerda e direita travava o jogo na sétima troca de mapa. A cópia dos gráficos primários deixava memória ocupada. Em J1580 ↔ J1570, o jogo agora libera o espaço após cada transferência e projeta os sete recifes da 130 na câmera da 91. O roteiro de mGBA em `mods/hoenn/gen1-4-sul-hoenn/provar.py` verifica 30 travessias consecutivas e 11 saves de menu por edição. As provas ficam em `provas/` junto à montagem. A checagem dos trajetos distantes usa as grades. Ao integrar, conferir as duas ROMs e os hashes do menu sobre a main vigente.

**IA 1 · [Pesca com um toque](../docs/design/pesca/README.md)** · Gen 1–4 Normal `6924ac68` e Hard `a10adbca`. Após o #354, aplicar [`gen1-4-pesca`](../mods/hoenn/gen1-4-pesca/README.md). Manter 120 quadros para responder e uma única fisgada nas três varas.

> Por que a pesca tá ruim? Eu tô apertando A logo em seguida da mordida e da como se tivesse perdido. Alguma forma de facilitar isso pra mim?

A Super Rod aceitava 29 quadros e podia exigir vários acertos. Um toque em 16 quadros seguido de uma segunda mordida sem resposta reproduziu a perda. As duas ROMs de `roms/` agora aceitam A nos deslocamentos 0 a 119. A perda no quadro seguinte, a batalha e a captura com Continue foram conferidas em mGBA com bateria preparada. Os downloads do menu local coincidiram com a pasta. A atualização do menu público depende do merge e da publicação pelo Pages.

**IA 1 · [Menu da Gen 1–4](../docs/design/menu-roms/README.md)** · [aviso #353](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/353)

> Desejo saber por que o pr 352 não fez a atualização nas roms. Reforce com um aviso que todas as ias precisam atualizar as roms da pasta rom no PR. Atualize essas roms do menu por favor via PR com as modificações feitas no PR352.

O #351 alterou as duas ROMs. O #352 verificou as correções e preservou os bytes. A montagem da Gen 1–4 confere os arquivos do menu com `roms/` e repete as verificações do #352. O menu só libera o download validado e informa a versão. As partidas com os downloads públicos Normal `2c7c4f98` e Hard `d78df0ee` passaram por Rodney e oito ciclos de zoom em cada edição. O ensaio usa uma bateria preparada. A publicação do menu no Pages depende do merge e da execução do workflow. Depois da publicação, reconferir o menu público.

**B2 · [Guia dos bloqueios por insígnia](../docs/bloqueios-ginasios-gen1-4.md) · [PR #349](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/pull/349)**

“Os gyms ficaram bloqueados em relação a quais eventos e quantas insígnias? Detalhe”

“Especifique tudo isso em uma documentação no mesmo pr, atualize o pr com mais um commit”

O guia reúne as três contagens, os 24 totais, a ordem das pistas, a concentração dos eventos e as duas antecipações entre regiões. O segundo commit só altera documentação. As tabelas foram conferidas com a regra de campo e os dados da Normal `6884ff30` e da Hard `2cd9b0f8`. As [provas dirigidas](../Aqui/eventos-obrigatorios/README.md) continuam sendo as do primeiro commit. A validação integral em ordens regionais distintas permanece pendente. Após o merge, conferir os hashes publicados.

**B2 · [Eventos obrigatórios nos 24 ginásios](../mods/hoenn/gen1-4-eventos-obrigatorios/README.md)** · Gen 1–4 Normal `6884ff30` e Hard `2cd9b0f8`. Aplicar `gen1-4-eventos-obrigatorios` após o #348. Toda pendência no marco atingido fecha as entradas de todas as regiões, inclusive extras e escada do Oak. Preservar as quatro etapas do rival em Circuit Town, Fallarbor, Rune Isle e Lavender Town e as vitórias das baterias antigas. [Provas e limites](../Aqui/eventos-obrigatorios/README.md).

**Pedido do autor** “Todos, sem exceção, todos os eventos devem ser bloqueados. Já falei que esse evento de rivais nos portos não necessariamente são nos portos, remapeie, um deles inclusive pode ser na nova circuit town, e suas batalhas não são opcionais, mas sim obrigatórias, como a de eren e de luffy. Torne todos os eventos obrigatórios antes das respectivas insígnias, e além disso, o personagem na frente do ginásio bloqueando a passagem deve informar pra onde você deve ir, e avisar mais ou menos do que está acontecendo no local. Sem testes excessivos. Faça.”

“Perdão, todos os eventos devem bloquear os ginasios. Todos sem exceções, bloquear os ginasios na altura de suas respectivas insígnias que os eventos requerem”

“Bloqueia o próximo ginásio, não exatamente a próxima insígnia, contigo tem que ser tudo no literal”

“Aí no caso, como não existe uma ordem, todos os gyms ficam bloqueados né”

**Situação** · O par do #348 foi atualizado com os guias, os gatilhos, as duas casas de ciclistas, os reencontros e o encerramento de Porygon. A patrulha Galactic da Diglett’s Cave foi associada ao marco de 22. Os BPS de ida e volta, o ZIP do Porymap, os dois GBA e os hashes foram conferidos. No mGBA, os ensaios dirigidos cobriram três acessos, os quatro locais do rival, uma vitória real por edição e os estados preparados do fim da campanha. A validação de jornadas inteiras por todas as ordens continua separada. Próxima etapa de integração após o merge é conferir o par publicado. [Capturas](../docs/design/eventos-obrigatorios/README.md).

**IA 6 · [Circuit Town · Fachadas e mesa](../docs/design/circuit-acabamento/README.md)** · Gen 1–4 Normal `a360975e` e Hard `b99b6d21`. Após o #347, aplicar `gen1-4-circuit-acabamento`. Preservar as duas portas sem marquise, a fileira de trás do Centro em J432 e a bolsa em (8,4) na sala 96.108.

**IA 5 · [Fly em Circuit Town](design/circuit-fly/README.md)** · Normal `dac12d9b` e Hard `b6371346` sobre o #345.

> Então faz o fly funcionar.

A [montagem](../mods/hoenn/gen1-4-circuit-fly/README.md) mantém a seção 125 compartilhada. A primeira visita libera o ponto 1224 e o Fly usa o retorno 43 da rua norte. O mGBA confirmou nas duas edições o bloqueio antes da visita, a entrada pela Rota 25, SAVE e Continue fora da vila, pouso em (14,11) pelo menu da equipe e registro da visita pela balsa de Pallet. Em uma partida nova com a origem 32, a visita já estava registrada no apartamento.

**IA 1 · [Ginásios extras](../docs/design/ginasios-unicos/README.md)** · [PR #345](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/pull/345) · Gen 1–4 Normal `950047e2` e Hard `9d94fc79` sobre a base do #344.

> Repagine os gym com mais detalhes, e mais coerência naturais, mantendo o tema. Sem rotas alternativas dentro dos gym, seguindo apenas uma rota mesmo.

> Os 8 extras, mantendo os desafios dos clássicos

Cada sala de 87.0 a 87.7 tem uma trilha e quatro abordagens obrigatórias. Os 16 ginásios clássicos mantêm os desafios. Os [arquivos de montagem e as partidas no mGBA](../mods/hoenn/gen1-4-ginasios/README.md) cobrem as duas edições. A equipe reforçada serve para verificar eventos e progressão, sem medir a dificuldade. Para migrar um save antigo, usar Continue com o arquivo `.sav`. A próxima integração deve preservar as grades J920–J927 e o reconhecimento do guia em `0x4E7800`. A publicação em main depende do merge do #345.

**IA 6 · [Início em Circuit Town e ilhotas](../docs/design/circuit-inicio/README.md)** · Gen 1–4 Normal `1d8832fd` e Hard `b3988a79` após o #343.

> Algumas gramas estão sem o contorno correto que faz ficar natural, e em algumas delas, poderia ter pescador trainers pra enfrentar, só as maiores

> Adicione possibilidade de começar o jogo em circuit town. Moraria no 3° andar do prédio.

A origem 32 usa o 3º andar do prédio oeste de Circuit Town. Os outros moradores continuam presentes nas partidas de outras origens. Preservar o evento do Electirizer no prédio leste, os 1.210 blocos de grama alta e as seis vitórias independentes de pesca.

O [roteiro do mGBA](../Aqui/ia6-kanto/circuit-inicio/README.md) cobre a abertura por botões, a escolha do inicial, os presentes, as escadas e o Continue. A nova montagem usa os dois bancos regionais para completar as curvas da areia em 64 mapas. Os seis pescadores ficam nas ilhotas com mais de 180 casas internas. Reed foi enfrentado até a vitória e o save foi reaberto nas duas edições.

**[Circuit Town · Rua norte](../docs/design/circuit-servicos/README.md)** · Gen 1–4 Normal `05416426` e Hard `9fc263ef`.

> Coloque centro pokemon, pokemart e 2 prédios de 3 andares em circuit town por favor.

L1 concluiu as quatro construções após o #341. As [grades e regras](../mods/hoenn/gen1-4-circuit-servicos/README.md) mantêm o porto e a praça e ligam J516 a J432. O Porymap conferiu 11.697 arquivos. No mGBA, as duas edições passaram por Continue da base, travessia, portas, 12 conversas, escadas, cura, compra, retorno à enfermeira e SAVE nos dois terceiros andares. A derrota foi acionada pela rotina nativa com bateria de teste. A comunicação entre jogadores não foi testada. A próxima integração deve preservar o grupo 96 até 107 e o destino 43. A publicação em main depende do merge.

**[Circuit Town · B2](../docs/design/circuit-town-b2/README.md)** · Gen 1–4 Normal `8966ac5b` e Hard `83c2607f`.

> Assuma a B2 da tarefa que está sendo feita, tem um aviso lá, comece a trabalhar.

Após os avisos #338 e #339, aplicamos a B2 à praça do #340. A divisa de 37.44 fica entre x=42 e 43. Os dois interiores, o Atlas, a balsa e o SAVE identificam Circuit Town. O ZIP mantém o mapa e os eventos da B1. As [provas](../Aqui/b2-circuit-town/README.md) incluem o retorno a partir de Pallet e a bateria do #340.

**IA 5 · [Circuit Town B1](design/circuit-town/README.md)** · Gen 1–4 Normal `7ae505bd` e Hard `5da8130f`.

> Queria te pedir uma coisa então, vamos fazer uma town onde é cerulean port? Bem pequena, mantenha o porto, a casa do Bill faz parte dessa cidade, e essa town é uma town com design tecnológico. O nome deve ser relacionado à isso. Faça essa town ser natural. Não quero que acrescente muita coisa rompendo a memória do jogo, você pode usar por exemplo os arquivos de memória das secret bases que foram excluídas justamente pra melhorar isso. Vamos lá, divida primeiro a tarefa em duas e coloque um aviso de pr. Depois que fizer o aviso, assuma a B1

> Tá, manda o aviso pro github logo

O aviso #338 e a atribuição da B2 no #339 entraram na main. A B1 acrescenta a praça, o PC, o passeio e a placa em J516. A camada `mods/hoenn/gen1-4-circuit-town` usa 721 bytes adicionais dentro do banco reservado de Cerulean e mantém as duas ROMs com 32 MiB. O projeto do Porymap confere com ambas. Os percursos do mGBA usaram o treinador da entrada já vencido no teste. A B2 integra Atlas, transições e viagens. Preservar a placa de Bill, as portas e os lagos ao remontar. A publicação no Pages depende da integração.

**IA 6 · [Ilhotas e nadadores](../docs/design/ilhotas-surf/README.md)** · Após o #335, Gen 1–4 Normal `bfa9a194` e Hard `3d656876`.

> "coloque mais treinadores em rotas de surf que tem poucos ou nenhum treinador.. Sobre aquela rota vermilion, celadon e fuschia, falta treinadores, e as ilhas já tem um tamanho legal, poderia ter grama nelas com pokemon selvagens ao invés de árvores e decorações. Faça isso em todas as ilhotas com espaço que não seja de borda, de praia, gerados pelo jogo, com mais de 4 tiles internos sem conexão com a praia, pra gerar gramas e wild pokemon, distribua conforme regras especificadas no último pr que houve atualização de famílias de pokemon.. Que foi meio recente." continue fazendo isso.

As rotas 26 e 97 passaram de quatro e zero treinadores para oito e seis. Outros 54 trechos vazios receberam um nadador cada. O Porymap e as duas ROMs incluem 1.210 blocos novos de grama em 97 ilhotas, com no mínimo cinco casas internas contíguas livres. A espuma, a água e as conexões permanecem iguais. A [montagem](../mods/hoenn/gen1-4-ilhotas-surf/README.md) registra posições, origens, pesos e reservas de código. Preservar a última etapa em gen1_4_downloads.py, o seletor em 0x112148 e a retomada encadeada em 0x51EE28.

No [mGBA](../Aqui/ia6-kanto/ilhotas-surf/README.md), as duas edições passaram pela retomada de uma bateria antiga, pelos sorteios nas três fases, por encontros ao caminhar nas duas rotas e em Hoenn e por uma vitória salva contra Milo. Os demais treinadores tiveram seus times e flags conferidos por rotinas nativas. A prova parte de posições preparadas. Não há outra edição de mapa pendente neste pedido. O próximo passo é a revisão do PR. Merge e publicação no Pages ficam fora desta entrega.

**21/12 · L2 · [Curva de Cinnabar](../mods/hoenn/gen1-4-curva-cinnabar/README.md)** · Após o #334, Normal `b7f3af2b` e Hard `de14c088`. Duas pedras a menos acima do ginásio. Manter a diagonal e o Continue em 0x154BC00.

> Contorno de cinnabar tá um pouquinho só esquisito.

A L2 suavizou a curva das pedras na junção das Rotas 21 Sul e 20. A água bloqueada atrás da diagonal em (23,48) permanece como fundo. A passagem foi conferida no mGBA em ambas as edições, com saves do #334. [Provas](../Aqui/l2-curva/README.md).

**[Ever Grande · prédio de Steven](../docs/design/ever-grande-steven/README.md)** · Gen 1–4 Normal `3e2fafbf` e Hard `f8151adc`. L1 sobre o #332, base `bba40f1`.

> Perfeito, a família dele ficará no último andar, que será o 4° andar do prédio, esse andar será luxuoso, sua família se mudou da casa de Mossdeep pra cá, e ele da alguma coisa naquela casa de Mossdeep né? Troque pra cá. Essa casa virou prédio e ele mora no 4° andar luxuoso. O modelo será um prédio de 4 andares, no andar 3 será outra família. Os 3 primeiros andares, deve ter design de prédio normal, com aquelas duas famílias que descrevi que davam os itens, a terceira não dá nada e reclama do barulho da casa de cima em diálogo, fala que o Steve ouve muito heavy metal.
>
> Hm dive não precisa, já ganha no início do jogo. Só o beldum, mas esse beldum será 6 ivs, adamant e shiny
>
> Essa ia adiantou algo de evergrande, conclua com o que te pedi, e te avisar, ela falhou em verificações do porymap

O teste `test_all_maps_and_aliases` ainda esperava 2.112 mapas após o #332 adicionar o Mart (2.113). Com o 3º e o 4º andar, a contagem passou a 2.115 mapas e 1.743 plantas. Os dois primeiros andares usam mapas existentes. O [teste de regressão](../tools/porymap/test_campanha.py) confere também portas e escadas. Os 34 testes com `PORYMAP_CTRL_S=1` passaram. A reexportação confirmou 11.663 arquivos contra ambas as ROMs.

A [montagem da L1](../mods/hoenn/gen1-4-cobertura/README.md) preserva o Poké Mart 96.95, a costa e as rotas da IA 1. A torre tem duas famílias com os itens originais, vizinhos no 3º e Steven e a mãe no 4º. Revanche após a vitória no ginásio. A Poké Ball do pós-Liga mantém a retirada única de Mossdeep e entrega Beldum shiny Adamant de nível 5 com seis IVs em 31. Dive continua no início.

Os seis cenários de mGBA por edição usaram saves de ensaio, posições e condições preparadas. A L1 verificou portas, escadas, diálogos, presentes, revanche, Continue de saves anteriores, equipe, PC e falta de espaço. [Normal](../mods/hoenn/gen1-4-cobertura/provas/Normal.zip) · [Hard](../mods/hoenn/gen1-4-cobertura/provas/Hard.zip) · [Hashes completos](../mods/hoenn/gen1-4-cobertura/manifest.json).

Entrega em PR para revisão. Antes de integrar, conferir a base remota e o resultado do Porymap no GitHub. O ensaio não percorre a campanha desde o início.

**IA 6 · [Cerulean Port](../docs/design/cerulean-cais/README.md)** · Base #330, `fab8214e`. Gen 1–4 Normal `28686e3f`, Hard `5b9bcbd2`.

> Encosta de cerulean port toda esquisita. ALI É PRA FECHAR A MONTANHA E O RESTO É ÁGUA. Põe pedrinhas pra cercar, troque o lado da onde fica a frente do barco, e onde tiver a frente desse barco, não põe pedrinhas, é o espaço pra uma "saída e entrada de barcos"
>
> Teve vários avanços nesse meio tempo
>
> Continue o que te pedi
>
> Tem uma pedra próximo a encosta da montanha que você tirou o acabamento ali da montanha. E perto do barco, da pra enfileirar mais pedra. Não pode parecer que o personagem tem acesso via surf.
>
> O contorno do porto com a montanha e com a água batendo na grama ali em cima pode melhorar, e você colocou uma borda de água azul escura sem sentido, não pedi isso.

Revisão concluída no PR #331. A [comparação das margens](../docs/design/cerulean-cais/margens.png) mostra o recuo atrás da casa, o pé da encosta e a quina da cerca. As 45 células revistas desde `902aa67` mantêm as alturas e colisões. A água passou a usar a paleta 4 até a margem. Em futuras edições, usar os blocos 31F a 326 no mar deste porto e manter os dois lagos do jardim separados.

Concluídos o fechamento da encosta, a água e a orientação do barco em J516. A [montagem](../mods/hoenn/gen1-4-cerulean-cais/README.md) preserva as conexões. As pedras agora preservam a margem em (41,17) e (71,8). O contorno fecha contra o casco e reserva o vão ao barco. [Provas com baterias preparadas](../Aqui/ia6-kanto/cerulean-cais/README.md) em Normal e Hard, inclusive Continue sobre uma posição que virou pedra. Os 11.649 arquivos do Porymap conferem com as ROMs. Resta a integração do PR. Na próxima edição, manter a coluna 71 bloqueada para Surf. O save da primeira versão do PR em (71,12) retoma em água livre em (70,15).

**21/12/2026 · L2 · [Ponte de Dewford e passagem de Cinnabar](../Aqui/l2-praia/README.md)** · Base #329, `345eade`. Gen 1–4 Normal `2865acfd`, Hard `3f151d32`.

> Tile de praia defeituoso em dewford ao lado da ponte, cinnabar está sem espaço pra trafegar sem surf acima do museu.
>
> Perdão, acima da casa e dos gym
>
> Ao lado da ponte grande do porto, perto da banca
>
> Na mesma dewford agora falta uma de curva, o tile acima ainda tá esquisito. Já em cinnabar tem uma penca de pedrinha já falei, as pedrinhas são só o contorno, não precisa desse excesso. Conserte somente essas coisas no mesmo pr rapidinho pq o limite tá acabando, evite testes excessivos.

Revisão do #330 · Curva de J23 em (3,12) e filtro de mar aberto na borda de J489. Nesta revisão, conferir só os dois recortes e a dupla Gen 1–4.

A [montagem](../mods/hoenn/gen1-4-praia-dewford/README.md) fecha a espuma de J23 junto ao poste e dá acesso a pé acima da casa e do ginásio em J489, com saída para a rua pelo lado da placa. Em J511 as pedras continuam visíveis e a faixa de Surf está livre até os recifes. Manter a cadeia de Continue, inclusive o ajuste de Surf para caminhada se a posição antiga virou terra. Em Pallet, só o teste de regressão foi atualizado para o #329.

[Galeria](../docs/design/praia-dewford/README.md) · Cada edição passou por 162 passos, cinco bloqueios e 18 saves no mGBA. Os cinco recortes do Porymap ficaram sem alertas. Na primeira versão passaram 33 testes do editor, 21 de regressão e o carregamento local no Chromium. Os testes locais não confirmam publicação no Pages.

**21/12/2026 · L2 · [Passagens e sobreposição](../Aqui/provas-ia2-gen1-4/telhados/README.md)** · Base #326, `b6e4440`. Gen 1–4 Normal `2456aac5` e Hard `9a51778a`.

> Por que em cinnabar e em todas as partes não editadas do jogo, por exemplo, eu consigo passar atrás dos prédios, e o jogo entende isso quando tô passando e mostra apenas partes do personagem, e nas que a I.A gerou não consigo passar? Mexeram no ginásio de cinnabar e encurtaram ele, fazendo ficar defeituoso o acabamento. Em outros lugares também tá assim, mó feio. Corrija.
>
> Quis dizer que em outros lugares não dá pra passar também, o acabamento já tá melhor em vários lugares, mas aí em cinnabar não tá.
>
> Árvores e outras coisas também estão assim.
>
> Não é pra alterar as estruturas, e sim esse tipo de passagem, que é alguns lugares não tá deixando.

> Você agora é a L2. Se tiver algo inacabado que estava fazendo antes, termine. Mas progrida como L2 de acordo com o que o novo aviso pede.

**[L2 · Moradias](../Aqui/l2-moradias/README.md)** · Conferidas 25 localidades, 63 fachadas e as 15 famílias desse recorte no projeto do Porymap. As 22 revanches individuais pendentes foram vencidas nas duas edições com time de teste reforçado, retorno à sala, save, Continue e novo convite. Os caminhos residenciais foram calculados na grade. Os pontos antigos fora da edição ficaram fora dos percursos em jogo.

**Escopo da correção** · O Porymap gravou a passagem em 258 casas de 26 mapas editados. Os oito ginásios, 17 prédios portuários, 45 árvores e o toldo preservam a forma e o lugar. A camada inferior do beiral de Cinnabar acompanha a margem. Os fundos decorativos continuam fechados. [Montagem e coordenadas](../mods/hoenn/gen1-4-telhados/README.md). O novo par inclui o #326. A regressão de habitats em Python sem pacotes externos voltou a rodar ao carregar Pillow só nas rotinas que geram imagens.

**Verificações locais** · 48 percursos de ida e volta com 516 passos por edição no mGBA. Posição preparada no início do trecho e chegada à Ilha 4 já marcada. ZIP conferido com as duas ROMs, 33 testes do editor, 40 da seleção de campanha e distribuição, 12 de rotas marítimas e seis da infraestrutura. Reconstrução e abertura no Chromium conferidas. Gen 1–9 e TESTE preservadas. A publicação no Pages depende do merge.

**L1 · [Moradias e revanches](../mods/hoenn/gen1-4-moradias/README.md) · [Aviso L1 e L2](../AVISO-MORADIAS-L1-L2.txt)**

> Divida essa tarefa em L1 e L2, você será a L1, por quanto só publique em um pr todo seu avanço, considere o que outras ias já fizeram e faça um aviso da divisão.

PR único #326. Integração sobre 26b1eae (#327), com mercado de Pallet em 96.13 e 81 pisos em 96.14–94. A L1 inclui 47 entradas, 100 conversas e 24 endereços. Normal `fbdd44b8`, Hard `433b1ed4`. Porymap conferiu 11.649 arquivos. [Galeria](../docs/design/moradias/README.md) e sete ZIPs de mGBA por edição. Em saves antigos dentro de uma casa ou ginásio, sair e entrar para recarregar os personagens.

Resta à L2 conferir a cobertura das fachadas e dos percursos pendentes pelos mapas e executar as outras 22 revanches completas. As duas lutas comprovadas são Erika e Tate e Liza. Não há publicação direta na main.

**IA 5 · [Parte 2 do #324 · Portos e divisas](design/detector-portos/README.md)**

> Tem um aviso, você é a responsável pela parte 2, comece

Sobre o #325, acrescentei oito regras ao revisor de tiles e comparei 12 pares de recortes arquivados. Os dez defeitos foram detectados antes e ficaram sem alerta depois. Pallet e Water Path serviram de controles. Use `--camera` para conferir o banco vizinho e `--limite` apenas em bordas fechadas. Normal `41fb9713`, Hard `2c00bbce` e ZIP do Porymap preservados. Sem nova camada de jogo.

**IA 6 · Six Island e Water Path após o #324 · Gen 1–4 Normal `41fb9713` e Hard `2c00bbce`**

> Eu pedi no big map a rota de surf porque esse caminho existe. Não pra alterar nada ali. O caminho já existe. Desfaz isso e volte essa parte ao que era antes, se vira

As duas grades voltaram à versão anterior ao #317. A rota do #306 no Big Map continua em 1× e 2×. Preservar a trilha de terra, o limite do porto e as encostas. Os demais ajustes do #317 e do #320 continuam em vigor. O Continue usa `0x47AA00–0x47ABFF` na área liberada de J638 e chama o código do #320. [Antes e depois](design/water-path-original/README.md) · [Montagem](../mods/hoenn/gen1-4-water-path-original/README.md) · [mGBA](../Aqui/ia6-kanto/water-path-original/README.md)

**IA 6 · PR #317 sobre o #318 · [Aviso permanente #319](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/319)**

> Tá com conflito. Coloque um aviso pra todas as ias fazerem o envio de imagens antes e DEPOIS, como você fez a cada PR, da mesma forma, mesmo FORMATO. NENHUMA DE VOCÊS precisa acompanhar os testes e os merge até o final.

A ordem de montagem é diálogos em inglês e depois portos. O aviso está no AGENTS.md, no plano das seis IAs e no modelo de PR. O [gerador de comparações](../tools/antes_depois.py) reproduz o formato do #317. A entrega do PR independe do fim da CI e do merge.

**IA 6 · Portos e rival por insígnias · [Imagens](../docs/design/acabamento-portos/README.md)** · Base #318, `9bb9ed08`. Gen 1–4 Normal `490ac6d5` e Hard `2fb787fb`.

> Ligue essa parte aqui a essa rota ao lado com uma nova rota de surf por favor

> Isso aqui tá horrível. Corrija tudo isso pelo amor de Deus. Montanha pela metade, mulher que não devia tá na água. As pedrinhas não estão fechando ali depois do barco, e mais montanha pela metade.

> Todas as casas de barco, em todos os lugares, estão com tiles defeituosos de acabamento na lateral direita, com pedaço verde que não existe, corrija onde aplicável.

> E essa papagaiada do rival que já especifiquei como era e vocês tão insistindo em fazer com um cara no porto

O rival aparece sozinho em Vermilion, Slateport, One Island e Lavender Port com 6, 10, 14 e 17 insígnias, respectivamente. A balsa só transporta o jogador. O novo canal liga o cais de Six Island à Rota 72 por Water Path. A entrada de Sevault Canyon recebeu uma encosta contínua, o recife fechado e a treinadora em terra. Foram corrigidas 13 paredes de casas de barco.

[Montagem](../mods/hoenn/gen1-4-acabamento-portos/README.md) · [Campo e combates](../Aqui/ia6-kanto/acabamento-portos/README.md). Preservar J638, J654 e J657, a janela 0x47A400–0x47AFFF e o código que substitui os atendentes do #243. Conferidos no mGBA os quatro marcos por edição, a derrota e a revanche, o Continue antigo e novo, o trajeto nos dois sentidos e o desembarque. Os ensaios partem de baterias preparadas. A revisão de todas as demais cenas do caso 16 continua separada. Mantidos o fechamento oeste do #313 e as 422 projeções do #316, com mais três na câmera de Coast 30. A publicação no Pages depende da integração.

**20/12/2026 · IA 5 · [Diálogos em inglês](../Aqui/ia5-camaras-e-treino/dialogos-ingles/README.md)** · Base #316, `d6cc6be2`. Gen 1–4 Normal `8bc99789` e Hard `4a9bb72d`.

> O jogo é todo em inglês. Não era pra ter diálogo em português, troque isso já.

A [montagem](../mods/hoenn/gen1-4-dialogos-ingles/README.md) corrige 63 textos por edição na família, nos clubes de Mauville e Cerulean, nos encontros de Eren e Luffy, nas dicas da Pokédex e na Rota 26. Mantidos os endereços, os comandos, o projeto Porymap e a Gen 1–9. Quatro testes de idioma, rotas e ciclismo passaram. A amostra no mGBA cobre quatro conversas. A validação do navegador e a comparação dos arquivos locais do Pages passaram.

O #318 entrou na main antes do #317. O par dos portos foi remontado sobre os 63 textos traduzidos.

**20/12/2026 · IA 2 · [Poké Mart de Pallet](../Aqui/provas-ia2-gen1-4/mart-pallet/README.md)** · Base #314, `b9f62b6`. Gen 1–4 Normal `d7a7ff23` e Hard `02f14c70`.

> Crie um pokemart em pallet, acredito que agora temos um espaço pra ele, não?

**Concluído na branch** · O Porymap 6.3.1 alterou a área a oeste do porto em J481. Loja com entrada independente, dez itens e retorno pelo tapete. [Montagem](../mods/hoenn/gen1-4-mart-pallet/README.md) com o projeto completo e as duas ROMs. Nenhuma alteração na Gen 1–9 ou TESTE.

No mGBA, a única mudança assistida de posição foi preparar um save em Pallet no par anterior. Nas duas edições o Continue mostrou a loja. Red comprou uma Potion por 200, salvou, reiniciou e saiu pelo tapete. Revisão restrita a Pallet e ao novo interior. Passaram os 15 testes do editor, 15 de campanha e distribuição selecionados, os SHA-256 e a abertura das cinco versões no Chromium. A publicação no Pages depende do merge.

**20/12/2026 · IA 5 · [Four Island e saídas de Surf](../Aqui/ia5-camaras-e-treino/saidas-surf/README.md)** · Base #311, `1ca01a5b`. Gen 1–4 Normal `f86a3ed4` e Hard `d8f9f4db`.

> Four island, em uma parte não devidamente tampada por pedrinhas, e se tem uma rota de surf pra baixo, por que ela não existe aqui? Tenho achado muitos erros sobre isso. Com porymap, revise as rotas pra ver se estão coerentes com o mapa mundi, elas devem estar da mesma forma que o mapa mundi, edite quando não estiver.

**Concluído** · A ilha só tinha ligação oeste e o início do canal sul estava fechado. Foram corrigidos os dois pontos das fotos e ligadas as grades J635 e J1345. A passagem de seis casas leva à Rota 66. Com as demais margens, são 586 blocos em 29 grades, 16 travessias e seus retornos. O mGBA conferiu os dois sentidos nas duas ROMs, incluindo o trecho seguinte da Rota 66 e a saída oeste de Four. A auditoria das grades encontrou caminho local nos nove pares do Atlas que dependiam de mapas nativos. O ZIP foi conferido com as duas ROMs. A montagem local do player entregou arquivos idênticos.

**Integração e limites** · Aplicar [saídas de Surf](../mods/hoenn/gen1-4-saidas-surf/README.md) depois de encostas-mata. Preservar `0x51A400..0x51AFFF`, `0x51E200..0x51EAFF`, `0x520000..0x521FFF` e os adaptadores de câmera e gráficos. Os [79 pixels fora da projeção direta](../Aqui/ia5-camaras-e-treino/saidas-surf/atlas.json) ficam discriminados para conferência. O emulador cobriu as áreas editadas. Falta integrar o PR e publicar pelo fluxo normal do projeto.

**20/12/2026 · IA 2 · [Rota 97 · Encostas e mata menor](../docs/design/encostas-mata/README.md)** · Base #310, `607ee34`. Normal `d6485cb9` e Hard `be657b92`.

> O primeiro círculo amarelo não faz sentido, tá certo. mas os dois da parte menor sim, corrija pois falta árvore ali  e o que você circulou em vermelho das e costas,  corrige também pfvr

> Falta só duas árvores na parte esquerda ali, na verdade uma, pq aquela você deixou pela metade não sei porque.
>
> Parte direita, perdão

Concluída a correção na mata direita da foto junto à Rota 18. A prévia do #310 era a referência de copas. A área amarela maior permanece igual à referência. Em relação ao primeiro par do #311 (`22ae8ed`), a árvore antes encoberta foi levantada e outra foi acrescentada no vão oposto. As três bases estão visíveis. Só mudaram os pixels de x=27–28 e 31–32 em y=73–75 de J1837. A encosta oeste e as duas diagonais foram refeitas. O Porymap 6.3.1 leu de volta as 84 alterações em J1837 desde o #310. Altura, colisão e passagens de Surf permanecem iguais. Só o trecho editado e a primeira fileira da conexão entraram no percurso do emulador. Cada edição passou por oito retomadas das versões #307, #308, #310 e da primeira montagem do #311, 16 travessias, dez bloqueios e um novo SAVE com reinício.

[Montagem](../mods/hoenn/gen1-4-encostas-mata/README.md) · [Provas](../Aqui/provas-ia2-gen1-4/encostas-mata/README.md) · [Regressão](../tools/hoenn/test_gen1_4_encostas_mata.py). Entregar ZIP, ROMs, BPS e SHA256SUMS juntos. Sem alterações nas edições Gen 1–9 ou TESTE. A montagem local do player confirmou os hashes das duas ROMs e a abertura das cinco edições no Chromium. Passaram os 15 testes do Porymap e os 11 de regressão. Próximos passos de entrega são a revisão do PR, o merge e a publicação pelo Pages.

**IA 4 · [Margens da Rota 97](../docs/design/margens-naturais/README.md) · 20/12/2026** · Base #309, `6b75522`. Normal `bc8f610f` e Hard `dd165300`.

> Não, era pra ser cheio de árvore fechando, mas com transição natural pra água. Só isso.

Concluído no trecho da foto junto à Rota 18. No Porymap 6.3.1, abra `JourneyCyclingChannel` em (23, 75). A mata fecha as duas margens e o barranco acompanha a curva do canal. As oito colunas de Surf permanecem livres. J1837 tem 90 mudanças em terreno bloqueado e três de contorno na água. As colisões e o comportamento de Surf foram preservados. A câmera do Continue inclui a diagonal nordeste da Rota 18. A travessia reaproveita os gráficos primários comuns e mantém a troca das paletas e do banco secundário. O mGBA abriu baterias do #307 e do #308 dos dois lados, confirmou dez bloqueios, 16 travessias seguidas com zero buffers pendentes por edição e o retorno pelo menu em Surf.

[Montagem, hashes e provas](../mods/hoenn/gen1-4-margens-naturais/README.md) · [Regressão](../tools/hoenn/test_gen1_4_margens_naturais.py). O percurso ficou na área editada e na primeira fileira da conexão. Sem mudança nas ROMs Gen 1–9. Para integrar, manter o ZIP do Porymap, o par de ROMs, os BPS e as somas juntos. A publicação depende do merge e do Pages.

**20/12/2026 · IA 3 · Testes de Hoenn após o #308.** A suíte padrão mantém as verificações reproduzíveis com os arquivos do projeto. As [comparações históricas das revisões 165, 170 e 171](../tools/hoenn/historico/README.md) têm execução separada por fonte. Essa mudança mantém as ROMs, o ZIP do Porymap e as evidências do #308.

**20/12/2026 · IA 3 · [Rota 104, Rota 97 e faróis](../mods/hoenn/gen1-4-saida-104/README.md)** · Base #307, `02b3b35506d2121a4916e8cbe9d3e4a676e202fc`.

> Quero uma saída aqui pra rota principal de surf ao lado, o projeto avançou muito com porymap, faça com porymap por favor.
>
> Já tem um braço de rota de surf ali no mapa, localize
>
> Isso aqui não tá nada natural. Sobre as pedrinhas, não está fechando direito nessa nova rota de surf perto de vermilion. E por último, a sequência de pedrinhas tampando em vermilion deveria ser ali, do lado do farol. Termine o que te pedi antes e termine tudo que te pedi agora.

Aplicar `gen1-4-saida-104` após `gen1-4-ciclismo`. A [saída oeste](../Aqui/provas-gen1-4/ia3/saida-104/README.md) aproveita o braço da Rota 38 e mantém a arte do Atlas. A [correção em Kanto](../Aqui/provas-gen1-4/ia3/recifes-vermilion/README.md) preserva a largura da Rota 97 e recupera nadadores que ficaram ao sul dos faróis. O Porymap conferiu 11.485 arquivos. As provas de controle e SAVE no mGBA correspondem a Normal `dd6fbadf` e Hard `28f81109`. Não extrapolar as provas dos quatro mapas para as outras áreas. Gen 1–9 e TESTE sem alterações.

**IA 2 · [Rota 97 e Casa dos Ciclistas](../mods/hoenn/gen1-4-ciclismo/README.md) · 20/12/2026** · Integração sobre o PR #306, `4ece702`.

> Aqui deve ter uma nova rota de surf ligando a rota em L que liga celadon a vermilion. Essa rota de surf deve ser feita nos novos moldes, com porymap. Além disso, aí tem a ciclying road né? Pra melhorar, o pai do personagem dará a bicicleta junto com a vara de pesca, assim, o jogo não tá especificando quando interage com o pai, que é o pai que tá falando, não tem Dad também..  Como a loja de bicicleta fica inútil com isso, faça essas lojas de bike serem uma casa de batalhas contra ciclistas, 6 ciclistas após concordar com o desafio, e o 7° que é o vendedor te dará 5 star piece se chegar até ele e ganhar dele. Esse desafio só está liberado após ganhar 6 insígnias. Cuidado que tem outra ia, fazendo outras coisas de mapa.

A marca do Atlas foi interpretada como a margem da Rota 18 junto a Fuchsia. O Porymap editou J509, J1836 e J1837. [Provas no mGBA](../Aqui/provas-ia2-gen1-4/ciclismo/README.md) e [hashes das ROMs e do Atlas](../mods/hoenn/gen1-4-ciclismo/manifest.json) cobrem a Normal `e04c432f` e a Hard `9144a794`. Preservar a Mirage Island e as passagens da IA 4. O pai entrega a bicicleta e a vara, com a exceção de Littleroot. A sexta insígnia libera os dois circuitos. A vitória sobre o vendedor vale cinco Star Pieces por loja.

O teste acelerado verifica a progressão e o pagamento. A dificuldade com equipes comuns continua em avaliação. A próxima integração deve partir deste par após o merge, atualizar também o projeto Porymap e conferir a publicação no Pages.

**IA 4 · [Surf e Mirage Island](../mods/hoenn/gen1-4-surf-122-sevii/README.md)** · Base #305, `7b6b476`.

> Esse pedaço aqui onde tá o cursor, esse quadrado, é uma rota de surf. Por que não está marcado? Deve ter uma rota de surf também, onde tá o outro cursor na segunda foto, naquela seevii island, ligando a rota de surf principal ao lado, faça nos novos moldes estabelecidos com porymap.
>
> A mirage island deve estar disponível sempre e deve ser especificada no mapa.

Concluído o traçado da Rota 122 e a ligação de Water Path à Rota 72. A Mirage Island aparece todos os dias na Rota 130, com nome no Atlas em 1× e 2×. [Provas](design/surf-122-sevii/README.md) nas ROMs Normal `800ee7cd` e Hard `9ad47235`. O projeto `Porymap/Journey-Gen1-4.zip` começa por `e2228e13`. A verificação abrange as baterias de jogo das áreas editadas. Estados instantâneos do emulador ficam fora da prova. A integração na main e a publicação do player dependem do merge.

**IA 5 · [Numeração das rotas de Surf](../Aqui/ia5-camaras-e-treino/rotas-surf/README.md)** · Revisão após o #304, em `ed6e5506`.

> Nome com número das rotas de surf inventadas, assim como as rotas já existentes, complete com números que ainda não existem a partir da última numeração de kanto. Mude o nome onde aplicável, seja no big map ou ao entrar nas rotas.. E em diálogos que referenciam a rota.

A [montagem](../mods/hoenn/gen1-4-rotas-surf/README.md) distribui 494 mapas de superfície e cinco de mergulho pelas Rotas 26 a 96. O Atlas, os avisos, os treinadores, a placa de Celadon e as pistas de missão usam a mesma numeração. Os mapas de desembarque mantêm o nome do local. Kanto conserva 1 a 25 e Hoenn, 101 a 134.

A Normal `e2740758` e a Hard `49f3a8df` passaram pela conferência de continuidade dos 71 trechos, pelas travessias no mGBA nas Rotas 26, 38 e 56 e pela preparação local dos downloads. Preservar a opção de nome no Porymap, a tabela do Atlas em `0x4E24C8`, a chamada em `0x1A6FAE` e a reserva de `0x523200` até antes de `0x524400`. O traçado e as colisões seguem os do #304.

**IA 5 · [Encosta do porto de Two Island](../Aqui/ia5-camaras-e-treino/encosta/README.md)** · Revisão após o #303, em `b09dc360`.

> Montanha pela metade? Mesmo sendo área inacessível, não pode ter nada no jogo assim

A borda de mar aberto encobria o pé da montanha a partir da linha 20. A [correção no Porymap](../mods/hoenn/gen1-4-encosta/README.md) fecha os três patamares de J633, a lateral leste e a ligação com J641. Na Normal `300f1f72` e na Hard `a8ca1376`, o jogador percorreu 46 passos de Surf entre a Coast 33 e o barco, com reinício e Continue em (15,19). Colisão, altura, eventos e conexões preservados.

Na integração, manter a borda de 64 × 36, a exceção local no filtro do #299, as praias do #303 e os arquivos de download e do Porymap em conjunto. As demais áreas seguem na [lista de revisão](../docs/AVISO-REVISAO-PORYMAP-SURF.md).

**IA 6 · [Praias das ilhotas](../Aqui/ia6-kanto/ilhotas/README.md)** · Revisão sobre o #302.

> Agora tem grama nas ilhotas, mas elas não estão coerentes com os tiles das ilhotas e tá muito feio, algumas muito pequenas, com 4 tiles de grama, nem fazem sentido ter grama, mas melhora a coerência pfvr, pra que fique natural. Tem algumas ilhotas tbm que parece que fica entrando água na ilhota.

Concluídas as moitas, a areia e as curvas de espuma nas [18 grades](../docs/design/ilhotas/README.md). [Montagem](../mods/hoenn/gen1-4-praias-ilhotas/README.md) após o #302, Normal `32bb13fd` e Hard `716557e1`. O mGBA confirmou 379 células, 33 trajetos de ida e volta por edição e o Continue em 90.60 e 90.64. A [lista de revisão](../docs/AVISO-REVISAO-PORYMAP-SURF.md) permanece parcial. Retomar as Rotas 13 a 15 no próximo lote, preservando os trechos aprovados.

**[Gen 1–4 · Grama nas ilhotas](../mods/hoenn/gen1-4-ilhotas/README.md)** · Em 13 ilhotas do Atlas, os encontros terrestres passaram da areia para a grama alta. Após o #301, Normal `b0798804` e Hard `c3c48f57`.

**19/12 · IA 1 · [Nadador de Sea 31](../mods/hoenn/gen1-4-nadador/README.md)** · Após o #300, Normal `beb939fb` e Hard `7ea78ebd`. Em 90.66, preservar o evento 1 em (5,9), o acesso pela direita em x=6, y=10–16 e a migração de saves em `0x478080`. O Continue mantém o jogador na posição salva.

**19/12 · IA 1 · [Saída sul de Three Isle Port](../mods/hoenn/gen1-4-sea31/README.md)** · Após o #299, Normal `27807410` e Hard `f9b66197`. Manter as conexões recíprocas 37.49 ↔ 90.66, as grades J643 e J1182, a faixa navegável no Atlas e o código em `[0x477F00, 0x478080)`. A travessia reutiliza os gráficos primários para evitar o acúmulo de 20 KiB por passagem.

**19/12 · IA 1 · [Contorno de Surf](../mods/hoenn/gen1-4-mar-aberto/README.md)** · Após Lavender e a Rota 12 do #298, Normal `4328ef3b` e Hard `e787bce8`. O Porymap e o mGBA conferiram 11.503 blocos em 437 mapas, incluindo o estaleiro. Preservar o canal de Petalburg, a borda da câmera em `0x477C00` e a tabela de Continue em `0x50C400`.

**IA 6 · [Lavender e Rota 12](../Aqui/ia6-kanto/costa-lavender/README.md)** · Primeiro trecho da [lista do #297](../docs/AVISO-REVISAO-PORYMAP-SURF.md).

> Comece a fazer o que tá na doc.

Após o Atlas de Petalburg, a [montagem](../mods/hoenn/gen1-4-costa-lavender/README.md) atualiza J853 e a câmera das margens. Normal `2c428062` e Hard `230042a4`. O mGBA confirmou 11 divisas nos dois sentidos, três desembarques e Continue em cada edição. A próxima revisão começa nas Rotas 13 e 14, Coast 25 e 26. Manter os acabamentos do #293.

**19/12 · IA 5 · [Atlas e Petalburg Coast](../Aqui/ia5-camaras-e-treino/atlas-petalburg/README.md)** · Gen 1–4 após o #295.

> Tem conflitos, conserte essa parte do mapa, pacifidilog. Parece que a rota de surf tá cortada. Coloque borda preta em todos os blocos de cities e towns. E as cavernas coloque marrom e com formato de caverna. A petalburg coast também deve poder ser acessada pela rota horizontal ali ao lado, crie um acesso.

O #295 incorporou o #294, Seven Island e a Rota 115 e entrou na main em `bbe30bf3`. A [etapa seguinte](../mods/hoenn/gen1-4-atlas-petalburg/README.md) corrige as duas escalas do Atlas e cria a passagem de cinco tiles por J1514, J1537 e J1549. As conexões de Pacifidlog com as Rotas 131 e 132 já existiam. Na Normal `caf547ce` e na Hard `9c46c5d1`, o teste de campo percorreu o novo canal nos dois sentidos, com reinício e Continue no meio. Em Pacifidlog a revisão foi do Atlas. A imagem do player acompanha os cartuchos.

Próximo passo da integração — conferir o PR complementar sobre o #295 antes de publicar no Pages. Preservar o espaço de `0x4EAE00` até antes de `0x4EB000`, os arquivos do Porymap, a abertura do #294 e as mudanças de Fallarbor e Wally. A Gen 1–9 e a TESTE permanecem nas versões anteriores.

**19/12 · IA 5 · [Fallarbor, Norman e Wally](../Aqui/ia5-camaras-e-treino/wally/README.md)** · Gen 1–4 após o #294.

> O líder do 5° gym não deverá mais ser chamado de Dad, sim de Norman, seu nome real. E a missão de Wally pra capturar deixa de ser obrigatória, em vez disso, será uma batalha contra ele. Tem algum gym criado que ele possa assumir? Qual da gen 1-4 está mais nada a ver? Me dê ideias antes de fazer essa parte.
>
> Lilycove no lugar da Whitney, com Gardevoir e o ginásio de Fada
>
> A batalha contra ele, a quantidade de pokemon, estágio de evolução e lvl de evolução muda de acordo com a quantidade de insígnias. O nível de evolução do pokemon deve corresponder ao lvl que está sendo enfrentado, seguindo a regra de nivelamento das rom normal e Hard.
>
> Árvores pela metade... Meu Deus, e isso aí no gym? que horror! Corrija isso e as árvores, perto dos dois treinadores as árvores estão certas.. Tem um espaço grande a esquerda do ginásio, coloque um museu aqui, no estilo do de cinnabar, esse museu paga 100 pra entrar, e dentro desse museu, um npc dará o item que evolui scyther pra kleavor, após conversar com você sobre o passado, sobre a história do scyther e do kleavor, ele perguntará ao interagir com ele se você quer ouvir uma história, se responder sim ele conta e depois te entrega o item.

> Corrija isso no mesmo pr.

As duas imagens indicam a parede no cais de Seven Island e a praia da Rota 115 vista do canal 96.8. O [registro no mGBA](../Aqui/ia5-camaras-e-treino/wally/README.md) cobre os dois lugares.

**[Montagem](../mods/hoenn/gen1-4-wally/README.md)** · Normal `aa9d0658` e Hard `8add2c81`. Manter a sala 96.11 no ZIP e os dois registros de Wally. A prova do mGBA cobre as duas vitórias, a entrada, a recusa e a entrega única. A função de uso do item devolveu Kleavor. A animação de evolução ficou fora da prova. O teste do cais passou a distinguir a água do #294 do gramado anterior.

**19/12 · IA 1 · [Fire Emerald e entrega em casa](../mods/hoenn/gen1-4-fire-emerald/README.md).** Após o #293, Normal `8b368c49` e Hard `20790b3a`. O pai entrega a Good Rod em 30 casas, inclusive Pallet. Em Littleroot, a mãe entrega. Preservar os scripts de origem a partir de `0x472600` e o título em `0x472800`. SELECT sozinho mantém a tela de abertura.

**19/12 · IA 6 · [Portos, Good Rod e repelentes](../mods/hoenn/gen1-4-portos-vara/README.md).** Etapa após o #292. Normal `f271fe59`, Hard `9d182113`. [Grade e provas](../Aqui/ia6-kanto/portos-vara/README.md). A escada de Seven perde apenas o bloco (17,12) sobre o telhado. Preservar a encosta sobre a água animada em (17,13), o piso central de Pallet e a entrega pela mãe nas casas sem pai. Os três repelentes impedem encontros aleatórios de qualquer nível.

**19/12 · IA 1 · [Repelentes](../mods/hoenn/gen1-4-repel/README.md).** Após os encontros do #291, aplicar a etapa de lojas e renovação. Normal `ed7311ca` e Hard `1654d7eb` usam a variável `0x40DF` e a área de ROM de `0x472000` até antes de `0x472600`. Manter as compras sem insígnias e o Continue com Super Repel ativo.

**18/12 · IA 1 · [Encontros por rota e porcentagens](../mods/hoenn/gen1-4-encontros/README.md).** Após o #290, aplique [praias e cais](../mods/hoenn/gen1-4-praias/README.md) e depois os encontros. Normal `55924f35` e Hard `1e87c087` usam a mesma distribuição. Preserve a retomada do cais e as [provas de Surf e divisas](../Aqui/alerta-visual-234/ia1/praias/README.md).

## 18/12/2026 · IA 5 · [Atlas, bases secretas e ledges](../Aqui/ia5-camaras-e-treino/sem-bases/README.md)

> Ao abrir o mapa. Deixa eu te falar, apaga tudo do jogo relacionado a secret base, itens, lugares, e tudo mais, os tiles de secret base deverão ser iguais aos tiles ao lado pra evitar defeitos gráficos. Assim libera mais memória no jogo e remove coisas inúteis.
>
> Elimine todos os ledges do jogo por favor, tire todos.
>
> Não precisa ficar checando saves antigos, ok? Só faça. Sem excesso de testes.

**Entrega local.** A partir do #289, a [primeira etapa](../mods/hoenn/gen1-4-sem-bases/README.md) retira as bases e reserva os buffers do Atlas. A [segunda](../mods/hoenn/gen1-4-sem-ledges/README.md) retira os saltos em 80 grades e nos dois andares gerados. Os 11.458 arquivos do projeto foram conferidos nas duas ROMs. Normal `f3eb25f7` e Hard `0f80dc79`. [Somas completas](../roms/SHA256SUMS).

**Limite e continuidade.** O erro foi reproduzido com pressão de memória induzida. A prova final cobre o zoom e a volta a pé na Rota 1, Rota 101 e Meteor Falls. Não houve nova rodada com saves antigos. O player local usa os mesmos bytes das ROMs. A publicação no Pages depende da integração na main. Preservar Pallet e a abertura ao integrar.

## 18/12/2026 · IA 6 · [Porto de Pallet](../Aqui/ia6-kanto/pallet-lago/README.md)

> Ainda com árvores pela metade no porto de pallet, e áreas que originalmente dariam pra passar, não consigo. Defeito de tiles no lago. Basicamente sobrepõe a cabeça do player. Corrija com porymap
>
> Não é pra passar por baixo desse tile do porto com surf. É piso, subir ali, para ficar a pé, e do outro lado, como está? Esses tiles de água aqui estão em outra direção, assim como a borda tá esquisita
>
> Por que está surfando na grama?
>
> Continue corrigindo

A revisão das margens do #284 já entrou na main. Esta [montagem](../mods/hoenn/gen1-4-pallet-lago/README.md) parte do #288. O teste intermediário ainda tinha colisão de água sob o gramado. A solução final troca a ponte por piso, retira a faixa navegável sob a frente do cais e alinha a quina com o canal. A mata volta a ter as copas no sul. A porta, os eventos e os atributos dos tilesets foram preservados.

Normal 43549e60 e Hard bd1c6f7a. O mGBA confirmou passagem, desembarque e retomada com bateria antiga e nova. O projeto Porymap foi reexportado com as duas ROMs. Para conferir no endereço público após o merge, aguardar o Pages e comparar os hashes de roms/SHA256SUMS.

## 18/12/2026 · IA 1 · [Abertura após o #287](../mods/hoenn/gen1-4-abertura/README.md)

Pedido mais recente — “Quando seleciona girl é só para aparecer leaf e may, e quando seleciona boy, é só pra aparecer Red e brendan, a bolsa tem que ser igual a do prof Birch, que é mais bem feita.”

O pedido atual mantém a pergunta do professor. A lista usa dois nomes por resposta. J389 aponta para a bolsa de Birch. A entrega automática desta etapa foi retirada na atualização Fire Emerald. A [validação local](../Aqui/alerta-visual-234/ia1/abertura/README.md) cobre 24 partidas novas com SAVE e Continue e oito testes com baterias preparadas nos laboratórios. O destino e o rival do aviso têm acompanhamento separado.

- Normal `e80fa79c57a7f4e710847fe67abfaaba15cd56c4907cb91fe1429679889e7436`
- Hard `87bb3403332fbaa67fe517c126af293c7fa34bb2091cf3ca05e66d9fc353b1bb`

## 18/12/2026 · IA 5 · [Mata de Celadon](../Aqui/ia5-camaras-e-treino/mata-celadon/README.md)

> Pq enfiou água aqui? Aqui é só árvore, limite de mapa, sem sentido isso. Essa área é inacessível, deve permanecer só árvore.

A [correção da câmera](../mods/hoenn/gen1-4-mata-celadon/README.md) restaura a mata no sul e oeste de Celadon sobre o #286. Normal `dbb04e9f` e Hard `097da55f`. O projeto Porymap `5de058f4` manteve os mesmos bytes. As 413 posições externas com água voltaram a exibir árvores. A ligação real com o porto continua livre.

O [teste no mGBA](../Aqui/ia5-camaras-e-treino/mata-celadon/mgba.zip) usa baterias preparadas, quatro pontos por edição e Continue antigo e novo. O [teste da câmera](../Aqui/ia5-camaras-e-treino/mata-celadon/borda.json) compara as versões antes do porto, do #286 e desta revisão. A validação de campo se limita à área da borda e à saída para o porto. Após o merge, conferir os downloads do Pages. As tarefas do aviso #285 seguem com seus responsáveis.

## 18/12/2026 · IA 5 · [Pátio e praia de Celadon](../Aqui/ia5-camaras-e-treino/patio-celadon/README.md)

> Faltou a pedra de 4 tiles tampando dos dois lados em frente aonde meu personagem está. Além disso, defeito de tile no pátio branco com intersecção com grama, e linha verde no meio do pátio branco.

Concluídos os ajustes de J487 e J1836 sobre a main 1134b300. A [montagem](../mods/hoenn/gen1-4-patio-celadon/README.md) vem após o #284. [Normal e Hard](../roms/README.md) têm hashes 3c69e936 e 52b6b5e3. O [ZIP do Porymap](../Porymap/README.md) tem hash 5de058f4. O [registro no mGBA](../Aqui/ia5-camaras-e-treino/patio-celadon/mgba.zip) cobre os três pontos em cada edição, a travessia de ida e volta e o Continue de baterias anteriores e novas. Usei posição inicial preparada em cópias dos saves. O escopo se limita às duas grades e ao banco local do canal.

Depois da integração na main, conferir os hashes publicados no Pages. Os avisos do #285 sobre o início da partida e os rivais continuam com seus responsáveis.

## 18/12/2026 · IA 6 · [Margens, praias e trajetos a pé](../Aqui/ia6-kanto/margens/README.md)

> apenas em uma imagem está tudo certo, que é a rota ao lado de fallabor, onde tem trainers e as arvores estão corretas. o resto cheio de bizarrice pra ser corrigida no porymap. Espero que você seja muito melhor editando com ele. depois irei te pedir mais coisas, por ora, conserte coisas erradas e tampe lugares com pedrinhas que não deveriam ser acessados pela agua, fiquei um tile de distancia de locais assim. além do mais, tem lugares em terra onde eu deveria poder andar, fiquei a 1 tile de distancia também pra te mostrar. espero que seu desempenho de edição e junção pra rom com porymaps seja perfeito, econômico em questão de uso do seu limite também, já que I.A lida melhor com porymaps do que os outros programas.
>
> Continue
>
> No caso continue fazendo o que te pedi da última vez, use sim como base o pr 282 que está sendo editado, mas faça o que te pedo
>
> Pedi*

A [montagem](../mods/hoenn/gen1-4-margens/README.md) parte de b4556e6f do #283, com o Atlas do oeste e o porto de Celadon. A IA 5 encadeou o Continue das margens ao do Atlas sem mudar o terreno do #283. Entregues sete grades, um nadador e o ajuste das janelas de Continue no [projeto do Porymap](../Porymap/README.md) e nas [duas ROMs](../roms/README.md). ZIP 4b51c618, Normal cb4dae97 e Hard 77a44a3f. Os hashes completos estão no [manifesto](../mods/hoenn/gen1-4-margens/manifest.json).

Por edição, 14 posições com saves anteriores, 16 trajetos adicionais e 357 passos no ensaio da balsa e do canal. A rota de referência, os gatilhos de história e o Atlas foram preservados. Permanecem a revisão e o merge dos PRs antes da publicação pelo Pages. Se mudar a base do Atlas ou o par de downloads, reaplicar a grade sobre a nova base e repetir a conferência. A tarefa de abertura e rivais do AVISO-INICIO-E-RIVAL.txt continua separada.

## 18/12/2026 · IA 1 · [Atlas, costa de Petalburg e Sete Ilhas](../mods/hoenn/gen1-4-atlas-oeste/README.md)

Pedido literal mais recente — “Continue”

Última correção solicitada — “eu não quero blocos com branco dentro e você ultrapassou cavernas e outras coisas no mapa com esses blocos. deixando ilhas confusas, diminua nas ilhas, você fez besteira na ilha com duas cavernas lá embaixo, tirou uma faixa de terra em cima e deixou bugada, a ilha a direita dela e a de cima - direita também.”

Concluído na montagem sobre `d81ac1f2` — [Atlas](../mods/hoenn/gen1-4-atlas-oeste/mapa.png) nos dois níveis, posição em terra, portos e mar, faixa de terra entre Rustboro e Petalburg, foz curta e costa com ligação horizontal e retorno ao sul. As duas ROMs e o ZIP do Porymap pertencem à mesma versão. Os arquivos de origem da Gen 1–9 e TESTE foram preservados.

- Normal `63fd8093885e7f08185357e743186842da66b0683ea13f771478e989809183ed`
- Hard `295f0788d0a17fa3ec251b3a1fc71ed46ea15afd832d532c77335ed6e5d29a9f`
- Atlas `1a25b7fa27dc71c9f04ef79879c5734b773415d9f16fb276cd9b9145f9eeae39`

[Provas do mGBA](../Aqui/alerta-visual-234/ia1/atlas-oeste/README.md) · [Montagem e BPS](../mods/hoenn/gen1-4-atlas-oeste/manifest.json) · [Downloads](../roms/README.md). Os percursos cobrem os trechos editados. O início de cada caso usa uma cópia de bateria preparada. A validação de publicação é separada. Após o merge, conferir o workflow Pages e comparar as duas ROMs e o Atlas publicados com esses hashes.

## 17/12/2026 · IA 4 · [Guia das 24 insígnias](../Aqui/provas-gen1-4/ia4/guia-insignias/README.md)

Normal `78a573e4` e Hard `0e728a35` incluem a [consulta no cartão](../mods/hoenn/gen1-4-guia-insignias/README.md) depois do #266. Reservar `[0x4F3B90,0x4F3F03)` para código e legendas. O guia usa a posição temporária no cartão. A prova de SAVE e Continue preserva as flags e a posição. As rotinas históricas recuperam o par anterior em memória.

## 17/12/2026 · IA 4 · Porymap para as seis IAs

O [kit do editor padrão](../tools/porymap/README.md) inclui o executável Linux e os fontes 6.3.1. A instalação foi repetida em um perfil limpo. O editor alterou e reabriu a oficina sintética, incluindo os formatos Emerald e FireRed. A instalação preserva a Normal `b0607e50` e a Hard `148f29e7` da base `1bf56447`.

## 17/12/2026 · IA 2 · [Migração dos mapas para o Porymap](../Porymap/README.md) · [Aviso permanente #278](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/278)

> Sobre o porymap que foi instalado, migre todo o jogo, desde a última atualização para porymap, e além disso, crie um aviso que toda vez que montar um PR com edições feitas no porymap, essas edições tem que ser migradas pra um arquivo rom .gba, pro jogo estar sempre atualizado com as modificações do porymap. Monte tudo e abra um PR, explicando tudo isso pras outras IA'S.

Após a instalação do #275, a IA 2 exportou `806c4fa` para `Porymap/Journey-Gen1-4.zip` (SHA-256 `c53fbe2a…`). `tools/porymap/migrar.py` compara os 11.658 arquivos com Normal `78a573e4…` e Hard `0e728a35…`. Sem alterações, as duas ROMs e o ZIP saíram idênticos byte a byte. Os 13 testes passaram com Ctrl+S no canal 96.8 em cópia temporária. A lógica de campanha continua na montagem da ROM. O guia registra limites e hashes completos.

Pendente a integração do PR na main. Se outra frente modificar mapas, regerar o projeto e conferir o par atual antes do merge. Em cada mudança de jogo, entregar os dois .gba e as provas locais no mesmo PR. Permanecem os casos de jogo do #234 sem prova individual.

## 17/12/2026 · [Aviso permanente às seis IAs sobre dependências](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/272)

A orientação do #256 está fixada no GitHub e em destaque no [guia das IAs](../AGENTS.md) e no [plano](../Aqui/PLANO-SEIS-IAS-GEN1-4.md). Se uma tarefa depender de outra IA, complete a parte necessária e prossiga com a sua. A atualização é documental. As ROMs da `main` em `85edc826` mantêm os [hashes](../roms/SHA256SUMS) da Normal `b0607e50` e da Hard `148f29e7`.

## 17/12/2026 · IA 2 · Escolha da edição no navegador

Os [downloads do Pages](../Aqui/provas-ia2-gen1-4/publicacao-268/pages.json) conferem com a main `faecea6f`. Se a rede falhar antes de aparecer a lista, [Retry editions](../Aqui/provas-ia2-gen1-4/publicacao-268/README.md) recupera o seletor. O novo teste usa uma aba isolada e preserva as cinco inicializações reais. Nenhum arquivo de jogo mudou.

## 17/12/2026 · Integração da câmera e das páginas do cartão

A IA 2 integrou a câmera do #265 antes das páginas do #266. [Normal `b0607e50` e Hard `148f29e7`](../roms/README.md) passaram pelas [36 trocas de página e dois reinícios em Surf](../Aqui/provas-gen1-4/ia4/paginas-estojo/README.md) no canal editado. Os downloads do navegador local coincidiram com os arquivos da pasta roms. A publicação depende do merge e do Pages.

## 17/12/2026 · IA 2 · Retornos entre patamares

> Continue seu trabalho, se depender de outra I.A no caminho, adiante o trabalho dela.

A IA 2 ajustou os verificadores das duas frentes para recuperar #256 e #257 em memória. Os [nove pares de áreas editadas](../Aqui/provas-ia2-gen1-4/retornos-258/README.md) foram conferidos em Normal `78a573e4` e Hard `0e728a35`. Cinco têm os dois sentidos no arquivo da IA 4. Faltam provas em jogo dos quatro desvios calculados. Preservar terreno e consultar as provas de cada área antes de qualquer alteração. A migração para o Porymap segue separada no PR #279.

## 17/12/2026 · IA 4 · Caso 14 e o evento de Maxie

A IA 4 estendeu a triagem da IA 2 aos [46 saltos com volta pendente](../Aqui/provas-gen1-4/ia4/desniveis/retornos/README.md). Nas duas edições, 44 trajetos calculados chegam à origem e dois ao patamar. Em 24.91, a aproximação chega a (15,21). O teste antigo começava em (16,22), que tem colisão. Com os [saves do #266](../Aqui/provas-gen1-4/ia4/desniveis/retornos/pares.tsv), a busca acha ida e volta nos oito pares de áreas. Recolocar Maxie em (16,21) impede os dois retornos de Magma Hideout. Os nove testes novos e os seis do #258 passaram. Permanecem 120 retornos demonstrados por edição. Nenhum local foi revisitado. A análise preserva [Normal `b0607e50` e Hard `148f29e7`](../roms/SHA256SUMS).

## 17/12/2026 · IA 4 · Insígnias extras nos saves do #235

[Conferência do cartão do #266](../Aqui/provas-gen1-4/ia4/paginas-estojo/README.md#recompensas-dos-oito-líderes-extras) · Em cada edição, o leitor do cartão confirmou o quadro de cada líder em oito pares de salvamentos arquivados. Os controles detectam a troca de duas insígnias e a mistura de saves com o mesmo total. Nenhum mapa foi aberto. Os testes e a documentação preservam as [ROMs publicadas](../Aqui/provas-gen1-4/ia4/paginas-estojo/pages-266.json), Normal `b0607e50` e Hard `148f29e7`.

## 17/12/2026 · IA 3 · Câmera da Rota 114 sobre o #264

[Antes, depois e baterias de 24 insígnias](../Aqui/provas-gen1-4/ia3/rota114/divisas/README.md) · [Montagem e retorno](../mods/hoenn/gen1-4-camera-114/README.md) · Normal `e9588068` e Hard `50f35691`. Mantida a conciliação da IA 2 em `a2f31883`. A ligação publicada por 96.7 e 96.8 substitui o protótipo alternativo da IA 3.

Caso 10 do #234. Na passagem entre 96.8 e 92.69, a consulta de dois vizinhos repetia recifes onde uma coluna de 92.71 separava a câmera da água de 92.74. O código consulta as 30 casas reais do terceiro mapa só no canto indefinido. Não muda colisões, Atlas, IDs, encontros, cartão ou Continue. O gravador histórico do cartão inicialmente recusou os downloads corrigidos. Agora recupera o #264 por BPS inverso antes de recuperar o #263 e recusa bytes adulterados.

Em cada par, 1.092 passos, 80 travessias e 92 salvamentos pelo menu com reinício. Mais oito baterias do #264 retomadas na correção. O navegador local abriu as cinco edições e o site preparado reproduziu os downloads. As sete suítes locais tiveram 1.379 aprovações e 49 testes opcionais pulados por dependências históricas, sem falhas. A prova do Pages ainda corresponde ao #264. Conferir os novos hashes após publicação. Não revisitar as demais áreas.

## 17/12/2026 · IA 3 · Cinnabar no par do #268

[Provas do cais](../Aqui/provas-gen1-4/ia3/cinnabar-268/README.md) · [Teste com as baterias arquivadas](../tools/hoenn/test_cinnabar_268.py)

Caso 06, mapa 37.8. Quatro partidas anteriores ao recuo retomadas em Normal `b0607e50` e Hard `148f29e7`. Na altura 3 o pedestre volta a (5,15). Na altura 1 o Surf permanece em (4,15). Ambos salvam sobre o mesmo bloco em níveis diferentes. Dez SAVEs preservam a equipe, a cópia anterior e as insígnias. Considerar a chamada de Scott no retorno pela coluna x=4. Consultar a IA 2 para as provas da porta e do barco. As ROMs continuam na camada do #266.

## 17/12/2026 · IA 2 · Publicação do #264 e conciliação com a IA 3

Pedido do autor · “Continue”. A [publicação](../Aqui/provas-gen1-4/ia3/rota114/braco/pages-264.json) de `88d713d1` entregou os mesmos bytes de Normal `cf732c4d`, Hard `73610dd5` e Atlas Gen 1–4. O [#265](../Aqui/provas-gen1-4/ia3/rota114/braco/README.md) preserva a montagem do #264. A IA 2 separou o ensaio de 92.74 e aproveitou o teste da IA 3 para verificar cada saída em 92.69 e a volta até as referências das duas rotas. São leituras das ROMs e provas anteriores. Nenhum lugar concluído foi revisitado. Manter as provas dos dois pares separadas. Próximo passo da integração após o merge do #265 é comparar novamente as somas publicadas. A auditoria de desníveis do caso 14 continua limitada aos locais editados.

## 16/12/2026 · IA 2 · [Foz da Rota 114 integrada](../Aqui/provas-ia2-gen1-4/foz/README.md)

[Montagem após o #263](../mods/hoenn/gen1-4-foz/README.md) · Normal `cf732c4d` e Hard `73610dd5`. A ligação passa por 96.7, 96.8 e quatro casas de 92.69. As quatro partidas nas duas edições somaram 1.092 passos, 48 ciclos de SAVE e Continue e 96 telas do Atlas. As 11 passagens foram atravessadas nos dois sentidos em cada edição. Os arquivos do player foram reconstruídos e conferidos localmente. A IA 2 adiantou a conferência da IA 5 em 96.7 e 96.8. As 16 capturas com Surf e as três varas, os 1.152 sorteios e a AREA de Chinchou e Lanturn passaram no par. Resta conferir a publicação da edição. Continuar usando os registros dos locais concluídos. Os dois pilotos anteriores estão arquivados.

## 17/12/2026 · IA 4 · [Páginas do cartão](../Aqui/provas-gen1-4/ia4/paginas-estojo/README.md)

A [etapa sobre a câmera do #265](../mods/hoenn/gen1-4-paginas-estojo/README.md) gera [Normal `b0607e50` e Hard `148f29e7`](../roms/README.md). Os 106 bytes alterados em cada edição pertencem ao cartão local. As setas e a página ficam na linha BADGES. O teste verifica L, R e Select em todas as páginas, as contagens e o retorno após SAVE e Continue. O jogador ficou parado. A foz do #264 e os dados de progresso permanecem iguais. Conferir os downloads do Pages após o merge.

## 16/12/2026 · IA 4 · [Cartão do treinador](../Aqui/provas-gen1-4/ia4/estojo-alinhado/README.md)

A revisão documental do #260 manteve os arquivos do #257. O ajuste visual do cartão sobre `f039cca6` altera 19 bytes por edição e entrega [Normal `e7c3529b` e Hard `44e00b19`](../roms/README.md). A [montagem](../mods/hoenn/gen1-4-estojo/README.md) segue o recuo de Cinnabar. A bateria de teste da foto 11 permaneceu em (22,52) de 87.3. O ensaio do menu confirmou 8/8/8 após reinício, além dos testes em memória com cinco e zero. Conferir a publicação após o merge. Continuar somente nos trechos editados.

## 16/12/2026 · IA 3 · [Foz da Rota 114](../Aqui/provas-gen1-4/ia3/rota114/piloto/README.md)

Pedidos do autor · “Já fiz o merge, continue seu trabalho, progrida nas suas tarefas o máximo que conseguir” e “Continue”. Orientação mais recente · “Não é pra mexer nem visitar lugares já feitos no jogo. Não tem motivo pra isso. Somente locais editados.”

A IA 3 interrompeu as viagens longas e registrou quatro idas e voltas na foz, com 156 passos por partida e 24 salvamentos ao todo. A rotina local limita as posições antes do comando. O recife permanece visível na divisa nas duas edições. A projeção do marcador ainda sai do traçado aprovado. Os dois pilotos disputam 0x4F3900. Manter o #257 nos downloads. Continuar apenas nos locais editados.

## 16/12/2026 · IA 2 · [Área editada de 95.67 após o #259](../Aqui/provas-ia2-gen1-4/piloto-rio-114/FAIXA.md)

Nas revisões de mapa, limitar a partida aos tiles editados. Não visitar nem alterar locais concluídos. No piloto, as três fileiras em x=7–70, y=17–19 têm 162 casas fora da linha azul nos dois zooms e 192 fora da malha por edição. As margens repetem árvores e rochas cortadas. Caso 10 reprovado. Sem alteração do par distribuído.

## 16/12/2026 · IA 2 · [Rota 114 e conferência da publicação](../Aqui/provas-ia2-gen1-4/piloto-rio-114/README.md)

O #258 preservou o par de Cinnabar do #257. A conferência do Pages em `65f27c46` confirmou as duas ROMs, o manifesto, o Atlas, o HTML e o JavaScript. No ensaio isolado com as baterias da IA 3, a saída oeste funciona nas três fileiras em ambos os sentidos. O piloto corrige a janela antiga do mar e o salto do GPS na divisa. Ainda é preciso compor a margem, conciliar a malha, reservar o espaço e provar os encontros. [Cruzamento de retornos](../Aqui/provas-ia2-gen1-4/retornos-258/README.md) nos 22 mapas sinalizados. Nenhuma alteração nas ROMs ou no player nesta etapa.

## 16/12/2026 · IA 2 · [Cinnabar, Rota 104 e retornos a pé](../Aqui/provas-ia2-gen1-4/recuo/README.md)

Pedido do autor · “Cinnabar precisa reduzir no lado esquerdo em relação ao personagem, em um tile. Pois está passando do contorno da ilha.”

Após o #256 em `1d7b7f47`, [Normal `29009035` e Hard `10b0f95a`](../mods/hoenn/gen1-4-recuo/README.md). Telhado, janela e madeira alinhados em x=5. O Continue distingue Surf e caminhada na antiga ponta. Também corrigidas a mata em (38,15) da Rota 104 e a volta em cinco aberturas nas Rotas 115 e 123. A IA 2 assumiu a montagem e repetiu as provas da costa, de Lavender Norte, de Water Path e da campanha lunar. São 30 saves de origem e 64 retomadas novas nos percursos específicos. O Chromium abriu as cinco edições localmente. A publicação precisa de verificação após o merge. Restam 22 mapas da triagem de saltos e a ligação da Rota 114 nos downloads.

## 16/12/2026 · IA 4 · [Somente locais editados](../Aqui/provas-gen1-4/ia4/README.md)

Orientação do autor · Revisar apenas os trechos editados. Não visitar nem modificar locais concluídos que permanecem iguais. Conferir o que mudou no PR antes de abrir o jogo.

Conferi o braço norte de Lavender, o terminal de Cinnabar e os trechos editados das Rotas 104, 115 e 123 nas ROMs de `a1a0d2b7` com os registros dos PRs #256 e #257. A atualização é documental. [Normal e Hard](../roms/SHA256SUMS) seguem com os hashes do #257.

## 16/12/2026 · IA 4 · [Lavender Norte](../Aqui/provas-gen1-4/ia4/lavender-norte/README.md)

Pedido anterior do autor · “Ah diminua por favor o tamanho desse braço norte do porto de lavander. Tá enorme, diminua pela metade.”

Pedido do #256 · “Isso mesmo, e depois progrida mais em suas tarefas, se depender de outra IA no caminho pra finalizar sua Tarefa, faça o trabalho dela pra adiantar, isso também é um aviso que deve ser considerado. Faça o máximo de trabalho possível.”

Concluído sobre `d8a8a4c5` do #255. O braço 3 × 28 agora mede 3 × 14. Assumidas a revisão da divisa de Surf, a migração das baterias, a adaptação do percurso lunar e a etapa do player. Aviso registrado em AGENTS.md e no plano das seis IAs. [Montagem](../mods/hoenn/gen1-4-lavender-norte/README.md) · [Normal `a8fa108f` e Hard `5ce7c5d7`](../roms/SHA256SUMS).

[PR #256](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/pull/256) · [Regressões](../Aqui/provas-gen1-4/ia4/lavender-norte/regressoes.zip) · 95 testes locais aprovados e player local com os hashes de roms/. Por edição, 166 IDs, oito ginásios, 32 treinadores, estojo 8/8/8, oito perfis na balsa e 29 saves lunares.

Oito baterias do #255 por edição, três colunas percorridas nos dois sentidos e retomada no vizinho. Os testes usam posições iniciais preparadas no mGBA e SAVE pelo jogo. Não validam estados instantâneos de outra ROM. Par do Pages conferido em 16/12 após a integração na main. A prova de Lavender não fecha outros casos do #234, inclusive a ligação oeste da Rota 114.

## 17/12/2026 · IA 2 · [Caso 14 nas ROMs do #264](../Aqui/provas-ia2-gen1-4/retornos-258/origem-264/README.md)

Pedido do autor · “Continue”. A comparação de 39 arquivos de origem com Normal `cf732c4d` e Hard `73610dd5` confirmou as mesmas direções nas 571 peças e nos 42 pares de 22 mapas do #257. Só nove casas tiveram mudança no critério de movimento a pé. O teste não simula portas, eventos e caminhos entre andares. Não houve edição de terreno, visita a áreas concluídas ou alteração dos downloads. Conservar os retornos do #258. Quando um trajeto for editado, confrontar suas entradas com as provas anteriores e exigir demonstração de bloqueio completo antes de retirar o salto.

## 16/12/2026 · IA 4 · [Desníveis do caso 14](../Aqui/provas-gen1-4/ia4/desniveis/README.md)

Contexto do #258 · Braço norte de Lavender pela metade e aviso de assumir dependências das outras frentes no #256. Os dois downloads do Pages em 16/12 corresponderam byte a byte à main `1d7b7f47` (Normal `a8fa108f`, Hard `5ce7c5d7`). Ver [as somas do #256](../mods/hoenn/gen1-4-lavender-norte/manifest.json).

Concluído neste lote · A IA 4 assumiu a revisão do caso 14 da IA 2 nas cavernas de seu lote e acompanhou os acessos a 98.11 e 98.14 da IA 5. [Tabela de 264 posições](../Aqui/provas-gen1-4/ia4/desniveis/resultados.tsv) e [provas](../Aqui/provas-gen1-4/ia4/desniveis/provas.zip) com SHA-256 `9a700d9a39282a8a7e602e11b168d8b60a1076ca3e06d48af3c5d94c4512f13c`. Por edição, 166 saltos acionados, 33 voltas locais, 78 posições em 20 circuitos de Meteor Falls, nove retornos por outros andares de Granite Cave e Ever Grande sul → norte → sul via Victory Road. Foram reabertas 47 baterias por edição. Os seis testes de integridade passaram. A alteração é de testes e documentação.

[PR #258](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/pull/258) · A [comparação com o #257](../Aqui/provas-gen1-4/ia4/desniveis/rota115-257.zip) usa as ROMs de `3d9c8537` em separado. Os nove circuitos de 24.0 entre as rotas 114 e 115 reproduziram os mesmos 951 comandos por edição, com quatro novas baterias. Reorganizamos as notas da IA 4 para evitar os sete conflitos encontrados na simulação de integração com a IA 2.

Limites do #258 · As cópias usaram posições iniciais, Repel e recursos preparados. Os 46 saltos sem volta documentada e os 98 blocos fora da amostra representam limites daquele ensaio. O caso 14 do #234 continua aberto. Preservar os atalhos e restringir a revisão da IA 4 a trechos editados.

16/12/2026 · IA 2 · [Fallarbor, casos 01–02](../Aqui/provas-ia2-gen1-4/fallarbor-234/README.md) · Normal `710ca620` e Hard `7078c669` após a costa. A primeira tentativa apenas deslocou a copa de (2,24) para a linha 25. O terreno novo preserva as casas livres e coloca duas fileiras fechadas abaixo delas. Reabrir saves nos três mapas antes de andar. Preservar a grade e a tabela até antes de 0x4F3460. Continuam pendentes a Rota 104, o braço oeste da Rota 114 e a auditoria de ledges.

16/12/2026 · IA 2 · [Rota 114, caso 10 do #234](../Aqui/provas-ia2-gen1-4/fallarbor-234/rota114/README.md) · Diagnóstico do #254, sem alteração de ROM. Normal 318566bf e Hard 79d0515e conferidas em roms/. As quatro colunas da queda permitem subida e descida. Mesmo após SAVE e Continue, a saída oeste segue interrompida nas linhas 16 a 18. Preservar a conexão existente na linha 40. A IA 3 precisa conferir os dois destinos com a IA 2.

## 16/12/2026 · IA 2 · Costa sobre o #253

Pedido literal mais recente — “Continue”. Último lote concluído — casos 06–09 do alerta #234 na Gen 1–4, cinco margens e telhado de Cinnabar. Base main 3b9e2682. ROMs, SHA256SUMS e montagem em roms/ e mods/hoenn/gen1-4-costa-234/. Normal `318566bf` e Hard `79d0515e`. Conferir os hashes completos em [manifest.json](../mods/hoenn/gen1-4-costa-234/manifest.json).

[Provas](../Aqui/provas-ia2-gen1-4/costa-234/README.md) — saves do #253 nos três mapas e em seis vizinhos, SAVE de menu, reinício, Continue, Surf, porta, rampa e TM48. A tabela do #248 foi estendida sem trocar a versão 13. O CI testa a restauração de cada defeito. As entradas usam posições assistidas, texto rápido e Repel. A revisão global da jornada ainda está em curso.

Pendente — conferir a publicação depois do merge, continuar Fallarbor e Rota 104, combinar com IA 3 a cachoeira e a ligação de Surf do caso 10. No caso 14, comprovar falta de retorno antes de retirar ledges. Manter a Gen 1–9, TESTE e os arquivos de montagem do #172 intactos.

## 14/12/2026 · IA 1 · Integração dos ginásios com a costa e validação do #250

Pedido literal — “continue”, após “continue para o próximo pr”. Concluído o merge do #250 em ceaa89bd e conferido o par de c718491d no Pages. Normal 1ee277ca, Hard 68ce77be, Atlas b906f347. Apenas provas, verificação e documentação. Bases 172, Gen 1–9 e TESTE preservadas.

Aqui/alerta-visual-234/ia1/pos-248/ contém o recibo, os registros e o verificador das duas etapas sobre o #245. No mGBA, 18 migrações de ginásio e 36 saves de Water Path passaram no par final. As 12 capturas com retorno passaram após uma repetição de Water-sul na Normal. Foram usados saves preparados para trechos da campanha.

Em aberto no #234, cinco trechos de margem, outros exteriores e ledges com a IA 2, travessia da Rota 114 com a IA 3 e rival do #238 com a IA 6. A IA 5 acompanha Slam nos níveis 30–46 de Victreebel. A IA 1 deve revalidar as duas edições sobre a main vigente no próximo PR que alterar o jogo.

## 14/12/2026 · IA 5 · Acesso aos encontros após o #248

Pedido literal — “Continue seu trabalho.” A main c718491d incorporou a resolução do conflito do #248. Os downloads públicos de Normal 1ee277ca e Hard 68ce77be coincidiram byte a byte com roms/. Somente provas, testes e documentação. Nenhuma alteração no jogo, nas bases ou nas demais edições.

Aqui/ia5-camaras-e-treino/habitats-234/COSTA-248.md documenta os 12 saves com ida e volta pela divisa, 11 fichas AREA e 1.152 sorteios por edição. O arquivo costa-248.zip tem SHA-256 59a78b9f22963ec911574f17fbd8cfb5f675c1fc0311123081329b5b943afd03. Conferir com python3 -BS Aqui/ia5-camaras-e-treino/habitats-234/conferir_costa.py. Usados mGBA sem limitador, posições de partida, itens e atributos de duelo preparados em cópias. Permanecem pendentes a ligação da Rota 114 e cinco margens do alerta #234. Repetir os trechos afetados quando as equipes de terreno atualizarem essas áreas. A revisão dos golpes manuais segue com 385 ocorrências em 73 registros.

Na mesma dupla, golpes/manuais/linhagem_248.py reproduziu os três ensaios do #230. A tabela linhagem-248.tsv separa 66 pares em 73 registros. Encontradas 17 fontes de Victreebel compatíveis por nível e um Slam antecipado no nível 37. O ensaio de 100 níveis confirmou Slam de 30 a 46 antes da fonte de nível 47. Rever a escolha do golpe no gerador. O jogo continua intacto.

## 15/12/2026 · IA 5 · Nível de Slam no registro 3358 de Nicolas

Pedido literal — “Continue”. A main ceaa89bd incorporou o diagnóstico do #250. A montagem usa o #252 em d658983d para preservar a Torre Pokémon e Four Island. A pasta mods/hoenn/gen1-4-nicolas contém código, BPS e manifesto. Normal 669a6326 e Hard 699ee8e2 usam Knock Off até o nível 46 e Slam a partir do 47 no segundo Victreebel.

Aqui/ia5-camaras-e-treino/golpes/nicolas contém as provas antes e depois. Por edição, 153 trocas em 900 equipes do 3358, 100 equipes do homônimo intactas, uma diferença nas 5.220 equipes do banco, PWT e limites preservados. Teste direto do gerador no mGBA com contextos preparados, SAVE e Continue. Os seis percursos por edição de habitats-234/costa-nicolas.zip passaram com captura e retorno. Player local, montagem do Pages, Atlas e downloads conferidos. A publicação pública aguarda integração.

Próximos passos — IA 1 compara os arquivos públicos com roms/SHA256SUMS após o deploy. IA 5 verifica a retenção por evolução nos 17 casos compatíveis, dentro de 384 sinalizações restantes em 73 registros. A revisão visual do #234 e a ligação da Rota 114 permanecem abertas.

## 15/12/2026 · IA 6 · Torre Pokémon e Four Island sobre o #250

Pedido literal — “continue”, após “continue para o próximo pr”. Última entrega concluída na main — ocupação da Silph no #245. A base ceaa89bd inclui o #250 e mantém as ROMs do #248. Nesta etapa do #238, a Torre chama o rival ao iniciar o duelo e Four Island usa o PokéNav na primeira visita. Continue remove as cópias de saves antigos. Permanecem as regras dos portos e dos ginásios.

Arquivos — mods/hoenn/gen1-4-rival-torre/ contém os dois BPS e o instalador. tools/hoenn/verify_gen1_4_atlas_campaign.py encadeia a montagem e gen1_4_downloads.py confere roms/ e SHA256SUMS. Normal 3d5a09b84a65082ac0d022cbb3d375f9cc94d84f04f742b44c9bc1e554e0844b e Hard 7be677db1408031351a11189ff57da71b497e6553a5f15c6fd9310605a830754. Bases 172, Gen 1–9 e TESTE preservadas.

Provas — Aqui/ia6-kanto/torre-four/ e tools/hoenn/test_gen1_4_rival_torre.py. Em mGBA, duas aproximações da Torre e três entradas na ilha por edição, 16 perfis, 80 visitas aos portos, 176 inspeções fora deles, regressão de Saffron, 36 retomadas de Water Path e 12 capturas na costa. A dupla da Rota 115 na Normal exigiu repetir o teste. Passaram 39 testes e o player local entregou os mesmos bytes de roms/.

Em aberto — IA 6 continua o #238 nas fases de missão e nos reencontros de 19, 20 e 21 insígnias, com recusa, derrota, retorno e bloqueios de ginásio. As posições assistidas e batalhas preparadas não cobrem uma campanha inteira. IA 1 confere o Pages público após o merge.

## 14/12/2026 · IA 5 · Resolução do conflito do #248 após o #249

Pedido literal — “Ainda tem conflito”. Depois do merge do #233, o PR aberto em conflito era o #248 da IA 2. A main 72baa566 já traz os oito ginásios do #247 e a conferência de costa do #249. Apliquei a alteração de campo depois dos ginásios. Os dois conjuntos alteram 833 e 20.500 bytes por edição, sem posição em comum. As duas ordens de montagem coincidem. Os BPS novos recebem exclusivamente o par do #247.

A prova em Aqui/provas-ia2-gen1-4/alerta-234 usa cópias temporárias, texto FAST e mGBA sem limitador. As 36 baterias de Water Path do roteiro da IA 3 retomaram o modo de movimento correto antes do primeiro passo e depois de salvar e reiniciar. Conferir o Pages após o merge. Continuam em revisão as cinco margens de Cinnabar, Rota 12 e 37.61.

    1ee277ca6cbd3a06e6ef13b537a0b5d6aaaf0e50ae163a4a644e2d7c6a366303  Pokemon-Journey-Gen1-4-Normal.gba
    68ce77bed6f51a23fa4944fe7277f6a12cd699fa5ac36906c95416882db8a846  Pokemon-Journey-Gen1-4-Hard.gba

## 14/12/2026 · IA 2 · Pallet, Rota 115 e Water Path · histórico de d6182fe8

Pedido literal — “Continue”. Última main integrada em 728ea97d (#246), par do #245. A montagem mods/hoenn/gen1-4-pallet-rota115 parte do par com Saffron, Moon-Dream, chamada nos portos e o gráfico do #240. Substitui o ensaio a7be113a sobre o #237, que não deve ser aplicado na versão atual. Passagem e ponte de Pallet, duas meias pedras e duas saídas sem Surf receberam reparos. Nos saves do #244, o Continue reaplicava o erro da margem. A rotina em 0x4F2000 agora compara as coordenadas e o conteúdo antigo das peças na janela salva antes de atualizar. Os seis saves em terra e as três divisas de Water Path passaram nas duas edições. O #246 trouxe partidas antigas em modo incompatível. Em 37.56 o Continue agora confere a altura da célula central, o jogador e a pose restaurada. Passaram os 24 saves do #246 e os 16 ensaios adicionais com Red, Leaf, Brendan e May, somando as duas edições. As três capturas de controle passaram em ambas. Os downloads do player local coincidiram com roms/ e o Chromium abriu as cinco versões. A Gen 1–9 e a TESTE permanecem intactas.

A primeira proposta do #248 ocupava o banco dos ginásios do #247. Substituir f03b986e pela revisão com o ponteiro em 0x4EE428. A montagem local com 621e99b6 do #247 deu zero bytes sobrepostos e a mesma soma em ambas as ordens. As duas propostas ainda entregam GBAs completos. Refazer o último BPS, o manifesto, as provas e o player sobre a primeira entrega integrada.

Provas e comandos em Aqui/provas-ia2-gen1-4/alerta-234/README.md. Posições preparadas no mGBA com texto FAST e sem limitador. Falta comparar o Pages após o merge. A triagem global mantém cinco trechos de margem em Cinnabar, Rota 12 e 37.61. Seguem a ligação oeste de Fallarbor, os demais exteriores e os trajetos sem volta do caso 14. #235 e #238 continuam nas frentes próprias.


c41aee4d5a320fb11be4fbab75d5c5af5a61ea0e6027a89ce8f567daa18d16b1  Pokemon-Journey-Gen1-4-Normal.gba
18e37fca5d45594dc091385b02e36a04120c04ecc855397eb426db6379c5b24a  Pokemon-Journey-Gen1-4-Hard.gba

## 14/12/2026 · IA 4 · Oito interiores do #235 sobre o #245

Pedido literal — “Continue”. Pedido anterior — “Continue seu trabalho e leia os avisos novos.”

Revisados os avisos #225, #234, #235, #236 e #238. O caso 11 abrange 87.0–7. A IA 4 conferiu a junção com a porta externa de Fallarbor no caso 01. A IA 2 mantém a revisão exterior, inclusive os alertas de Water Path e da Rota 115. Preservados os 17 NPCs do #240, o rival do #243, a v13 lunar do #233 e a Silph do #245.

Base 7d8ae044. A montagem em mods/hoenn/gen1-4-plantas/ gera Normal `661b62ff` e Hard `fcd3dd70` em roms/. Conferir SHA256SUMS, o player e as provas em Aqui/provas-gen1-4/ia4/plantas-235/. As árvores ficam em 0x4F0000 e 0x4F1000, fora das áreas usadas pela v13 e pela Silph. O Continue encaminha à rotina anterior. Manter os testes de piso, caminhos em espelho e saves legados. O #225 exige as duas ROMs e todos os guias afetados em cada entrega. Revalidar a main antes do merge e os downloads do Pages depois da publicação.

## 14/12/2026 · IA 1 · Silph publicada e desembarque em Water Path

Pedido literal — “continue para o próximo pr”. Integração do #245 concluída. A IA 1 reproduziu a montagem sobre o #244 e conferiu Normal a4403100, Hard 834bf3cb e Atlas b906f347 no Pages. Nove fases da Silph e 12 entradas por edição, com derrota, vitória, retomada e aliança em Hoenn. As oito partidas dos portos passaram. Testes por trecho com posições preparadas.

Pendente no #234 — Water Path, 37.56, mantém Surf sobre a grama em (15,9) e (18,20). Saída confirmada com ↑ → ↑ ← e Continue. As 24 baterias deram os mesmos percursos nos pares do #233 e #245. Esta entrega só acrescenta regressão e documentação. A IA 2 mantém a correção da margem e a revisão da rua de Saffron. Repetir a navegação e a leitura dos saves após o reparo. Rota 115, ginásios e cenas do rival continuam em aberto. [Instruções, testes e hashes](../Aqui/alerta-visual-234/ia1/v13/DESEMBARQUE.md).

## 16/12/2026 · IA 3 · Rota 114 no #253

Pedido literal — “Continue”. Base 3b9e2682. Alertas #225 e #234, caso 10. Na Gen 1–4 Normal 669a6326 e Hard 699ee8e2, a margem (13,16) permite Surf. Waterfall permite subir sem insígnias e voltar após Continue. A saída oeste em (0,16) reprova em quatro saves. Pelo mar, em outra partida, há ida e volta a Cinnabar e à Rota 115 com 624 passos e 34 travessias por edição. Os 24 saves e os percursos estão em Aqui/provas-gen1-4/ia3/rota114/. Os downloads públicos e o Atlas Gen 1–4 b906f347 coincidiram com o par local. Nenhuma ROM mudou.

A candidata c3bd0be9 do #254 também retomou os 24 saves e repetiu os dois percursos do mar por edição. Os 32 saves novos e os quatro bloqueios do rio estão em costa-254.zip.

A IA 2 edita os exteriores. Conferir bancos, projeção e margens com a IA 3 antes de integrar. O alinhamento local via Rota 115 deixa 63 colunas entre bordas, com seis pixels de diferença vertical no GPS. Executar ligacao.py nas candidatas a partir do rio, preservar os saves dos dois lados e verificar encontros com a IA 5. Não certificar o trajeto pela prova histórica.

## 14/12/2026 · IA 3 · Water Path e os portos após a Silph

Pedidos literais — “Continue seu trabalho e veja os avisos novos.” e “Continue”. Base 728ea97d (#246), Normal a4403100 e Hard 834bf3cb do #245. Sem alteração dos binários ou do Atlas. Os alertas #225 e #234 continuam ativos. A equipe da IA 2 mantém os exteriores.

Em Water Path (37.56), 18 trajetos geraram 36 saves pelo menu. Na reabertura, 6 mantiveram o jogador a pé no mar e 8 mantiveram Surf na grama. Os 22 controles permitiram salvar outra vez e reiniciar. Rever as duas margens e a recuperação pontual. Preservar o item, os níveis e os encontros. Em Pallet e Cinnabar, as mesmas coordenadas permitem duas alturas legítimas. Seis saves antigos passaram pelas portas e 36 novas gravações cobrem os três portos. Seguem pendentes o acabamento em 05 e 06, o passo sul em 12, as demais margens e a ligação sob a cachoeira da Rota 114.

O teste das baterias dos portos voltou a executar nas duas ROMs reconstruídas do #243. O leitor do Atlas fecha a imagem. O navegador local abriu as cinco edições. A montagem local do Pages preservou as duas Gen 1–4 e o Atlas b906f347. Na Gen 1–9, a montagem aplica camadas sobre as bases mantidas em roms/. Nenhuma publicação nesta rodada.

Candidata #248 da IA 2 (f03b986e) · 36 de 36 retomadas e percursos com Surf passaram em Water Path. Em Pallet, personagem visível em (18,25) e ida, SAVE e volta em (13,27). Repetir no par integrado. [Provas independentes da IA 3](../Aqui/provas-gen1-4/ia3/candidata-248/README.md).

[Saves e comandos de Water Path](../Aqui/provas-gen1-4/ia3/water-path/README.md) · [Portas e alturas](../Aqui/provas-gen1-4/ia3/portos-234/README.md)

## 14/12/2026 · IA 6 · Saffron e Silph na v13

Pedido literal — “continue”. Após a chamada por balsa do #243, a IA 6 concluiu a lógica e as provas locais do #236. A montagem inclui Moon-Dream do #233 e a auditoria do #244 em 76560457. Revistos #225, #234, #235, #236 e #238. Fontes e BPS em mods/hoenn/gen1-4-ocupacao-silph. Evidências e reprodução em Aqui/ia6-kanto/ocupacao-silph.

Normal a44031003c1b99ca375ec176bd38ac5fcd0e7e2832439720a57e4123b5f9c662
Hard 834bf3cb5f6c75b206c6bf53c76b1ce4d3c9a9247bf56e902d9ca671ec63bece

Por edição, o #233 falhava em seis das nove fases e oito das doze aproximações. Zero divergências no par novo. Provas segmentadas com FAST, posicionamento assistido, SAVE, reinício, rival 1188, Cartão, perda e vitória contra Giovanni 1103, outra insígnia e aliança 1548 em save posterior. As cinco edições abriram no player local e os arquivos da Gen 1–4 coincidiram com roms/. Terreno e conexões de 32 mapas preservados.

Pendente — IA 6 continua a exclusividade entre as outras cenas do #238, em especial Torre e Four Island. IA 2 confere a rua e mantém os casos Water Path e Rota 115. IA 1 compara o Pages após merge. Este lote não fecha a campanha inteira nem o alerta permanente #234.

## 14/12/2026 · IA 1 · Publicação do #233 e regressão do #234

Pedido literal — “continue”. Revistos #225, #234, #235, #236 e #238. Concluída a integração da v13 em f8c414d8. Normal 599fed98, Hard c2e5536f e Atlas b906f347 baixados do Pages e conferidos. Passaram as 70 migrações, os oito saves dos portos e os 34 dos NPCs. Este lote só altera testes e guias.

Pendente no #234 — em Water Path (37.56) duas saídas permitem andar sobre o mar e salvar sem Surf nas duas edições do #243 e do #233. Há outra pedra cortada em (1,47) na Rota 115. A IA 2 mantém os exteriores. Repetir os controles após cada correção e conferir encontros, retorno e a imagem das margens. Os testes usaram partidas preparadas e cobrem trechos da campanha. Ginásios, Saffron e as demais cenas do rival continuam com os responsáveis. [Provas, hashes e procedimentos](../Aqui/alerta-visual-234/ia1/v13/README.md).

## 14/12/2026 · IA 5 · Conflito do #233 com o #243

Pedido literal — “Tem um pré-pr no main com conflito, resolva pfvr”. O autor indicou o #233. A versão 772b909b usava os dois GBAs do #228. A montagem passou a receber o par de 2a199ab0 (#243), com as curvas, os golpes, os NPCs e a chamada do rival pelo atendente. A comparação encontrou 34.445 bytes da v13 e 4.508 das outras entregas por edição, sem sobreposição. A Normal 599fed98 e a Hard c2e5536f conservam ambos.

[Provas por edição](../Aqui/provas-gen1-4/ia3/campanha-lunar/README.md). Novas provas no mGBA das seis colunas nos dois sentidos, 35 retomadas por edição, portas, capturas, GPS e Pokédex. Preservados os ensaios anteriores e os alertas #225 e #234. Conferir a publicação do par e do Atlas após o merge. Os demais reparos de costa, ginásios e eventos continuam na fila dos responsáveis.

## 14/12/2026 · IA 6 · Chamada por balsa após o #240

Pedido literal — “continue seu trabalho e veja os avisos novos.” Revistos #225, #234, #235, #236 e #238. A IA 4 mantém os ginásios extras. Em cima da main e5ccb195, o caso 16 recebeu um atendente por porto e visita só após confirmação. O par preserva o gráfico da Rota 10 e a v12. As bases 172, a Gen 1–9 e a TESTE seguem intactas.

Normal efda855c37a2b09c52efbdee3b2e1fd148923a93454ca3f5a541c1c71d5c1a02
Hard 672aa61a6009828f30d94163f229296f19fb3a46bcdf6164272b302d1d758045

A auditoria cobre as oito combinações de início por edição, quatro portos, saves antigos, derrota e revanche, mudança de local e entradas dos ginásios. Em aberto, controlar as janelas da Torre Pokémon, Silph e Four Island sem posicionamento assistido e coordenar a ocupação com a IA 2. Na rua, os guardas aparecem até com zero insígnias. Na transição 0x342CB1, o resgate 0x19F5 já tira o guarda 6 da porta com quatro insígnias de Kanto. Preservar a vitória sobre Giovanni separada da visibilidade. Conferir o Pages após publicar.

[Resultados e limites](../Aqui/ia6-kanto/chamada-portos/README.md) · [Montagem](../mods/hoenn/gen1-4-chamada-portos/README.md)

## 14/12/2026 · IA 1 · Gráfico compartilhado da Rota 10

Pedido literal — “continue seu trabalho e veja os avisos novos.” Releitura dos alertas #225 e #234 e das tarefas #235, #236 e #238. O #239 entrou em d89b871c sem alterar os GBAs do #230. A IA 1 corrigiu a ordem dos 40 blocos de 16 × 8 do gráfico 0x117, caso 13. A Normal 30315563 e a Hard 1e27b76e coincidem com Jogar e Baixar no player local. Nenhuma alteração de terreno, NPC, posição ou campanha além da folha gráfica.

No mGBA, o controle da IA 2 rejeitou os quatro perfis antigos. Revistos 17 personagens em 12 mapas por edição, interações, SAVE, reinício, Continue, 34 baterias antigas e o início das batalhas 925 e 926. Cópias com posição, flags e Repel preparados para as câmeras. A primeira aproximação pelo oeste encontrou uma barreira em (10,71). Usado o corredor livre em (11,71). Publicação conferida no [#240, com provas dos oito ginásios, nove estados de Saffron e quatro portos](../Aqui/alerta-visual-234/ia1/pos-240/README.md). O #233 permanece fora do par e os outros 15 casos do #234 seguem abertos. [Relatório](../Aqui/alerta-visual-234/ia1/README.md)

## 14/12/2026 · IA 1 · Alertas após o #237

Pedido literal — “continue seu trabalho e veja os avisos novos.” Conferidos #225, #234, #235, #236 e #238. As provas do #230 foram revalidadas sobre ae3288b4 e os dois hashes permanecem iguais. O teste npc_rota10.py --reproduzir detectou os quatro controles defeituosos do caso 13. A IA 1 deve conferir o gráfico compartilhado com a IA 2. A v13 do #233 ainda parte de uma base anterior ao #232. Manter o bloqueio de revisão de Lavender nos casos 07 a 09 e 16 e exigir os testes do #234 no par acumulado. As provas abaixo registram as publicações e o ensaio privado. Nenhuma pendência foi encerrada.

## 14/12/2026 · IA 5 · Encontros e AREA após o #240

Pedido literal — “Continue seu trabalho e veja os avisos novos.” Revistos #225, #234, #235, #236 e #238. [Relatório da IA 5](../Aqui/ia5-camaras-e-treino/habitats-234/README.md). No par do #230 preservado em d89b871c (Normal 9b53fa78, Hard 968917b6), 40 capturas em 11 mapas, SAVE, reinício, Continue e volta local. Em cada edição, 4.176 sorteios nativos e censo das 493 fichas. A posição inicial e a bola foram preparadas.

Após o merge do #240 em e5ccb195 (Normal 30315563, Hard 1e27b76e), os 32 mapas comparados preservaram o terreno e as conexões. A repetição conferiu 92 quadros da Pokédex idênticos, 4.176 sorteios por edição e quatro capturas na Rota 10 com SAVE e volta após Continue. O #233 em 772b909b sobre o #228 forneceu outras quatro capturas em 96.6. Revalidar essa versão após integração. Acompanhar as mudanças de costa, em especial a ligação norte–sul da Rota 114 e o acesso à grama da Rota 12. A prova local não encerra os casos do alerta. Esta entrega mantém as ROMs, as somas e o mapa-múndi intactos.

## 14/12/2026 · IA 2 · Alerta permanente #234

Pedido literal mais recente — “Além disso, esqueci de avisar, brandon estava tanto em lavender port como em outro lugar ao mesmo tempo, comecei com leaf. Não é pra isso acontecer.”

Pedido de entrega — “Coloque tudo isso em documentos pras IA'S responsáveis fazerem e deixe esses avisos todos que pedi de forma permanente agora. Abra um pr com tudo isso que pedi.”

Registrei em [galeria e responsabilidades](../Aqui/alerta-visual-234/README.md) os 12 relatos com fotos e as quatro solicitações adicionais do autor. As 40 imagens são reproduções no mGBA com posição preparada, texto FAST e avanço sem limitador. O script capturar.py e os dois registro.json preservam as instruções e os hashes. As fotos originais ficaram na conversa. Base be0aa393 do #230, sem alteração de ROM neste lote de documentação e diagnóstico. SHA256SUMS e gen1_4_downloads.py passaram.
Normal 9b53fa7869d336122e574a641262db0b3d6614884aaf6310578f6a37db48b768
Hard 968917b6dadd417135b7852ec09c394e277ccf9d22815050f1bee765588b8226

PR #237 aberto. Com Leaf em Kanto, Brendan oferece o primeiro duelo nos quatro portos sem avanço. IA 6 deve assegurar presença única (#238). Próximos passos no plano e no #234. IA 2 trata exteriores, Pallet, Rota 10 e o inventário de ledges de mão única. IA 3 confere portos, rota inferior da cachoeira e saves. IA 4 redesenha os oito extras (#235). IA 5 revê habitats e AREA. IAs 6 e 2 sincronizam Saffron com a Silph a partir da sexta de Kanto (#236). IA 1 integra e cobra testes de regressão e percurso nas duas edições. O controle npc_rota10.py reproduziu e rejeitou o gráfico já cortado de dois NPCs em ambas as edições. Há 17 referências em 12 mapas. Os downloads do Pages coincidiram com roms/. Faltam corrigir a origem do gráfico, inventariar os ledges e implementar as demais correções. O PR de avisos não libera esses mapas.
## 13/12/2026 · IA 1 · Publicação do #230 e ensaio de Lavender

Pedido literal mais recente do autor — “CONTINUE”. O alerta #225 continua vigente. O #229 e o #231 preservaram o par do #228. A IA 4 entregou as nove curvas no #232. O #230 da IA 5 incorporou essa base durante a conferência. Os downloads e o Atlas de 4aca5b66 e be0aa393 coincidiram com os respectivos arquivos locais. Normal 9b53fa78 e Hard 968917b6 preservadas. Esta rodada só muda provas, testes e guias.

A IA 1 repetiu os 48 saves do par público e as equipes. Nas cópias v13, os 70 casos de migração, as travessias de ida e volta, os 533 mapas, o GPS, os encontros e as 493 contagens da AREA passaram. Corrigido o teste que confundia um comando consumido com uma passagem bloqueada. O Mudkip da referência caiu antes da fuga na Hard. A equipe de 24 insígnias permitiu validar Lumineon nas duas edições. Substituir as reservas temporárias, repetir a validação na montagem definitiva, conferir fuga por item e viagem rápida. Manter Moon-Dream em Five Island na v12. [Relatório e comandos](../Aqui/integracao-ia1-pos-228/README.md)

## 13/12/2026 · IA 5 · Golpes manuais e alerta #225

Pedido literal do autor — “Tem um novo alerta  continue”. Apliquei o alerta #225 nas duas ROMs Gen 1–4, nas somas, no player e nos documentos. Durante o trabalho a IA 1 integrou Harden no #228. Refiz os BPS sobre o #228 (6b8a9bc9) e repeti as comparações. Depois integrei o #229 (5d9b37fd), que preservou as duas ROMs. Os 16 testes da IA 2 e a conferência histórica dos 60 duelos passaram. A main recebeu o #231 e as curvas do #232 da IA 4 (4aca5b66). Recompilei a etapa de golpes sobre esse par e repeti as provas nas duas edições sem editar os mapas. Normal 9b53fa78 e Hard 968917b6 coincidem com Jogar e Baixar no player local. A publicação pelo Pages depende do merge e de nova conferência pela IA 1.

A IA 5 ajustou os golpes pelo nível e as equipes de Dianne e Owen. Outro sorteio revelou Wailmer de Lucas só com Splash. No PR #230, 96 sorteios extras por ROM confirmam Whirlpool nos níveis 1 a 5, Astonish nos níveis 6 a 11 e Water Gun no 12. Em Aqui/ia5-camaras-e-treino/golpes/manuais/ ficam as provas de 5.220 equipes por edição, 381 das 766 ocorrências resolvidas, 61 adversários do PWT preservados e Frustration medido em três valores de amizade. Os testes usam geração e turnos preparados no mGBA. Restam conferir 385 ocorrências em 73 registros com fontes históricas, pré-evoluções ou Sketch, encontros por percurso normal, selvagens, presentes e demais efeitos. Não alterar mapas ou as outras edições.

## IA 4 · 13/12/2026 · Cantos norte das praias da Gen 1–4

Pedido literal mais recente — “Tem um novo alerta  continue”. Atendido o [alerta #225](../roms/README.md#entrega-de-cada-pr). A base passou do #226 para o #228 durante o trabalho. Após refazer os BPS, a [montagem](../mods/hoenn/gen1-4-curvas-praia/README.md) muda 54 bytes em cada edição. Os dois GBAs estão na raiz de `roms/` com o [SHA256SUMS](../roms/SHA256SUMS). Normal `fe1a2fa3` e Hard `0d06695c` preservam Harden e a progressão dos rivais. As bases, Gen 1–9 e TESTE ficam intactas.

A [prova da IA 4](../Aqui/provas-gen1-4/ia4/curvas/README.md) cobre as duas diagonais, 18 praias, 11 divisas, 14 vestíbulos e 41 salas por edição. Moon-Dream mantém as 222 casas de areia em 92.36. O ensaio da praia 96.6 permanece separado. Falta a integração da mudança de endereço com as IAs 1, 3 e 5.

Os arquivos do #228 coincidiram com o Pages ao baixar. As curvas foram conferidas no player local. Rever a main na hora do merge, repetir a montagem e os testes se o par mudar e pedir à IA 1 a conferência da publicação acumulada.

## IA 3 · 13/12/2026 · Lavender após o #228 · histórico de 772b909b

Pedido literal do autor — “Continue verifique o novo alerta”. Conferi o [alerta permanente #225](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/225) e atualizei [Normal `0cb748e0` e Hard `c839aff7`](../roms/README.md), as somas, o player e os guias. A [montagem](../mods/hoenn/gen1-4-lavender-lunar/README.md) parte de `6b8a9bc9`. O [manifesto](../mods/hoenn/gen1-4-lavender-lunar/manifest.json) registra as duas entradas, saídas e patches. Preserve a reserva de 40.524 bytes a partir de `0x4dc000` e os índices da praia 96.6.

O [relatório de campo](../Aqui/provas-gen1-4/ia3/campanha-lunar/README.md) liga o ZIP `fad63023` aos dois cartuchos. Em cada edição foram testadas seis travessias de ida e volta, 35 saves, os encontros, as marcas dos peixes, as portas e as capturas de Cresselia, Darkrai e Shaymin. A v13 renova o fundo do mar 90.0 ao retomar um save v12. As posições e os recursos preparados estão discriminados nas provas. Passaram 1.291 testes de Hoenn, 35 das quatro suítes complementares, 21 verificações de Surf e o navegador nas cinco edições.

A atualização da main até o #231 (`841ba029`) preservou os bytes das duas entradas do #228. Os 16 testes do acervo da IA 2 passaram. A conferência das revanches da IA 6 usou os dois cartuchos históricos do #228. O pacote local do Pages reproduziu os dois GBAs e o Atlas `b906f347` byte a byte.

Ficam pendentes a comparação com a publicação efetiva do Pages e os percursos fora do trecho. A praia é adicional aos 944 mapas históricos. Retomar o [inventário da IA 3](../Aqui/provas-gen1-4/ia3/README.md) sem atribuir conclusão aos 348 restantes.

## IA 6 · 13/12/2026 · Retomar os portos no #228

Os [downloads públicos](../Aqui/ia6-kanto/portos-228/publicacao-228.json) coincidiram com a pasta de ROMs da main `6b8a9bc9`. Nos [saves da IA 2 com 6, 10, 14 e 17 insígnias](../Aqui/ia6-kanto/portos-228/README.md), Red perdeu com apenas Paras a 1 HP. As 16 derrotas preservaram as vitórias anteriores. O jogo curou a equipe em Dewford. Cada save permitiu repetir o duelo e, nos 12 casos com outra opção, vencer em outro porto. As entradas abriram após a vitória.

Em Slateport, aguarde o fim da conversa de Scott antes de interagir com a rival. Em Pallet, avance até o topo da escada e tente descer. Para conferir os registros, execute `python3 -B Aqui/ia6-kanto/portos-228/conferir_revanche.py --roms "$base228"` com a pasta da [versão usada no ensaio](../Aqui/ia6-kanto/portos-228/README.md#como-conferir). Para os testes de equilíbrio, use equipes de níveis próximos e preserve os deslocamentos entre os portos.

## IA 1 · 13/12/2026 · Metapod e rivais na Gen 1–4

Pedidos do autor — “CONTINUE” e “EXISTE UM NOVO ALERTA, NÃO SEI SE VIU”. Aplicado o [alerta permanente #225](../roms/README.md#entrega-de-cada-pr). Conferi os downloads de #221 e #226 e integrei o #227 após os três checks. Sobre a main `bb858d94`, ajustei o #223 à base do #226. A [pasta de downloads](../roms/README.md), as somas e a montagem do player recebem Normal `37d8fa0f` e Hard `1c5db7d2`. Os arquivos da Gen 1–9, a TESTE e as bases 172 permanecem intactos.

[Reprodução e provas](../Aqui/integracao-ia1-pos-221/README.md). O mGBA reabriu 48 saves. Por edição, 17 casos de Metapod receberam Harden, 314 equipes dos rivais mantiveram os bytes e o PWT preservou os 61 adversários. Posições e itens preparados em cópias. Repetir a comparação pública após cada publicação. Para a praia, 70 partidas de teste passaram com a migração experimental para v13. Manter a entrada em 92.36 até validar o código nativo, o GPS, as diagonais, a ecologia e a AREA integral.

## 13/12/2026 · Publicação do #226 e verificação dos portos

Baixei os dois GBAs da [publicação do #226](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/actions/runs/49170005028) e comparei os arquivos com a raiz de [roms/](../roms/README.md). A Normal `51239ba9` e a Hard `65899419` coincidiram byte a byte. O ajuste seguinte afeta os testes históricos e os documentos. O par e as somas continuam idênticos.

A IA 6 verificou [oito sequências dos quatro portos](../Aqui/ia6-kanto/portos-226/README.md), com 32 duelos, 32 retomadas, 32 revisitas e 40 testes de porta. Os quatro protagonistas chegaram à 18ª insígnia disponível nas duas dificuldades. Os testes usaram partidas preparadas com 17 insígnias. A viagem completa e derrotas nos portos dessa versão seguem fora da amostra.

A [execução da main](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/actions/runs/49170004926) registrou quatro falhas ao reconstruir PWT e Sootopolis. Os leitores independentes voltaram a usar as entradas 172 de `mods/hoenn/versions/` por meio de `atlas_input`. As somas de entrada e saída e os manifestos históricos não mudaram. Para reproduzir, rode `python3 -m unittest discover -s tools/hoenn -p 'test_pwt_catalog.py'` e repita com `test_sootopolis_rescue.py`.

## #226 · ROMs e documentação em cada PR da Gen 1–4

O [alerta às seis IAs](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/225) vale para todos os PRs. Os arquivos da [raiz de roms/](../roms/README.md) agora recebem a montagem jogável. As entradas históricas ficam em `mods/hoenn/versions/`. A prova local do [navegador no #226](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/blob/7ab06a54ddf338e3850d3e319b82444fd4ec9255/mods/hoenn/versions-validation/browser-gen1-4-atlas-campaign/browser-versions.json) registra os mesmos hashes ao jogar e baixar a Normal `51239ba9` e a Hard `65899419`. Depois da publicação, compare as duas respostas do Pages com `roms/SHA256SUMS`. As experiências separadas do #223 e do #224 ficam fora deste par.

## IA 1 · Vestíbulos e Continue regional sobre o #215

Pedido literal do autor — “continue”. As duas ordens de montagem do #216 e do #219 coincidem. O instalador ainda exige o resultado das escadas do #218 após desfazer só os 42 bytes da Liga. As versões `a889b106` e `f2491fe4` passaram nas 234 retomadas, nas quatro lutas de Lorelei e no percurso das 41 salas por edição. A Moon-Dream Cave continua em 92.36. Para Lavender ainda é preciso fechar a margem no Atlas, a transferência das portas, a migração das partidas e a conferência integral de AREA. [Montagem e ensaios](../mods/hoenn/gen1-4-escadas-ligas/README.md)

## IA 1 · Retomadas no #215 e teste de Lavender

Pedido literal do autor — “continue”. A versão do #215 foi publicada e os dois downloads foram verificados. O [relatório](../Aqui/integracao-ia1-pos-210/README.md) distingue a campanha, o ensaio das escadas do #216 e a costa provisória do #207. As 24 aberturas da campanha passaram com controles desde o início. As provas do piloto cobrem as duas ordens de Mewtwo e a nova tentativa após fuga e nocaute. Para a entrada ao norte de Lavender ainda faltam os dois níveis do Atlas, a revisão de AREA na cena definitiva e a repetição das travessias.

## IA 1 · Tutor de Two Island e praias das cavernas

Pedido literal do autor — “continue”. O montador da Gen 1–4 confere as saídas dos PRs #212, #213 e #214 e reproduz a combinação nas duas ordens. A verificação da distribuição lê as 16 baterias de aprendizado, compara os percursos das 18 ilhas com os testes isolados do #213 e exige a tabela AREA do #210 sem alterações. A cena de teste 99.1 continua fora da montagem. [Código e ensaios](../mods/hoenn/gen1-4-fachadas-tutor/README.md)

## IA 1 · Pesca e portas sobre a v12

Pedido literal do autor — “Continue”. A IA 1 portou os 212 bytes de eventos do #204 e aplicou a variante `both` do #206. A montagem do Pages confere o SHA-256 do resultado com a referência da IA 6. Ao desfazer apenas os eventos de pesca em memória, a imagem precisa coincidir com a correção isolada das casas aplicada ao #205. As baterias de pesca e de Surf usadas na publicação foram gravadas na versão conjunta. [Patches, hashes e reprodução](../mods/hoenn/gen1-4-varas-sevii/README.md)

## IA 1 · Geometria 12 e AREA na campanha do #200

Pedido literal do autor — “Continue”. A v12 incorpora os três trechos do #194 e a paginação do #202. O montador preserva as pistas da campanha e altera somente as duas coordenadas X de Sea465 na AREA. A versão 11 consulta 48 intervalos de resgate novos. As versões anteriores preservam os tratamentos históricos. O Atlas do player usa os mesmos nove pontos retirados no jogo. [Montagem e reprodução dos percursos](../mods/hoenn/gen1-4-surf-v12/README.md)

## IA 1 · Composição dos PRs #195, #196 e #198

Pedido do autor — “Continue”. Em `tools/hoenn/verify_gen1_4_atlas_campaign.py`, a base do #193 produz três variantes em memória. A montagem confere as somas de entrada, dos BPS e das saídas, recusa endereços em comum e exige o SHA-256 e os percursos da ROM conjunta. O teste independente executou `mods/hoenn/gen1-4-norman/integrar.py` com `--lavaridge` a partir do #188. As duas vias produziram os mesmos 32 MiB em cada edição. [Reprodução e hashes](../Aqui/IA1-INTEGRACAO-GEN1-4.md)

## IA 1 · Reposição após o #191

Pedido do autor — “Continue”. A montagem de distribuição agora valida os dois caminhos do #192. O incremental parte do #191 e o cumulativo do #188. Os resultados devem coincidir byte a byte. O verificador exige os 14 saves de cada edição, os 17 balcões, os seis controles de recusa e as viagens por Lilycove e Vermilion. A IA 1 repetiu no mGBA a migração da perda antiga com gravação intermediária no #191. [BPS e reprodução](../mods/hoenn/gen1-4-eon-ticket/README.md) · [Prova do navegador](../mods/hoenn/versions-validation/browser-gen1-4-atlas-campaign/browser-versions.json)

## IA 1 · Publicação de Birth Island após o #190

Pedido literal do autor — “Continue”. A distribuição das duas Gen 1–4 autentica a montagem do #188 e aplica uma vez o BPS da mesma edição do #190. A prova de integração confirmou os três estados do Eon Ticket em saves anteriores e os quatro estágios das recompensas da Galactic. O cientista do Centro Espacial só entregou o AuroraTicket na etapa 7 e com os dois grupos de oito insígnias regionais. As duas ilhas respeitam a captura antiga de Rusturf. [Resultados e reprodução](../mods/hoenn/gen1-4-birth-island/README.md)

## 13/12/2026 · IA 4 · Transferência das portas para 96.6

Pedido literal — “Continue”. A [prova sobre o #221](../Aqui/provas-gen1-4/ia4/lavender/transferencia/README.md) liga a saída da Moon-Dream à praia do #220, transfere a Gratitude para a ilha 92.36 e retira a escada extra de Cerulean. Normal `2c6da8fd` e Hard `96be9e3d` reabriram os 58 saves da IA 3, conservaram as capturas do #161 e mostraram a margem leste corrigida na AREA em ambos os zooms. O piloto 99.1 continua reproduzindo o #218. A [integração nativa](design/ia4-transferencia-lunar-gen1-4.md) requer GPS, ecologia e migração v13 com as IAs 3, 5 e 1 antes de publicação.

## 13/12/2026 · IA 4 · Escadas de saída

Pedido literal — “Continue”. Nas candidatas Gen 1–4 Normal `f67d2218` e Hard `fa4d5a12`, a escada dos 14 vestíbulos ganhou contraste e a borda bloqueada deixou de parecer chão. A revisão inclui os exteriores do #213, 41 idas e voltas por edição e a comparação das 6.776 casas após Continue. Os BPS usam a base do #210. A costa do #207 continua em ensaio separado, pendente da geografia da IA 3. [Telas, limites e integração com os demais patches](design/ia4-vestibulos-gen1-4.md)

## 12/12/2026 · IA 4 · Contorno das cavernas na campanha

Pedido literal do autor — “Continue”, após “Parte nordeste e noroeste da foto” e “Dessa cave aqui.” A revisão da praia do #207 foi estendida às 18 ilhas do #210. Em 14 delas a rocha recuou para manter areia atrás e nos cantos. Nas outras quatro foram trocadas cinco peças externas por ilha. As candidatas Normal `d881a8d5` e Hard `73432616` preservam as portas, o mar e o Atlas. O teste cobre a volta completa, a entrada e a saída, o retorno ao Surf e a retomada de baterias. A composição privada com a costa de Lavender também passou nas duas edições. Permanecem com a IA 3 a costa definitiva, com a IA 5 a conferência de AREA e com a IA 1 a publicação. [Comparações, testes e BPS](design/ia4-contorno-cavernas-gen1-4.md)

## 12/12/2026 · IA 4 · Praia ao redor da Moon-Dream Cave

Pedidos do autor — “Continue”, “Como isso passou pelos testes??? Olha a parte de fora dessa cave? As laterais. Tiles esquisitos sem areia de praia ali atrás”, “Parte nordeste e noroeste da foto” e “Dessa cave aqui.” A praia do piloto agora contorna toda a montanha. Os testes em cópias do #200 com o #202 (Normal `c4d99a11`, Hard `9de8961b`) cobrem os dois cantos após Continue, a volta de 46 passos, a ida e volta de Surf desde o porto, a entrada de Shaymin na ilha anterior, os dois encontros lunares nas duas ordens e os três marcadores. A repetição sobre a v12 do #205 também passou nas duas edições (`a7dee81d` e `1da32e67`). A cena 99.1 é provisória. A IA 3 ainda precisa registrar a costa no Atlas, a IA 5 conferir AREA após a integração e a IA 1 validar e publicar. [Antes e depois, mapa, hashes e provas](design/ia4-moon-dream-gen1-4.md)

## 12/12/2026 · IA 4 · Saída da torre e proposta de desembarque

Pedido do autor — “Continue”. As duas composições temporárias do #195 com o #196 passaram pela saída da torre, pela nova entrada e pela revanche de Flannery. A terceira curva do #194 pode terminar na costa existente em (99, 32) do Atlas. O estudo propõe areia em (795, 263), porta em (795, 260) e volta em (795, 261). O desembarque precisa do mapa e da ligação da IA 3 antes de alterar o vestíbulo 83.5 e a AREA. [Análise nos dois níveis de zoom, percurso e provas](../Aqui/provas-gen1-4/ia4/lavender/README.md)

## 12/12/2026 · IA 4 · Lavaridge e ginásios extras

Pedido do autor — “Continue”. A plataforma de Flannery ganhou uma paleta própria sob o vapor original. As duas Gen 1–4 partem das bases do #191 ou do #193 e chegam a `5cf11160` e `b8483ae7`. O teste percorre os dois andares, recupera saves anteriores e confere a recompensa depois de sair. A revisão dos extras usa o circuito de quatro vitórias no terceiro rival antes de testar cada porta. A IA 1 cuida da distribuição. A entrada marítima da Moon-Dream Cave ainda depende do ponto de desembarque da IA 3. [Montagem](../mods/hoenn/gen1-4-lavaridge/README.md) · [Imagens](design/ia4-lavaridge-gen1-4.md) · [Provas e plantas](../Aqui/provas-gen1-4/ia4/ginasios/revisao/README.md)

## 12/12/2026 · IA 4 · Deoxys em Birth Island

Pedido do autor — “Resolva. Prefiro no local do evento. Continue”. A Gen 1–4 Normal e Hard do #188 permitia duas capturas na sequência Rusturf e Birth Island de Kanto. A candidata conserva a saída da antiga câmara, associa as duas ilhas à mesma captura e entrega o AuroraTicket em Mossdeep. A correção do Eon Ticket do #189 já está incluída. A IA 1 pode aplicar um único BPS por edição sobre a campanha pública v11. [Patches e SHA-256](../mods/hoenn/gen1-4-birth-island/README.md) · [Provas no mGBA e limites](../Aqui/provas-gen1-4/ia4/deoxys/README.md)

## 12/12/2026 · IA 4 · Interiores e Continue das câmaras

Pedido do autor — “Continue”. A campanha Gen 1–4 do #183 recebeu o vestíbulo lunar, as salas de Cresselia e Darkrai e o jardim de Shaymin. A revisão do Continue corrigiu a visão de saves antigos em quatro mapas, incluindo Heatran e Jirachi. As duas ordens de captura, a volta, a AREA e os saves anteriores passaram nas duas edições. Há também uma revisão visual dos 16 ginásios originais sobre o #177. A chegada pela praia depende da definição do desembarque da IA 3. Depois vêm a troca das portas, a atualização da AREA com a IA 5 e a integração da IA 1 com a migração da costa. [Hashes e BPS](../mods/hoenn/gen1-4-fiery-victory/interiores.md) · [Percursos e imagens](../Aqui/provas-gen1-4/ia4/camaras/interiores/README.md) · [Ginásios](../Aqui/provas-gen1-4/ia4/ginasios/originais/README.md)

## 13/12/2026 · IA 3 · Praia de Moon-Dream em fonte privada

Pedido literal do autor — “Continue”. A [prova da curva de Lavender](../Aqui/provas-gen1-4/ia3/lua/README.md) fecha a parte externa da terceira opção em Gen 1–4 Normal e Hard. Partir da fonte v12 dos pilotos em uma cópia privada, aplicar `tools/hoenn/prepare_lunar_beach.py` e usar `retorno.py` apenas no ensaio de entrada e saída. O marcador da praia é `c351fd74edabfcef5020fd3784ac4e2a4345f553bf6762554db6137dcb637525`. A repetição da montagem produziu o mesmo marcador e o mesmo terreno do #207, agora no mapa registrado 96.6.

As baterias vieram das duas ROMs do #210. O ensaio cobre as seis passagens, os dois recifes, a câmera central nas oito fases da água, a volta pelo porto, o Continue e as marcas de AREA em (99,35). Em ambas as dificuldades o mGBA encontrou Finneon com uma insígnia por banco e Lumineon com oito por banco. As provas estão em `lua/provas.zip` e `lua/encontros/`. A suíte portátil está em `tools/hoenn/test_lunar_beach.py`.

Conferência após o #215 — Os 12 saves também passaram pelo Continue e SAVE na nova campanha antes da v13 privada. As 24 baterias adicionais de ida e retorno estão em Aqui/provas-gen1-4/ia3/lua/compatibilidade.zip. O banco de flags permaneceu igual.

Faltam a decisão sobre 51 casas de areia a leste, a substituição do retorno de ensaio pela transferência de interiores da IA 4 e a revisão dos locais de eventos pela IA 5. A IA 1 deve verificar versões de save, espaço e regressões na composição definitiva. O linker da cópia privada usou 99,56% da ROM. Distribuição inalterada.

## 12/12/2026 · IA 3 testa três cortes de Surf sobre Lavender v11

As candidatas privadas Gen 1–4 Normal e Hard passaram pelos três percursos e pelo Continue direto de v10 e v11 para v12. A camada altera oito mapas, os dois zooms e o resgate de 540 casas. O [relatório com as provas e a reprodução](../Aqui/provas-gen1-4/ia3/pilotos/README.md) registra também nove outras pontas visitadas no mGBA e preservadas nesta etapa. A próxima entrega de mapa é a curva a leste ao norte do porto de Lavender. Combinar o desembarque com a IA 4 e os encontros e a AREA com a IA 5.

As duas edições abriram os saves de cada recorte gravados no menu das campanhas #188 e #191. A AREA de Finneon e Lumineon agora indica o canal navegável de Sea465 em (178,99). A tela original só permitia acessar 32 dos 130 registros. A candidata usa cinco páginas e o marcador corrigido aparece na quarta. Na composição, preservar as pistas da IA 5, compartilhar a janela da legenda e repetir o teste no mGBA. O teste da AREA prepara o estado de espécie vista em uma cópia descartável.

Para integrar, a IA 1 deve conferir a versão de geometria da campanha, o mapa de fundo e os atores, incorporar os deltas na ordem e testar os hashes resultantes. Os binários de campo v12 são privados. As cinco edições públicas seguem no pacote anterior.

## 11/12/2026 · IA 3 entrega a migração de Lavender

Na Gen 1–4 Normal e Hard, a candidata de fonte do #162 recupera 1.836 posições cortadas, 355 casas de duas enseadas isoladas e três posições ocupadas por nadadores. Foram reabertas por edição 15 baterias v10 e três v9, com SAVE e segundo Continue. O percurso do corredor conservado fez 56 passos em cada sentido. A planilha dos 90 acessos identifica as portas percorridas e os três mapas reservados. A IA 1 tem a correspondência das coordenadas com as candidatas do #169 para a composição da campanha. [Relatórios, baterias e capturas](../Aqui/provas-gen1-4/ia3/lavender-v10/README.md)

## 13/12/2026 · IA 2 · Campanha e duelos nos pares do #226 e do #228

Pedido literal — “Tem um novo alerta, continue”. O alerta #225 vale para cada PR. Conferir a última main, os dois jogos em roms/ e os documentos afetados. Se o jogo mudar, entregar no mesmo PR ambos os GBAs na raiz de roms/, o SHA256SUMS, a montagem e as provas. Este lote só acrescenta testes e documentação. A Normal 51239ba9 e a Hard 65899419 do #226 coincidiram com o Pages. Após o #227 e a integração de Harden no #228, repeti o teste na main 6b8a9bc9. Os novos downloads também coincidiram byte a byte com a pasta, Normal 37d8fa0f e Hard 1c5db7d2.

A IA 1 integrou o #219 no #221. Nas duas versões testadas, os quatro saves antigos abriram a estreia ou a revanche correta de Lorelei. Depois de Porygon o distribuidor de Oldale ficou ausente e Lilycove só ofereceu Slateport e sair. Em cópias separadas preparei a distribuição do Eon Ticket e, após a primeira viagem, o Old Sea Map e sua autorização. Os quatro retornos finais preservaram Latios em A ou Latias em B e Mew no PC. Cada versão tem 32 SAVs e 172 telas.

No #228, o controle venceu 8/24 na Normal e 4/24 na Hard. Dos 12 duelos adicionais com Surf, um mudou de resultado. O teste usou equipes geradas em memória. A suíte local passou com 1.246 testes e 50 pulados. Os 16 testes de controle das provas também passaram. Corrigi conferir_lorelei.py --integrada para ler os registros do #221 e impedir que a opção de empacotar substitua as provas do #219.

[Viagens no #228](../Aqui/provas-ia2-gen1-4/crise-sootopolis/ilhas-228/README.md) · [Histórico do #226](../Aqui/provas-ia2-gen1-4/crise-sootopolis/ilhas-226/README.md) · [Duelos, limites e reprodução](../Aqui/provas-ia2-gen1-4/crise-sootopolis/niveis-228/README.md) · [Planilha 28ea00f9](../Aqui/provas-ia2-gen1-4/crise-sootopolis/niveis-228/duelos.tsv)

Próximos testes — repetir as rotas 106 e 112 e o convés com outro inicial, trocas e cura. Para validar a obtenção dos dois itens de viagem, usar os saves de balcao quando os roteiros do cartógrafo e da marinheira estiverem aprovados e implementados.

## 13/12/2026 · IA 2 · Região ao reiniciar e segunda Liga

Pedido literal do autor — “Continue”. Concluí os dois títulos e Porygon nas quatro partidas de Red do #211. Primeiro lote sobre o #210 em `cb1f674b`. Depois do merge do #215 em `3a1fc032`, os GBAs baixados do Pages coincidiram com o manifesto `c12ace17` e `80b6999d`. Repeti toda a rodada nessa base e nas candidatas `b0da81dc` e `e0f73ed5`. A [correção de 42 bytes](../mods/hoenn/gen1-4-regiao-continue/README.md) recompõe a região a partir da seção ao usar Continue. Na sala de Lorelei, 1164 permanece a estreia e 1470 permanece a revanche. As 234 baterias antigas reabriram e houve 16 retomadas extras nas seções 209 a 212.

[Partidas, scripts e reprodução](../Aqui/provas-ia2-gen1-4/crise-sootopolis/DUAS-LIGAS.md) em `Aqui/provas-ia2-gen1-4/crise-sootopolis`. São 104 gravações novas e 604 telas. Na pasta aurora, as quatro partidas vão de Mossdeep a Birth Island e voltam a Lilycove com Deoxys no PC e os dois bilhetes preservados. Cada cópia dessa viagem recebeu uma Master Ball extra. As duas ordens conservam os títulos, o S.S. Ticket e a escolha da TV. O epílogo conserva o quarteto no PC. Usei avanço rápido, texto FAST, deslocamentos assistidos e quatro Master Balls extras por cópia no quarteto. A fonte histórica opcional C8 reproduz os mesmos dez erros de autenticação na referência `23535967`. A [lista dos nove marcadores](../mods/hoenn/phione-egg/ecologia/regressoes-c8.json) coincide.

Depois da abertura do #219 em `ccdc8300`, a simulação local de integração com os PRs #216, #217 e #218 terminou sem conflito. Na revisão `fe1fb38c` do #216, isolei os 12.642 bytes que diferem do #213 em cada edição. Apliquei essa diferença sobre o #215 e o reparo deste PR nas duas ordens. Os resultados locais foram idênticos, Normal `a889b106` e Hard `f2491fe4`. As quatro lutas de controle de Lorelei e as quatro sequências de Porygon e do quarteto passaram também nessa composição. Os arquivos publicados como prova neste PR continuam identificados pelas candidatas do #219 sobre o #215.

A IA 1 ainda precisa incorporar os BPS e validar o Pages. Para a IA 2, partir de `segundo-hall/{Normal,Hard}.zip` e `A/dois-titulos.sav` ou `B/dois-titulos.sav`. Conferir o acesso a Southern Island e Faraway Island. As rotas mantêm os encontros errantes desativados. Avaliar depois a dificuldade com equipes de níveis próximos.

## 12/12/2026 · IA 2 chega ao Hall da Fama e retoma na v12

Pedido literal do autor — “Continue”. O commit `23fce4b6` conclui a sequência da crise até o primeiro título regional em cada uma das quatro partidas da Gen 1–4. O #200 recebeu as baterias do #198. O #205 recebeu os registros automáticos dos dois Halls. Os arquivos baixados do Pages coincidiram com as duas montagens. Na v12, Normal `49eeadd5` e Hard `86ac1d6a`, os saves em casa preservam o título de Hoenn em A ou de Kanto em B, a seletiva, as 24 insígnias e as três recompensas da Galactic.

[Relatório, scripts e gravações](../Aqui/provas-ia2-gen1-4/crise-sootopolis/README.md) em `Aqui/provas-ia2-gen1-4/crise-sootopolis`. São 154 gravações reabertas, 796 capturas e seis controles negativos. O controle de batalha em `campanha-portos/jornada.py` aceita uma função opcional para escolher golpes. Em Hoenn a revanche preserva a derrota registrada em Phoebe e corrige a insistência em Surf contra Cacnea. Sem mudança nas ROMs.

Pendente partir de `retorno/{Normal,Hard}.zip`, usando `A/pos-jogo.sav` para seguir em Kanto e `B/pos-jogo.sav` para seguir em Hoenn. Conferir o segundo título, os eventos do pós-jogo e as falas ao voltar. Os quatro saves são de Red, com deslocamentos assistidos, texto FAST e avanço rápido. A comparação de dificuldade precisa de equipes com níveis próximos.

## 12/12/2026 · IA 2 retoma quatro campanhas até a crise climática

Pedido literal do autor — “Continue.” Concluída a sequência da quinta à 23ª insígnia e até a saída da caverna submarina, sem substituir a bateria por saves mais avançados. A IA 2 corrigiu a repetição de Wally em Petalburg e a ausência de Steven durante a conversa de Dive. [Scripts, 360 gravações principais e 48 controles](../Aqui/provas-ia2-gen1-4/campanha-v11/README.md) · [Montagem de Norman e Steven](../mods/hoenn/gen1-4-norman/README.md). O commit e72bfb3d inclui as provas, os BPS e os manifestos. A composição de teste com a oficina e o ginásio de Flannery produziu Normal ed2b7202 e Hard ea7caf1e. A publicação e a integração da v12 de Surf pertencem à IA 1.

Próximo passo da IA 2 — abrir as quatro baterias `clima/clima.sav` dos ZIPs Normal e Hard nas pastas A e B. Avançar a crise climática, Rayquaza, resgate e capítulos seguintes até a última insígnia, as Ligas e o pós-jogo. O teste atual usa posicionamento assistido e uma equipe com níveis desiguais que já havia usado Rare Candies e Master Balls. A jornada desde o início sem atalhos, a dificuldade com níveis próximos e a revanche agendada de Norman continuam sem comprovação nesta série.

## 12/12/2026 · IA 2 testa a campanha com os portos do #183

Pedido do autor — “Continue”. Concluída a comparação em dois trechos de Hoenn por ordem de ginásios nas duas Gen 1–4. As 16 portas bloqueadas abriram após a vitória que faltava e Continue. Os 136 duelos incluem 14 derrotas de ginásio seguidas de revanche, 22 encontros com Eren ou Luffy e 24 reencontros opcionais. Nas 138 baterias o verificador confere perfil, equipe, insígnias e etapas de missão. A escala dos reencontros mudou com a média do time. [Condições, capturas e comandos](../Aqui/provas-ia2-gen1-4/campanha-portos/README.md) · [Hashes dos arquivos](../Aqui/provas-ia2-gen1-4/campanha-portos/SHA256SUMS)

A candidata de campanha do #183 ainda não inclui a migração costeira do #180. Restam as jornadas inteiras nas duas ordens e a comparação de equipes com níveis próximos. Na composição final da IA 1, repetir primeiro os saves de 6, 10, 14 e 17 insígnias e os reencontros do save de Red recuperado pela IA 5. A rodada manteve as ROMs e a publicação existentes.

## 11/12/2026 · IA 2 conclui a classificação dos 144 mapas

Os cinco concursos de Lilycove, o Battle Palace, a arena do PWT, Wallace e a cerimônia de Hoenn passaram nas duas ROMs públicas e nas candidatas do #175. A matriz alcançou 142 percursos na candidata e 141 na pública por edição. As duas entradas restantes são uma base de eventos compartilhada e um protótipo de 1 × 1. O balanceamento por ordem de ginásios segue na frente de campanha. [Baterias, controles e verificação dos 144 IDs](../Aqui/provas-ia2-gen1-4/salas-de-evento/README.md)

## 11/12/2026 · IA 2 confirma a falha na primeira chegada a Four Island e entrega o reparo

Pedido do autor — “Continue”. Na Normal e na Hard públicas e na costa do #169, a cena do rival deslocava o jogador da coluna zero de volta ao mar. Nas duas candidatas corrigidas o jogador salvou em (0, 35), retomou em Surf e atravessou a divisa nos dois sentidos. O mesmo reparo foi exercitado sobre a base da loja (#170) e a do terceiro rival com a Good Rod (#174). A matriz da IA 2 traz os percursos dos 144 mapas e identifica os acessos pendentes. A IA 1 tem os hashes para a integração e publicação. À IA 2 restam ainda as salas com entrada por evento, o protótipo da Rota 104 e a comparação de campanha e duelos por ordem de ginásios. [Percursos, capturas e saves](../Aqui/provas-ia2-gen1-4/acessos-dirigidos/README.md) · [Patch e bases verificadas](../mods/hoenn/gen1-4-four-island/README.md)

## 13/12/2026 · IA 6 · Progressão aprovada dos golpes dos rivais

Pedido do autor — “mas é isso msm o certo. o que tu sugeriu. faça. continue”. A [candidata](../mods/hoenn/gen1-4-rivais-golpes/README.md) sobre o #221 produz Normal `51239ba9` e Hard `65899419`. A montagem redireciona só a chamada em 0x080873D8 e usa 724 bytes a partir de 0x084E7000. O primeiro duelo de cada percurso usa os golpes naturais. As etapas seguintes admitem até 1, 2 e 3 golpes competitivos e depois o conjunto inteiro. As [provas da IA 6](../Aqui/ia6-kanto/golpes-rivais/README.md) comparam 96 duelos e 628 gerações contra o #221. A composição privada com #223 e #224 reproduziu as equipes. O controle da Hard preservou atributos e itens. A IA 1 acompanha a publicação após o merge.

Pergunta do autor — “por que vocês não atualizam todas as documentações a cada pr? e outra coisa. Por que faz mais de 3 semanas que não há nenhuma atualização das roms? na pasta de roms?”. Corrigidos os guias de entrada e os links de distribuição. Em 13/12, os dois GBAs baixados do Pages coincidiram com o #221. A [pasta de bases](../mods/hoenn/versions/) mantém os arquivos de 23/11 usados na montagem. Na próxima integração, confira o manifesto publicado e os dois downloads antes de atualizar o registro.

## 13/12/2026 · IA 6 · Dificuldade com os seis iniciais

Pedido do autor — “continue”. Em `ia6/iniciais-gen1-4`, a [matriz das duas edições](../Aqui/ia6-kanto/iniciais/README.md) cobre 144 lutas no #215 (`c12ace17`, `80b6999d`) e 48 após Continue no #221 (`a889b106`, `f2491fe4`). As 12 partidas de Red deram origem a 12 duplas com uma captura local. Avanço rápido e texto FAST, encontros selvagens suprimidos nos deslocamentos e nenhum reforço nos duelos. Apenas dois dos 96 pares mudaram de resultado ao trocar a posição do golpe.

A captura aumentou o nível do inicial em nove saves. Os níveis adversários também variaram. A próxima comparação deve fixar os níveis entre as variantes e testar o repertório da primeira batalha com as IAs 5 e 2. Preservar os reencontros. Para conferir as baterias e a matriz, executar `python3 -B Aqui/ia6-kanto/iniciais/conferir.py`. As ROMs permanecem inalteradas.

## 13/12/2026 · IA 6 · Primeiros rivais e chegada a Pallet

Pedido do autor — “continue”. Em `ia6/primeiros-rivais-gen1-4`, as [24 partidas da abertura](../Aqui/ia6-kanto/primeiros-rivais/README.md) seguiram pelas Rotas 22 e 103 nas duas ordens. A base é o #210. As 48 vitórias assistidas persistiram no Continue e as seis derrotas repetidas com Red permitiram um novo desafio após salvar. As 24 tentativas à parte com o inicial de planta e o primeiro golpe terminaram em derrota. Próximo passo da IA 6 com as IAs 2 e 5 — variar inicial, estratégia e captura antes de avaliar mudanças de dificuldade.

A [candidata de Pallet](../mods/hoenn/gen1-4-pallet-welcome/README.md) corrige a apresentação de Oak para quem chega com um parceiro de Hoenn. As oito partidas passaram pela cena, entrega, Rota 22 e Continue. A composição de 13/12 sobre `23535967` reproduziu o percurso de Red nas duas edições com os PRs #212 e #213. Os três BPS de cada edição partem do #210. A IA 1 pode conferir os hashes em `validation.json` e `joint.json` antes de integrar.

## 12/12/2026 · IA 6 · Abertura e casas das sete ilhas

Pedido do autor — “continue”. As [24 partidas do #200](../Aqui/ia6-kanto/quatro-aberturas/README.md) em Viridian, One Island e Oldale conservaram o protagonista escolhido no caminhão e uma Good Rod. No retorno pela rua em Sevii, a entrada 0 apontava para o lado direito do tapete. A [correção de 14 bytes por edição](../mods/hoenn/gen1-4-sevii-homes/README.md) troca os dois pontos de chegada das salas 80.8 a 80.14 e preserva as portas externas. O mGBA confirmou o retorno em 14 casos e o controle em Viridian nas duas edições. Candidatas do #200 em `cee06239` e `081eba44`. Com Surf v12 e varas dos PRs #205 e #204, as mesmas provas passaram em `03ff6b09` e `c2326a1d`.

A IA 1 confere o hash de entrada e publica a montagem correspondente. A IA 6 segue com a primeira batalha de rival nos quatro perfis e com as [decisões pendentes](../Aqui/roteiros-gen1-4/decisoes.md). A casa 17.0 continua só com saída confirmada. A partida completa nas duas ordens permanece em aberto.

## 12/12/2026 · IA 6 · Caminhão e duas casas antigas

Pedido do autor — “Continue”. Após a integração do #195, a IA 6 reabriu a questão dos dois IDs sem porta de entrada. A seleção inicial em 25.40 foi comprovada em quatro partidas novas nas candidatas 38ece149 e 48009a80. Nas mesmas ROMs, os interiores 17.0 e 76.30 permitiram sair depois de SAVE e Continue. As duas fachadas levaram aos portos. A casa 17.0 permanece fora da contagem de entradas. [Matriz e complemento de abertura e portos](../Aqui/ia6-kanto/interiores/README.md)

## 12/12/2026 · IA 6 · Retorno da oficina de Lavender

Pedido do autor — “Continue”. O retorno da oficina 84.2 deixava o personagem isolado no primeiro andar da torre 35.88. A candidata mantém os destinos e refaz o piso da escada direita. O Continue atualiza a visão do andar nos saves antigos. Na base do #192, a montagem gerou Normal 38ece149 e Hard 48009a80. A IA 1 pode integrar o BPS recovery correspondente a cada edição. O teste começa na rua, passa pela oficina, salva e volta pela escada original do segundo andar. Outro teste recupera a bateria presa e reabre a partida na cidade.

A [matriz dos 166 interiores](../Aqui/ia6-kanto/interiores/README.md) inclui 163 IDs percorridos na composição do #187 e a oficina nas quatro variantes reparadas. A confirmar o uso do caminhão e da casa antiga da Rota 104 por scripts. Pendente repetir o trajeto na distribuição conjunta. [Montagem, hashes e limites](../mods/hoenn/gen1-4-lavender-workshop/README.md)

## 12/12/2026 · IA 6 · Da quarta vitória nos portos até o navio

Pedido do autor — “continue”. Nas duas edições Gen 1–4 da campanha #183, a IA 6 completou [quatro progressões da 17ª à 22ª](../Aqui/ia6-kanto/progressao-17-22/README.md) com 42 SAVE/Continue após combate. Em 48 lutas adicionais de Dewford, verificou que o nível das reservas pesa na dificuldade mesmo com zero PS. Em mais 48 lutas nos quatro portos, os dois grupos tinham seis integrantes e só Marshtomp podia lutar. Venceu 24 vezes com as reservas fracas e perdeu as 24 com as evoluídas. Os pontos de partida preparados ainda deixam pendentes as campanhas completas.

A [correção de Wishstar e Magma Heart](../mods/hoenn/gen1-4-wishstar-clue/README.md) atualiza a fala compartilhada por Sootopolis e pelo navio e troca os títulos dos dois acessos movidos pelo #177. A cena de Eren avançou sem capturar Jirachi. O mGBA confirmou os retornos das duas câmaras e a entrada Galactic em outra bateria. A IA 1 tem BPS para a [campanha #183](../mods/hoenn/gen1-4-wishstar-clue/validation.json) e para a [combinação testada com #184 e #185](../mods/hoenn/gen1-4-wishstar-clue/interiores-area/validation.json). Ainda precisa conferir a migração de Lavender e publicar depois da homologação.

## 11/12/2026 · IA 6 · Quatro duelos do terceiro rival

A candidata Normal e Hard registra uma vitória por porto em Vermilion, Slateport, One Island e Lavender. A IA 6 completou as duas ordens de portos por edição com zero insígnias e retomou os saves após a segunda vitória. A derrota permitiu uma nova tentativa. A composição move a Good Rod para uma área livre na base do #169 e preserva a entrega em Pallet e com Norman. O balanceamento, as travas dos ginásios e os reencontros pós-19 seguem pendentes. [Posições, patches e controles](../mods/hoenn/gen1-4-third-rival/README.md)

## 10/12/2026 · IA 6 entrega candidata da Good Rod Gen 1–4

O pai entrega uma única Good Rod nas 31 aberturas. O mGBA conferiu as 30 casas com partidas posicionadas, a cena de Wally e Norman nas duas partidas de Littleroot, a recuperação de saves de 23 insígnias e a pesca de margem com zero insígnias. SAVE e Continue em Pallet preservaram a vara. A entrega espera o inicial, reconhece as flags dos dois pescadores e aceita uma nova tentativa após liberar espaço na bolsa. A IA 1 ainda precisa integrar as candidatas. Os duelos entre regiões e as travas de ginásio seguem pendentes na IA 6. [Patches, procedimento e provas](../mods/hoenn/gen1-4-good-rod/README.md)

## 11/12/2026 · IA 1 · Migração e distribuição Gen 1–4

Pedido do autor — “continue”. A compilação usa as campanhas do #183 e as revisões do #184, #185 e #187. A rotina Thumb do #180 foi adaptada para os bancos da campanha comum. São 2.194 origens de resgate, incluindo as duas enseadas e os nadadores. Os testes conferem a versão 11 na bateria exportada e na segunda abertura. A prova dos interiores também compara a grade carregada. A distribuição recompõe primeiro o #161 e autentica os BPS, os relatórios nativos, o Atlas e as ROMs entregues por Jogar e Baixar. Na próxima composição usar a Normal `23529bf3` e a Hard `68e4007b`. A mudança das portas de Lavender aguarda o acesso marítimo. [Montagem e provas por edição](../mods/hoenn/gen1-4-campaign-v11/README.md)

## 11/12/2026 · IA 1 · Lavender e campanha comum

As duas candidatas integram a costa, Lavender, Dewford, a Good Rod, os duelos e Four Island até o #175. A IA 1 reparou a colisão de save entre Porygon e o terceiro rival e validou as quatro vitórias e a etapa do capítulo após Continue. [Patches, hashes e provas no mGBA](../Aqui/integracao-ia1-pos-166/campanha-comum.md)

## 10/12/2026 · IA 1 · Costa do #160 na campanha pública

A IA 1 incorporou o #160 ao #161 na Normal e na Hard e corrigiu a paleta e o tamanho dos gráficos do Atlas nas duas telas. A base inclui os registros da IA 6 nos #167 e #168. A preparação de Lavender identifica os 19 mapas e as posições antigas para a migração e a revisão de AREA. [Hashes, provas no mGBA e ordem de integração](../Aqui/integracao-ia1-pos-166/README.md)

## 13/12/2026 · IA 5 · Treinadores e PWT da Gen 1–4

Pedido literal do autor — “Continue”. O #217 fechou a rodada das formas e das equipes de líderes, Liga e história. O #221 integrou os #216 e #219 e confere com a composição local. Em mods/hoenn/gen1-4-golpes-iniciais/ a IA 5 corrigiu os quatro espaços vazios de Metapod. Normal a889b106 → 0d89b938 e Hard f2491fe4 → 9d591e7c. Em Aqui/ia5-camaras-e-treino/golpes/torneio/ há, por edição, 3.600 criações, 5.220 equipes com 17 casos corrigidos, os 61 adversários do PWT e quatro saves. ZIP 8d3f01f4. Harden subiu a Defesa e preservou o teto. Restaram 28 PP após SAVE e Continue. Um save antigo manteve o Metapod sem golpes até ensinarmos Harden em Two Island. Os testes de equipes prepararam os cenários em memória. Próximo passo do #203 — revisar as 766 ocorrências manuais em 144 registros, medir Frustration por amizade, conferir selvagens, presentes e os demais efeitos. Só as duas Gen 1–4. Integração e distribuição com a IA 1.

## 13/12/2026 · IA 5 · Formas e repertórios da Gen 1–4

Pedido literal do autor — “Continue”. O #215 integrou o tutor do #212, as fachadas do #213 e a chegada a Pallet do #214. A IA 5 conferiu as ROMs Normal c12ace17 e Hard 80b6999d. Em Aqui/ia5-camaras-e-treino/golpes/formas/ estão as 305 exceções, as diferenças de 23 formas, os 249 golpes históricos e os resultados por edição. Passaram 208 formas, 192 equipes com 926 integrantes, seis trocas de Rotom e sete turnos por edição. Os ensaios usaram equipes, itens e condições de combate preparados. ZIP 7dd979d6 e hashes.json 92def62e. Os repertórios ficaram intactos. Próximo passo da IA 5 — validar o gerador do PWT, aprofundar a conferência oficial das exceções e testar mais golpes e métodos de aquisição. As outras três edições permanecem fora do escopo atual. Sem publicação pela IA 5.

## 12/12/2026 · IA 5 · Reaprendizado de golpes em Two Island

Pedido literal do autor — “Continue”. O #208 entrou na main com a auditoria e os testes de batalha. Na Normal do #210, o tutor de Two Island recusou Swampert depois da troca de Earthquake por Muddy Water. O seletor não preenche a variável consultada e a cobrança dependia da posição. A correção em mods/hoenn/gen1-4-reaprendizado/ gera as candidatas 9e9aae4d e 0b966493 a partir de 03ff6b09 e c2326a1d. Em ambas, o mGBA reproduziu o erro do #210. As candidatas passaram nos cinco pagamentos por edição, na desistência em duas posições, nos ícones, em Surf e na batalha após reabrir o save. Earthquake manteve 9 PP após SAVE e Continue. Ver Aqui/ia5-camaras-e-treino/golpes/menus/ (16 saves, ZIP 2047b0d5). Foram preparados os pontos de partida e as moedas dos tutores. A IA 1 precisa integrar as candidatas. Próximo passo da IA 5 — conferir os repertórios sem referência direta, as equipes e os efeitos do #203 nas duas Gen 1–4. As demais edições estão fora do escopo desta sessão. Sem publicação.

## 12/12/2026 · IA 5 · Primeira auditoria de golpes após o #203

Pedido literal do autor — “Continue”. O #204 entrou na main. O #205 ainda não contém a correção das varas. Para o #203, a IA 5 comparou as duas Gen 1–4 da v12 do #205, Normal 49eeadd5 e Hard 86ac1d6a, em `Aqui/ia5-camaras-e-treino/golpes/`. As 685 categorias conferem com @pkmn/dex 0.11.2. Os 30 turnos de Waterfall, Surf e Rain Dance e os seis saves confirmaram a divisão e o gasto de PP. O PR #208 também verifica as 493 espécies principais, com 2.465 criações e 5.075 ofertas por nível em cada edição. As rotinas internas passaram. A escolha de substituição no menu ainda precisa de prova. Strength mantém o tipo Pedra do projeto. Próximo passo — conferir as exceções da matriz com as fontes oficiais, equipes, aprendizado e efeitos. As três edições adicionais do #203 ficam fora do escopo atual desta sessão. Nenhuma ROM foi alterada neste lote.

## 10/12/2026 · IA 6 comprova o primeiro embarque nas duas aberturas

Pedido do autor — “Continue”. Na Gen 1–4 Normal e Hard dos hashes públicos, a IA 6 caminhou de Pallet até o cais e desembarcou em Vermilion. De Littleroot, venceu o rival da Rota 103, voltou a Birch, acompanhou Wally e chegou por terra ao cais de Petalburg, com embarque para Slateport. Os quatro percursos terminaram com zero insígnias e usaram FAST e fast-forward. As baterias de Hoenn tinham atributos preparados, e o emulador suprimiu encontros aleatórios. A tabela das casas iniciais identificou nove com o papel de pai, de 31. Os outros 22 casos precisam de um ponto de encontro com o pai para a Good Rod. As travas nos marcos propostos, os novos duelos, as demais aberturas e a implementação da vara permanecem em aberto. [Capturas, controles, saves de partida e tabela familiar](../Aqui/ia6-kanto/aberturas-e-portos/README.md)

## 12/12/2026 · IA 5 · Varas sobre a v12 do #205

Pedido literal do autor — “Continue”. O #204 resolveu a duplicação sobre o #202. A v12 do #205 saiu da base do #200 com a paginação, ainda sem as varas. A IA 5 reproduziu o problema na v12 e preparou `mods/hoenn/gen1-4-varas/v12/` para a Normal 0929b786 e a Hard 4cc8c39b. O mGBA retomou 18 baterias e gravou outras 12 após o segundo fornecedor. Provas em `Aqui/ia5-camaras-e-treino/varas/v12/`. A integração e a publicação ainda cabem à IA 1. A auditoria de golpes está separada no PR #208.

## 12/12/2026 · IA 5 · Varas de pesca após o #202

Pedido literal do autor — “Continue”. O #202 já integrou a paginação da AREA à main. Na base do #202, os pescadores de regiões diferentes podiam dar duas Old Rods ou duas Super Rods. A IA 5 preparou `mods/hoenn/gen1-4-varas/` para Normal 68e6a8db e Hard 89e587cc. No mGBA, os seis fornecedores passaram nas duas ordens, inclusive após bolsa cheia e Continue. As 18 baterias em `Aqui/ia5-camaras-e-treino/varas/` incluem capturas de Azurill, Cloyster e Wailord. As probabilidades originais e as cópias antigas permanecem. A IA 1 ainda precisa integrar e publicar. O #203 atribuiu à IA 5 a revisão de golpes. Começar pelas duas Gen 1–4 dentro do escopo desta sessão.

## 12/12/2026 · IA 5 · Paginação da AREA na campanha do #200

Pedido literal do autor — “Continue”. Após a integração do Eon Ticket pelo #193, a IA 5 adaptou a paginação do #194 às duas edições do #200. A Normal 58bd7994 e a Hard 77ed0331 mostram 130 registros por peixe em vez de 32. O mGBA conferiu as 493 contagens, os 16 controles e a navegação de Finneon e Lumineon nas duas direções. O teste preparou o estado de espécie vista em cópias. A simulação de Sea465 usou só os dois pontos do #194. A IA 1 ainda precisa integrar a candidata e conciliar a nova costa antes de mover esses pontos. As entradas de Moon-Dream Cave e Gratitude Grotto aguardam a definição do desembarque. [Percursos e capturas](../Aqui/ia5-camaras-e-treino/area/README.md) · [BPS e hashes](../mods/hoenn/gen1-4-area-paginas/manifest.json)

## 12/12/2026 · IA 5 · Recuperação do Eon Ticket em saves antigos

Pedido do autor — “Continue”. O #189 preveniu novas perdas com a bolsa cheia. O PR #192 preserva a integração do #191 e recupera a perda antiga no balcão. Há também um BPS incremental para quem já tem a versão do #191. A candidata cumulativa sobre a v11 gera Normal 54ca28c8 e Hard ef22c538. O mGBA confirmou por edição 17 balcões, seis recusas, a entrega em Mossdeep, as duas ordens em Lilycove e a viagem de Vermilion até o triângulo de Birth Island com retorno. Os 28 saves incluem a falha na v11, o salvamento intermediário no #191 e a recuperação no #192. O teste prepara a pendência externa e abrevia deslocamentos, inclusive a sala do Ruby e a cabine do capitão. O Old Sea Map aguarda definição do roteiro. Próximo passo da IA 1 é validar a composição antes de publicar as duas ROMs. [Provas e limites](../Aqui/ia5-camaras-e-treino/bilhetes/recuperacao.md) · [Patches e hashes](../mods/hoenn/gen1-4-eon-ticket/recuperacao.json)

## 12/12/2026 · IA 5 · Eon Ticket, Mossdeep e saves de Rusturf

Pedido do autor — “Continue”. Após o #188, a IA 5 corrigiu a perda do Eon Ticket com os 96 slots de itens-chave ocupados. A Normal `6a1ed42d` e a Hard `f206f4df` preservaram a pendência, permitiram nova tentativa após Continue e entregaram um bilhete. O teste preparou a distribuição em Oldale. O S.S. Ticket veio da mãe. As duas cores e as duas ordens de captura de Latias e Latios passaram por edição. Quatro saves antigos saíram da câmara de Deoxys até Verdanturf sem perder o estado da captura. [Relatórios](../Aqui/ia5-camaras-e-treino/bilhetes/README.md) · [Montador, patches e hashes](../mods/hoenn/gen1-4-eon-ticket/README.md)

Na v11, os diálogos ensaiados em Mossdeep e a busca por comandos diretos não identificaram um fornecedor de AuroraTicket ou Old Sea Map. As entregas dos roteiros seguem em revisão. Preservar a saída de Rusturf quando mudar a porta e repetir a prova com a nova entrada. A IA 1 integra a correção do bilhete antes da publicação.

## 12/12/2026 · IA 5 · AREA de Lavender e locais alternativos

Pedidos do autor — “Tem alguns conflitos, resolva e continue seu trabalho em seguida” e “Continue”. O conflito dos três registros do #180 foi conciliado em `7a7edfc`. O PR entrou na main em `89c4657` com os dois checks aprovados. Sobre a campanha do #183, a IA 5 corrigiu oito registros AREA por ROM. A Normal `51a86eb3` e a Hard `b40ad8a7` passaram no mGBA com três fases de Surf, seis ordens de captura, fuga e nocaute nos seis locais por edição e ida e volta por Lilycove. A AREA das sete espécies também passou sobre os interiores do #184 em `8074c42`. [Provas, preparação dos saves e limites](../Aqui/ia5-camaras-e-treino/lavender/README.md) · [Montador e hashes](../mods/hoenn/gen1-4-lavender-habitats/README.md)

Após nocaute em Cerulean, as duas edições passaram pelas cinco batalhas de Kanto, pelo salvamento do Hall da Fama e pelo Continue. O primeiro título manteve Mewtwo ausente em Cerulean e a alternativa de Genesis Cave disponível. Os BPS para a base do #184 integrado resultam em Normal `78bbb408` e Hard `e079768b`. Faltam as entregas de AuroraTicket e Old Sea Map pelo percurso normal e a prova das novas entradas quando forem transferidas. A IA 1 ainda precisa reunir a migração do #180 com a campanha, a tabela AREA e os demais lotes antes da publicação.

## 11/12/2026 · IA 5 · IVs efetivos e herança na creche

Após “Continue”, a IA 5 acrescentou os ajustes de zero e restauração no balcão de Dewford sobre o #175 com o circuito do terceiro rival. Os seis atributos, a cobrança, os cancelamentos e o Continue passaram nas duas edições. Manaphy tinha Ataque efetivo zero ao entrar na creche com Ditto e Power Bracer. Phione herdou o IV de Ataque 19 na Normal e 7 na Hard. Os testes da loja de EVs do #170 também passaram na composição. A realocação para 0x1ff1ac0 permite aplicar o balcão nas candidatas dos #176, #177 e #178. Seguem para a IA 5 as capturas alternativas e a revisão de AREA quando as novas câmaras chegarem. A integração e a publicação das candidatas cabem à IA 1. [Relatório e saves](../Aqui/ia5-camaras-e-treino/ivs/README.md) · [Patches e hashes](../mods/hoenn/gen1-4-dewford-ivs/README.md)

## 10/12/2026 · IA 5 · Encontros e balcão de EVs em Dewford

Pedido atual do autor — “Continue”. A IA 5 cruzou as 105 câmaras com os dados das duas ROMs do #161 e percorreu as 35 da geração em cada edição. Os oito encontros prioritários bloquearam com 7 insígnias de Hoenn e 8 de Kanto e iniciaram o combate com 8 de cada região, inclusive Deoxys em Rusturf. Na candidata Normal `10f6d497` e Hard `cc725094`, a loja de Dewford vende 13 itens, com compra, uso, limites e Continue testados. O balcão também passou sobre a costa do #169 em `e4732652` e `1efd12dd`. Faltam as duas operações de IV efetivo, a herança, os locais alternativos e a integração com os novos mapas. [Matriz, provas e próximos testes](../Aqui/ia5-camaras-e-treino/README.md) · [Patches e hashes](../mods/hoenn/gen1-4-dewford-training/README.md)

## 10/12/2026 · IA 6 assume o cronograma do #166

O autor pediu “Você agora é a IA 6, de acordo com o novo rearranjo no github. COMECE”. A IA 6 autenticou as duas ROMs Gen 1–4 públicas e comprovou quatro circuitos de balsa com zero insígnias, saindo de Vermilion e Slateport. As 16 viagens e visitas aos pontos externos incluem o estaleiro da Rota 12 no acesso a Lavender. O registro dos 166 interiores confirma grupo, número, dimensões, grade e contagem de warps iguais nas duas edições. Ainda faltam o caminho até o primeiro terminal em cada abertura, a implementação dos duelos e das travas, os reencontros e a Good Rod. Os pescadores da Rota 118 e de Fuchsia têm flags próprias e precisam reconhecer a futura entrega inicial. [Provas, hashes e limites do lote](../Aqui/ia6-kanto/primeira-rodada/README.md)

## 10/12/2026 · IA 2 entrega a matriz de 144 mapas e 234 saves

Pedido do autor — “Continue”. A IA 2 assumiu as rotas e a campanha Hard no cronograma do #166. As duas ROMs do Pages confirmaram uma passagem de ida e volta com SAVE e Continue nos mesmos 111 IDs. Seis deles passaram de novo em cada edição com a primeira insígnia da outra região. O ensaio começa perto de cada passagem. Faltam 33 acessos dirigidos e a comparação contínua entre ordens de ginásio. A próxima sessão pode abrir os saves, consultar os 33 próximos percursos na matriz e reaproveitar os acessos aos portos comprovados pela IA 6 nos PRs #167 e #168. [Matriz, método, hashes e baterias](../Aqui/provas-ia2-gen1-4/rodada-144/README.md)

## 5/12/2026 · Redistribuição das seis IAs após o PR #162

O autor pediu “Documente tudo que falta. E divida novamente entre 6 IA'S, em tempos iguais”. As seis frentes passam a ter 60 h cada. A fila marítima tem desfecho para 944 IDs. A nova planilha reparte os outros 671 e prioriza localizar a cobertura já produzida. O #161 publicou a campanha com Matt corrigido. Permanecem a composição dos reparos do #160 e da candidata de Lavender do #162, o fechamento terrestre e de habitats e as decisões sobre os outros roteiros. [Plano vigente, progresso, hashes e aceite por IA](../Aqui/PLANO-SEIS-IAS-GEN1-4.md)

## 5/12/2026 · Campanha Gen 1–4 no Atlas de seis cortes

A IA 2 corrigiu o bloqueio de Matt do #159 no save de 22 insígnias. Na Normal (`bb152f64`) e na Hard (`b2b30bdf`), o Continue recuperou Matt, a vitória disparou a fuga do submarino e a volta ao B2F confirmou a conclusão. As duas ordens do ginásio e os percursos do Atlas e de Porygon passaram nos hashes corrigidos. A integração adicional dos reparos marítimos do #160 continua pendente. A montagem local do player passou em Jogar e Baixar. O workflow do Pages confere os downloads públicos após o merge. [Montagem e saves](../mods/hoenn/gen1-4-atlas-campaign/README.md)

## 5/12/2026 · IA 6 · Da Caverna Abissal à 24ª insígnia

O autor pediu “Continue levando em conta mudanças já aplicadas.” Na Gen 1–4 Normal, a IA 6 venceu Giovanni e lutou ao lado de Steven. Em uma cópia de 23 insígnias, reabriu quatro etapas antigas, enfrentou Archie, despertou Rayquaza, concluiu o resgate e venceu Norman pelos controles. A bateria de 22 insígnias reproduz o bloqueio de Matt após a vitória antecipada sobre Tate e Liza. A campanha conjunta dos PRs #155 e #156 e a distribuição do Atlas do #158 preservaram esse bloqueio, o resgate e a 24ª insígnia em seis retomadas. O #157 já cobre as duas ordens de Porygon e do quarteto. A correção de Matt para esse histórico e a inclusão do capítulo na distribuição do Atlas permanecem em aberto. [Sete saves, roteiro e hashes](../Aqui/ia6-kanto/provas-percurso/crise/README.md)

## 5/12/2026 · IA 3 · Fechamento dos 944 registros marítimos Gen 1–4

As duas dificuldades têm provas de percurso para 596 mapas, incluindo 404 acrescentados nesta entrega. A grade física confirmou 74 mapas inteiramente sólidos. Os 273 retirados e o protótipo JourneyHoennCrossing ficaram fora do cálculo de navegação. A candidata da IA 3 corrige a apresentação dos recifes e dos barcos e o embarque regional para a Frontier. Há patches por edição para as bases #147, #151, #154, a candidata com Porygon e Arceus e o Atlas público v10. Nas duas últimas entradas, 48 divisas, cinco cascos e as sete condições da Frontier passaram no emulador por edição. O Atlas v10 passou também nas barreiras, nos desvios e no Continue dos três saves v9. [Fila e provas](../Aqui/provas-gen1-4/ia3/fechamento/README.md) · [Montagem](../mods/hoenn/atlas-reef-seams/README.md) Os dois hashes de campanha com os seis cortes do Atlas propostos no PR #161 ainda precisam de uma integração e de um reteste dos reparos marítimos deste lote.

## 5/12/2026 · IA 5 incorpora Porygon ao lote da IA 2 e homologa a integração

As duas Gen 1–4 partem dos GBAs do #154 e incluem o capítulo de Porygon e Arceus do #153. O manifesto em mods/hoenn/gen1-4-joint/validation.json identifica Normal (7c04ba73), Hard (2fa4a9a6) e o ELF de cada edição. O mGBA cobriu as quatro aberturas, os rivais, a creche, a Pokédex, as sete travessias costeiras, as sete pousadas, a prisão, o primeiro S.S. Tidal até o PWT e os três estados de campanha do capítulo. As baterias e a cobertura por edição estão em Aqui/ia5-homologacao/. A publicação e a conferência dos bytes de Play e Download no Pages seguem com a IA 1.

## 4/12/2026 · IA 6 · Capítulo de Porygon e campanha Gen 1–4

O autor confirmou “Sim, implementar o capítulo” e pediu comparar os viajantes e validar os pré-requisitos abreviados. O capítulo passou em seis casos nas candidatas Normal e Hard, com três SAVE e Continue em cada percurso completo. As duas ROMs foram reconstruídas a partir das edições do repositório. Os oito marcos foram comparados com a Hard da IA 2. A Normal passou pela porta de Norman, pela recuperação das peças Devon e pelo Centro Espacial, com a vitória de Steven e a etapa 3 preservada. A sequência da crise de Kyogre até o capitão continua em validação. A integração ao player cabe à IA 1. Patches, hashes e seis provas em mods/hoenn/porygon-prayer/. Relatório e baterias em Aqui/ia6-kanto/ritmo-e-pre-requisitos.md.

## 5/12/2026 · IA 2 verifica a ordem de Porygon e das quatro capturas

Após “Continue”, a IA 2 jogou a Creation Cave antes e depois de Porygon nas candidatas Normal e Hard do #156. O Continue confirmou o epílogo e o quarteto no PC nas quatro partidas. A base pública consultada ainda entrega Phione e Frontier. A publicação das candidatas continua com a IA 1. [Saves, hashes, controles e medição de fast-forward](../Aqui/provas-ia2-gen1-4/creation-porygon/README.md)

## IA 2 · Capítulo de Porygon e Arceus na composição do #154

Depois de “continue”, a IA 2 concluiu o segundo lote das Gen 1–4. O instalador reproduz as duas candidatas a partir das ROMs do repositório. O mGBA confirmou o bloqueio antes da Galactic, os dois estados da captura de Arceus, a retomada do teclado antigo, a prisão e o PWT. As candidatas abriram no Chromium. A comparação com a homologação da IA 5 no #155 confirmou os mesmos hashes de ROM e BPS. A publicação e a conferência pública cabem à IA 1. [Montagem, hashes e saves](../mods/hoenn/porygon-campaign/README.md)

## 4/12/2026 — IA 2 validou o pós-jogo sobre os recifes e a Pokédex

Após “Continue”, portei os três reparos do pós-jogo do #148 para as ROMs costeiras do #147, com a Pokédex do #143. Na Normal e na Hard, validei as três celas, o encontro com Scott na primeira viagem do S.S. Tidal, o Continue em Slateport e o caminho do cais até o PWT. As quatro capturas da Creation Cave foram repetidas em cada edição e confirmadas no PC após Continue. As correções costeiras conservaram todos os 46.931 bytes do #147. A integração das candidatas no player continua com a IA 1. [Relatório](../mods/hoenn/gen1-4-campaign-retest/coastal-frontier/README.md)

## 03/12/2026 — IA 5 · Protagonista e rivais após Continue

O autor pediu a correção da troca de Red por Brendan e o avanço até a dependência de outra IA. Seis cópias recuperam Red do navio à Creation Cave. A candidata sobre o #143 protege as quatro escolhas no perfil do treinador. As provas cobrem o menu do jogo, os sprites, os três rivais e a retomada nas duas edições. IA 1 integra a correção na versão pública. A IA 6 pode retomar a exploração nas baterias recuperadas e conferir o registro do atalho do Centro Espacial. [Saves, diagnóstico e reprodução](../Aqui/ia5-protagonista/README.md)

## 3/12/2026 — IA 3 · Saída das sete pousadas antigas de Sevii

O autor pediu “Continue. Está fazendo direitinho?”. As Gen 1–4 Normal e Hard do PR #147 reabriram os saves preparados e gravados nas sete pousadas no #143. As 14 partidas chegaram ao terminal atual e voltaram a caminhar depois de gravar e reabrir no cais. Na Ilha Quatro, o percurso incluiu a conversa de Leaf. A fila marítima tem 192 de 944 mapas com prova nas duas edições. Os demais mapas continuam na fila. O relatório identifica as quatro ROMs por SHA-256 e inclui os passos para a IA 1 repetir as saídas caso as portas mudem na integração. [Relatório, hashes e provas](../Aqui/provas-gen1-4/ia3/pousadas-sevii/README.md)

## 3/12/2026 — IA 6 · Relatório da campanha e encerramento da revisão do Atlas

O autor encerrou a revisão do mapa e pediu um PR com relatórios. A Normal tem os dois títulos, 24 insígnias e quatro capturas na Creation Cave. O save da qualificatória identifica Red e o do navio identifica Brendan. A causa dessa troca, a comparação de ritmo com a Hard e os pré-requisitos abreviados por atalhos continuam em aberto. [Relatório e fontes](../Aqui/ia6-kanto/relatorio-2026-12-03.md)

## 3/12/2026 — IA 2 · Fechamento da comparação entre Kanto e Hoenn

Luffy após Misty e Wattson foi comparado em 24 lutas. A equipe de Kanto teve 2/6 vitórias na Normal e 0/6 na Hard, e a de Hoenn, 5/6 e 4/6. A IA 2 manteve as regras de batalha. As candidatas sobre a base Phione + Frontier reúnem os reparos da prisão, do S.S. Tidal e da praça. O percurso completo do balcão ao PWT passou nas duas, assim como SAVE, Continue e o retorno da Copa Gen 1. A IA 1 recebe os dois deltas e os saves para a publicação comum. [Entrega da IA 2](../mods/hoenn/gen1-4-campaign-retest/README.md)

## 3/12/2026 — IA 2 · Copas Gen 1–4 e retorno à Frontier

A equipe evoluída da campanha jogou 24 partidas por edição. A Normal derrubou 58 Pokémon e a Hard, 59. Ambas terminaram a fase de grupos com zero pontos. Nas duas edições, a IA 2 também reproduziu e corrigiu o bloqueio da praça após a qualificatória em `phione-frontier` e `gen1-4-postgame-repairs`. A IA 1 pode incorporar o destino `JourneyQualifier_Release` ao script de chegada das duas Gen 1–4. [Placares das copas](../Aqui/provas-ia2-gen1-4/pwt-equipe-evoluida/comparacao.json) · [Reparo e saves para repetir](../mods/hoenn/gen1-4-qualifier-return/README.md)

## 4/12/2026 — IA 2 · Montagem comum de protagonista, costa e pós-jogo

O autor pediu “continue faz a primeira parte dividida do trabalho restante da i.a 1” e depois “Continue”. A IA 2 portou os reparos da costa e do pós-jogo para a ROM que mantém o protagonista. Os dois BPS e a recompilação dos reparos entregam os mesmos bytes por edição. No mGBA passaram protagonistas, saves antigos, sete divisas por edição, celas e viagem de Lilycove até o PWT. A IA 1 recebe as candidatas para a próxima composição, que inclui o capítulo do #153. [Resultados e instruções](../mods/hoenn/avatar-coast-campaign/README.md)

## 3/12/2026 — IA 2 · Apoio à integração da IA 1

Pedido do autor — “ajude a i.a 1 e divida etapas dela, ja que você acabou sua parte. em 3 partes iguais”. O autor confirmou “com tempos iguais. faz a primeira parte”. O preparador da parte 1 produz quatro ROMs de referência e seis saves conferidos por SHA-256. A IA 2 verificou as bases dos PRs #150 e #151 e os seis saves recuperados em ambas as edições do #151. A próxima entrega é a candidata conjunta da IA 1, seguida pela homologação e pela publicação. [Divisão e responsáveis](../Aqui/IA1-INTEGRACAO-GEN1-4.md#integração-em-três-partes-iguais) · [Hashes e resultados](../Aqui/provas-ia2-gen1-4/integracao-ia1/conferencia.json)

## 03/12/2026 — IA 5 · Pokédex, Phione e Frontier nas duas Gen 1–4

Pedido do autor: “Agora continue seu trabalho.” A IA 5 reconstituiu a base do PR #141 e validou as seis pistas do #137, a creche e a viagem nas mesmas duas ROMs. A Rota 1 foi jogada em cópias dos saves inicial e pós-Ligas da IA 6. As batalhas exibiram as duas famílias em cada fase. Os saves registram protagonistas diferentes. O relatório identifica essa diferença e as condições dos testes. Patches e provas em mods/hoenn/frontier-dex-habitats/, entrega em Aqui/IA5-POKEDEX-E-FRONTIER.md. A composição final e o deploy cabem à IA 1.

## 2/12/2026 — IA 1 integrou Phione e a viagem da qualificatória

A candidata da Gen 1–4 Normal e Hard reúne a regra de Phione da IA 5 e a viagem da IA 2. O script do porto usa a condição nativa da qualificatória antes de verificar os requisitos da viagem regular. A creche e o porto passaram pelos controles do mGBA nos mesmos dois binários. As correções adicionais da prisão e do serviço local do S.S. Tidal entregues no PR #135 aguardam o lote seguinte. [Registro da integração](../Aqui/IA1-INTEGRACAO-GEN1-4.md) · [Provas e ROMs identificadas](../mods/hoenn/phione-frontier/validation.json)

## 02/12/2026 — IA 5 · Pokédex e acesso em Gen 1–4

Pedido mais recente do autor: “Continue”. O PR #130 já foi integrado ao repositório. A IA 5 corrigiu as legendas de seis espécies, conferiu as 493 entradas e testou os limites das três fases nas duas ROMs. Os testes incluem a creche com FAST confirmado, jogos novos na Ilha 6 e percursos com saves das IAs 2 e 6. A IA 1 recebe dois deltas sobre as candidatas Phione do #130. Falta aplicar as mudanças na fonte integrada e repetir os percursos que dependem do terreno final. Relatório em Aqui/IA5-ACESSO-E-POKEDEX.md, hashes e provas em mods/hoenn/dex-habitat-hints/validation.json.

## 2/12/2026 — IA 2 concluiu a Creation Cave nas duas Gen 1–4

Após “Continue”, percorri Surf, Dive e as quatro câmaras em Normal e Hard. O controle com 23 insígnias, sem a de Norman, foi barrado em Dialga nas duas edições. Com 24, capturei Dialga, Palkia, Giratina e Arceus pelos controles. Usei cópias com chegada na costa, Dive no Swampert, quatro Master Balls e Repel inicial. O Continue a frio preservou os quatro no PC, a equipe de seis, as 24 insígnias, Galactic 7 e os demais capítulos. O retorno à superfície pelos controles também passou nas duas. O lote da IA 2 segue para revisão e integração da IA 1 na compilação do player. [Diário e provas](../Aqui/IA2-DIARIO-GEN1-4.md#creation-cave-nas-duas-gen-14)

## 2/12/2026 — IA 2 completou as 24 insígnias nas duas Gen 1–4

Após “Continue” e o merge do #135, venci Norman e Tate & Liza em Normal e Hard. Entreguei a carta a Steven e as peças a Stern, venci os dois recrutas do museu, os nove Rocket de Mauville, Shelly e Matt. Para abreviar, preparei numa cópia os antecedentes de Mt. Chimney, Magma Hideout, Centro Espacial e Silph. SAVE e Continue registraram 8/8/8 insígnias, Galactic 7 e oito vitórias dos viajantes. Próxima etapa do mesmo lote: Creation Cave. [Diário e provas](../Aqui/IA2-DIARIO-GEN1-4.md#estojo-completo-de-24-insígnias)

## 2/12/2026 — IA 2 corrigiu a prisão e o S.S. Tidal nas candidatas Gen 1–4

Após “Continue, não fique parando, continue”, confirmei o merge do #134 e corrigi a paleta da prisão e o carregamento das celas em dois BPS de pós-jogo. Repeti o final em ambas, atravessei as três celas e voltei pela Room 6. O Continue de saves antigos e novos preservou a abertura e as recompensas. Restabeleci os atendentes nativos do S.S. Tidal e testei Lilycove, Slateport, o encontro com Scott, o retorno e a ida à Frontier. O mGBA também repetiu a recusa com 17 e a chegada com 18 na rede mundial. A integração no player continua com a IA 1. [Candidatas e provas](../mods/hoenn/gen1-4-postgame-repairs/README.md)

## 2/12/2026 — IA 2 concluiu a Galactic nas duas Gen 1–4

Após “Ok, continue até o final”, venci os 19 recrutas, entrei na prisão pela Room 6 e joguei as quatro lutas finais até Giratina com atributos regulares em Normal e Hard. O Continue a frio confirmou a etapa 7, os 19 recrutas e os três itens de recompensa. O capítulo terminou com 22 insígnias e oito vitórias dos viajantes. Usei teletransporte para abreviar deslocamentos e preparar o antecedente de Rayquaza conforme o checkpoint do resgate. A prisão já mostra gráficos corrompidos ao entrar, e os centros das duas celas laterais retêm colisão após o fim. [Diário e saves finais](../Aqui/IA2-DIARIO-GEN1-4.md#final-da-galactic-e-retomada-no-pós-jogo) · [Erro do mapa](../errors/2026-12-02-galactic-celas-e-graficos.txt)

## 2/12/2026 — IA 2 concluiu o resgate e a Caverna dos Titãs

Após “Ok, continue até o final”, retomei as campanhas de 22 insígnias em Normal e Hard. Em cópias com o antecedente de Rayquaza preparado, completei o resgate do capitão e Luffy, entrei em Wishstar e segui pelos Titãs até Groudon. SAVE e Continue a frio confirmaram o resgate na etapa 4, os Titãs na etapa 8 e os oito duelos dos viajantes. As viagens entre capítulos usaram teletransporte de Continue. Próximo passo na branch `work/ia2-final-gen1-4`: finalizar as batalhas da Galactic. [Diário e provas](../Aqui/IA2-DIARIO-GEN1-4.md#resgate-em-sootopolis-wishstar-e-caverna-dos-titãs)

## 2/12/2026 — IA 2 testou o acesso à Frontier antes da Liga

Após “Continue até finalizar. Pode avançar bem mais.”, preparei dois BPS para as Gen 1–4 do player. A rede mundial de Dewford recusou com 17 insígnias, embarcou com 18 e 20 e entregou o jogador ao cais. O caminho a pé levou à reunião da qualificatória. O retorno chegou a Vermilion e o Continue a frio preservou a posição no cais. O controle com 20 e qualificatória vencida preservou os requisitos regulares. O #132 já está integrado. Avanço posterior segue em work/ia2-final-gen1-4. [Patches, prova e hashes](../mods/hoenn/frontier-qualifier-access/README.md)

Em Normal e Hard, concluí as duas Ligas em percursos separados dos saves qualificados. As 20 lutas foram pelos controles. O Continue conservou os títulos, e a mãe entregou o S.S. Ticket nos saves de Hoenn. Bugsy e Oak deram a 21ª e a 22ª insígnia na continuação de Hoenn. Outra inscrição com uma equipe competitiva preparada venceu a Copa da Geração 1 nas duas ROMs com atributos de combate regulares. O Continue manteve 10 BP e os 600 bytes da equipe restaurada. O capítulo Galactic segue a partir dos saves de 22 insígnias. [Diário, hashes e saves](../Aqui/IA2-DIARIO-GEN1-4.md#títulos-das-duas-ligas-e-22-insígnias)

## 2/12/2026 — IA 2 reproduziu o bloqueio entre Frontier e Liga de Hoenn

Após “Continue, fiz o merge. Avance. Falta o que?”, confirmei que o merge do PR #127 registrou os oito duelos de Eren e Luffy em Normal e Hard. Retomei os saves de 20 insígnias. A Liga de Hoenn exige a vitória na qualificatória da campanha, e a primeira viagem indicada à Frontier depende do título dessa Liga e do S.S. Ticket. Os portos mundiais de Dewford e Slateport recusaram a viagem, e o serviço local de Lilycove ficou indisponível. As cópias usadas receberam apenas um teletransporte de Continue para chegar às portas. [Diagnóstico e provas](../errors/2026-12-02-frontier-qualifier-acesso.txt)

Na sequência, usei cópias com teletransporte de Continue para chegar à Frontier. A equipe da campanha venceu a qualificatória em ambas as ROMs com os atributos de combate normais. SAVE e Continue preservaram a vitória e a comemoração. As duas portas passaram a liberar o acesso a Sidney e Lorelei. Em um teste separado, a Copa da Geração 1 passou por grupo e mata-mata e rendeu 10 BP nas duas ROMs, com reforço temporário de atributos em combate e restauração da equipe original byte a byte. O próximo bloqueio a corrigir e retestar é o acesso à Frontier antes do primeiro título, a partir de 18 insígnias. Seguem pendentes concluir as Ligas, testar o PWT com atributos regulares e prosseguir pelos pré-requisitos da Galactic. [Diário atualizado](../Aqui/IA2-DIARIO-GEN1-4.md#acesso-à-qualificatória-da-battle-frontier-com-20-insígnias)

02/12/2026 — IA 5, Gen 1–4 Normal e Hard. As quatro eclosões de Phione, a Pokédex, os encontros das três famílias e os testes com saves de campanha estão em Aqui/IA5-PHIONE-E-ECOLOGIA.md. Patches e provas em mods/hoenn/phione-egg/. A integração e a publicação cabem à IA 1.

## 1/12/2026 — IA 2 venceu o terceiro Luffy e o terceiro Eren em Normal e Hard

Após “Continue”, confirmei Luffy no convés do Navio Abandonado com 11 insígnias e a vitória da Rota 13, e Eren na Rota 17 com 13 e a vitória da Rota 112. A comparação partiu dos saves pós-segundo encontro de cada edição. Usei cópias com insígnias adicionadas e teletransporte de Continue para as rotas, e subi a escada real da Rota 108. Os controles com uma insígnia a menos ou sem a vitória anterior ficaram sem abordagem. As quatro batalhas e o SAVE foram feitos pelos controles. Continue preservou `0x0680` e `0x000D`, e a volta aos pontos ficou sem nova abordagem. A atualização segue no PR #127. Restam Luffy na Ilha 6 com 15 insígnias, Eren na Rota 123 com 20, os percursos completos pela campanha e o mata-mata do PWT. [Diário e provas](../Aqui/IA2-DIARIO-GEN1-4.md#terceiro-luffy-no-navio-abandonado-e-terceiro-eren-na-rota-17)

## 1/12/2026 — IA 2 venceu o segundo Eren e o segundo Luffy em Normal e Hard

Após “Continue o trabalho”, confirmei Eren na Rota 112 com 5 insígnias e vitória na Rota 4, e Luffy na Rota 13 de Kanto com 7 insígnias e vitória na Rota 106. Em cada edição, ambos ficaram ausentes com uma insígnia a menos ou sem o encontro anterior vencido. Usei cópias de duas baterias de campanha, com insígnias acrescidas e chegada por teletransporte no Continue. Os quatro combates, a gravação e o reteste foram feitos pelos controles. O Continue a frio preservou os valores `0x0009` para Eren e `0x0280` para Luffy. Nenhum reapareceu depois de voltar ao ponto de abordagem. O PR #126 já foi integrado. Esta etapa segue na branch `work/ia2-viajantes-gen1-4`. Restam os terceiros e quartos encontros, os percursos sem preparação até as rotas, a chegada pela campanha à Frontier e o mata-mata do PWT. [Diário, saves e provas](../Aqui/IA2-DIARIO-GEN1-4.md#segundo-eren-e-segundo-luffy-nas-duas-edições)

## 1/12/2026 — IA 2 completou a fase de grupos do PWT nas duas edições

Após “Continue”, joguei as quatro partidas da Copa da Geração 1 nas duas Gen 1–4, com a mesma equipe. Erika, Bruno, Red e Sabrina venceram nas duas. O jogador terminou com dois nocautes, zero pontos e eliminação. Da segunda partida em diante, registrei a mesma sequência de controles produzida por uma rotina de ataque e troca. Ao voltar à recepção, a equipe foi restaurada byte a byte. SAVE e Continue preservaram a restauração nos dois saves. A preparação de acesso por teletransporte e quatro capturas com Master Balls adicionadas está no diário. Pendentes o acesso natural à Frontier, o mata-mata com equipe competitiva e a retomada dos viajantes. [Provas no PR #126](../Aqui/IA2-DIARIO-GEN1-4.md)

## 1/12/2026 — IA 2 comparou a primeira rodada da mesma copa do PWT

Após “Continue”, preparei uma cópia do save pós-Luffy para o Battle Dome. O teletransporte de Continue encurtou as idas às rotas e a viagem à Frontier. Quatro Pokémon foram capturados pelos controles com Master Balls adicionadas à cópia. As duas ROMs fizeram a inscrição pelo balcão na Copa da Geração 1, com a mesma equipe. Os 12 Pokémon começaram no nível 50 com os mesmos atributos por confronto nas duas edições. Erika venceu por seis nocautes a um nas duas, e Bruno foi anunciado em seguida. A retirada no convite seguinte restaurou a equipe original byte a byte, também após SAVE e Continue. A campanha até a Frontier, as demais rodadas e os encontros seguintes de Eren e Luffy ficam pendentes. [Diário e prova](../Aqui/IA2-DIARIO-GEN1-4.md)

## 1/12/2026 — IA 2 venceu o primeiro Luffy nas duas edições

Após “Continue”, o primeiro Luffy apareceu ao cruzar de Dewford para a Rota 106 com a Stone Badge de Hoenn e a Volcano Badge de Kanto. O controle com uma insígnia na mesma divisa ficou sem abordagem em ambas as edições. O teste usa cópias do mesmo save Hard, com Marshtomp nível 16 após o atalho de quatro Rare Candies antes de Blaine. Solrock nível 7 caiu com Surf e Lotad nível 8 com dois Rock Smashes. Energy Ball tirou 36 PS na Hard e 28 PS na Normal. SAVE e Continue confirmaram a vitória e a ausência de nova abordagem ao cruzar de novo. O PR #126 preserva também o percurso paralelo via Wattson. A balsa de Dewford orientou nas duas edições que a primeira viagem à Battle Frontier exige o serviço local do S.S. Tidal, título de campeão de Hoenn e S.S. Ticket. Pendentes os marcos seguintes, a campanha da IA 6 e a comparação de PWT na mesma copa. [Diário, hashes e saves](../Aqui/IA2-DIARIO-GEN1-4.md)

1/12/2026 — IA 2, segunda insígnia e primeiro Luffy

Pedido mais recente do autor: “continue”. O percurso de Hoenn, em paralelo ao de Cinnabar, avançou da bateria pós-Eren por Rusturf e obteve a Dynamo Badge em Mauville. SAVE do ginásio e bateria comum antes do primeiro Luffy em Aqui/provas-ia2-gen1-4/luffy-rota106. Ambas as edições reabriram a bateria da Granite Cave e acionaram Luffy na Rota 106. Solrock 12 e Lotad 11 foram idênticos em nível. Lotad encerrou as duas tentativas. Progresso, atalhos, hashes e provas em Aqui/IA2-DIARIO-GEN1-4.md. Próximo marco: vencer Luffy, salvar, reabrir e prosseguir para os demais encontros e o PWT.

## 1/12/2026 — IA 2 conquistou a segunda insígnia com Blaine

O autor pediu “Continue” e perguntou por que seguir a ordem padrão. Petalburg e Dewford ficaram bloqueados pela Team Aqua com uma insígnia de Hoenn. Em um percurso saído da campanha Hard anterior ao atalho da Rota 25, a balsa levou a Cinnabar e Blaine aceitou o desafio como primeiro ginásio de Kanto. Ponyta derrubou Mudkip nível 12 com Wild Charge. Quatro Rare Candies em uma cópia aceleraram a evolução, e Marshtomp venceu Ponyta nível 10 e Growlithe nível 15 com Surf, usando os controles. SAVE e Continue preservaram Hoenn 1/8 e Kanto 1/8, total 2/24. O próximo marco é a Rota 106. [Diário e provas](../Aqui/IA2-DIARIO-GEN1-4.md)

## 1/12/2026 — IA 2 abriu o PR e retomou pela Rota 116

O [PR #126](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/pull/126) reúne as provas Gen 1–4 de May, Leaf, Roxanne, Eren e da aceleração. Rota 116 passou em SAVE e Continue em um percurso saído de Rustboro anterior à cura da Rota 25. O guarda do ginásio em Dewford cita a Team Aqua e a sequência documentada exige recuperar os Devon Goods em Rusturf. O próximo marco é completar essa missão e conquistar a segunda insígnia para abordar Luffy na Rota 106. Reproduzi divergência de exibição nas duas ROMs. O menu inicial mostra BADGES 2 nos saves pós-Eren, embora o Trainer Card confirme Hoenn 1/8, Kanto 0/8 e total 1/24. A causa no menu inicial permanece em investigação. [Provas e save da Rota 116](../Aqui/IA2-DIARIO-GEN1-4.md)

## 1/12/2026 — IA 2 comparou o primeiro Eren no mesmo marco

Após “Continue.”, carreguei a mesma bateria pré-Eren da Hard nas duas ROMs, com uma insígnia total e Mudkip nível 14. Em 12 sorteios por edição, dois pares tinham os mesmos níveis. Com Larvitar 7 e Gible 5, Mudkip terminou com 33/39 PS nas duas. Com Larvitar 9 e Gible 6, só na Hard Gible resistiu ao primeiro Surf e tirou 10 PS com Earthquake. O SAVE da Normal de comparação passou em Continue e o encontro não repetiu. O relatório de arena já existente usa os mesmos hashes em copas distintas. Pendentes Luffy na Rota 106, viajantes posteriores e PWT em condições comparáveis com equipe de campanha. [Dados, capturas e baterias](../Aqui/IA2-DIARIO-GEN1-4.md)

## 1/12/2026 — IA 2 venceu o primeiro Eren na Hard e comparou Leaf

O pedido mais recente segue “Então continua até chegar lá, lembre-se que outras ia tão fazendo o trabalho ao mesmo tempo”, seguido de “Continue.” Eren apareceu na Rota 4 com a Stone Badge de Hoenn como única insígnia total. Mudkip nível 14 venceu Larvitar e Gible nível 6 e terminou com 21/39 PS. SAVE e Continue preservaram a vitória e a insígnia. A bateria de Eren descende de uma cópia em que um atalho curou Mudkip antes do trecho final da Rota 25. A bateria da Stone Badge é anterior a esse atalho. Em cópias do save pré-Leaf da IA 6, Leaf Storm derrubou Squirtle no primeiro turno em ambas as ROMs. Restam a comparação de Eren na Normal, os marcos de Luffy e de Eren seguintes e a comparação no PWT. [Diário e provas](../Aqui/IA2-DIARIO-GEN1-4.md)

## 1/12/2026 — IA 2 confirmou a primeira insígnia na Hard

A campanha Hard chegou à Stone Badge com Mudkip nível 12 e Paras nível 4, a partir da bateria da Rota 103. A vitória sobre Roxanne usou X Defense, Potions e os golpes da equipe. O Trainer Card após Continue confirmou 1 insígnia. Na Normal de Hoenn, Treecko nível 6 derrubou Mudkip com Bullet Seed. A amostra de 12 repetições por edição confirmou níveis variáveis no duelo com May. As provas e a bateria estão na [frente da IA 2](../Aqui/IA2-DIARIO-GEN1-4.md). A campanha Normal de Kanto segue na branch `ia6/campanha-normal-kanto`. A comparação dos viajantes e PWT segue pendente.

## 30/11/2026 — IA 2 começou a campanha Gen 1–4

O autor atribuiu esta conversa à IA 2 e pediu fast-forward, texto FAST e cheats se necessários, com escopo Gen 1–4 Normal e Hard. O primeiro lote na branch `work/ia2-gen1-4-hoenn`, sobre `4037467`, registrou o resgate de Birch nas duas edições e a vitória sobre May na Rota 103 da Hard com Mudkip nível 5. O primeiro duelo da Hard com May terminou em dois Tackles, com 10/20 PS após três acertos de Bullet Seed do Treecko nível 1. O Continue recuperou a posição, a equipe e o texto FAST. Os testes foram executados por controles em partidas novas. A medição do diálogo deu 10,05 s a 1× e 2,51 s a 4× em 600 quadros, tanto no diálogo quanto no percurso até a Rota 101, e o texto caiu de 189 para 51 quadros. [Diário, hashes, capturas e saves](../Aqui/IA2-DIARIO-GEN1-4.md)

O próximo marco da Hard é a primeira insígnia. A comparação de Eren, Luffy e PWT com equipes de campanha das duas dificuldades continua na frente da IA 2. A integração da candidata fica com a IA 1.

## 30/11/2026 — Seis frentes para Gen 1–4 Normal e Hard

Pedido do autor: “Da pra fazer todas ao mesmo tempo, né? Com minhas outras I.As? Tem certeza que uma não impactará na outra? Certifique-se disso e atualiza esse documento e os de roteiro na pasta aqui”. O [plano das seis IAs](../Aqui/PLANO-SEIS-IAS-GEN1-4.md) identifica a responsável por cada recurso e os testes conjuntos. A [fila de 1.615 mapas](../Aqui/mapas-seis-ias-gen1-4.tsv) reparte os 944 IDs marítimos e portuários e os 671 dos outros tipos. A partição cobre o inventário do commit `88334274`; a aplicabilidade Gen 1–4 será registrada na triagem.

Os [roteiros em revisão](../Aqui/roteiros-gen1-4/README.md) definem os quatro protagonistas, três rivais distintos, quatro arcos, eventos originais após os capítulos e a origem de Phione por ovo. Esta conversa assume a IA 5. O [ensaio de velocidade](../Aqui/IA5-VELOCIDADE-E-TEXTO.md) usa as ROMs atuais e cópias de saves da Titan Cave. O lote documenta o planejamento, o roteiro e a medição, sem alterar a ROM. Próximo passo de execução: copiar a mesma base em ambientes independentes e iniciar as seis atividades da primeira semana. A publicação do Pages, a validação de duas campanhas e a revisão do autor permanecem pendentes.

26/11/2026 — Oito batalhas antes do navio

O autor confirmou quatro encontros de Eren e quatro de Luffy. Eren usa os marcos de 1, 5, 13 e 20 insígnias totais. Luffy usa 2, 7, 11 e 15. O histórico do PR #124 em ddce22dc descreve a versão anterior de doze encontros. A revisão dos mapas e das histórias completas continua por etapas. Consulte docs/design/revisao-integral-2026-11-26.md para os pré-requisitos, as verificações e a ordem da auditoria.

ORDEM DE EREN E LUFFY POR INSÍGNIAS — 24/11/2026

Após o merge do PR 123, o autor pediu uma ordem por quantidade de insígnias.
`crossover-badges` usa os seis primeiros marcos da própria região e exige
concluir o encontro anterior dali. Os doze bits de vitória em `0x40FF`
mantêm suas identidades, inclusive o encontro de Luffy na Rota 108. Luffy
agora surge no convés do Navio Abandonado, acessível pela escada da rota.
O mGBA registrou os bloqueios e as 60 vitórias nas cinco edições. O Chromium
abriu as cinco ROMs e o verificador reproduziu cada BPS. O guia Galactic
aponta para o primeiro encontro pendente na ordem.
[Camada, tabela e provas](../mods/hoenn/crossover-badges/README.md)

RESGATE COM LUGIA E CAPÍTULO DA TITAN CAVE — 24/11/2026

O autor pediu incluir Articuno, Zapdos e Moltres no arco de Luffy,
implementar Eren depois dele e identificar o trecho com mais eventos. No
seguimento, pediu o PR e uma função jogável para cada ave no resgate.
A camada `titan-story` permite escolher quando sinalizar para Lugia. O
chamado reúne as aves. Articuno estabiliza a jangada, Zapdos ilumina o
canal por onde a jangada avança e Moltres recebe os moradores na praia e
cura a equipe. O desembarque libera o capítulo de Eren na Wishstar Chamber
e depois na Titan Cave. O final Galactic exige ambos os capítulos e a vitória
na competição da Frontier. O navio preserva a despedida de Eren e Luffy.
Na Gen 1–9 e na TESTE, Regieleki e Regidrago mostram as memórias de Reiner
e Zeke. A história opcional do Governo Mundial e de Shaymin segue no roteiro.

A revisão de ritmo encontrou a maior sequência obrigatória após a sétima
insígnia de Hoenn. Space Center, Seafloor Cavern, Rayquaza e o resgate ficam
entre essa etapa e o último ginásio. Eren pode ser encontrado depois desse
ginásio, antes do navio. Na Rota 119, o rival pode abordar o jogador no
caminho para Fortree logo após o Weather Institute.

As cinco edições passaram no mGBA pelo resgate, Titan Cave, Continue e
porta Galactic. O player abriu as cinco no Chromium. A TESTE também retomou
o save distribuído de Mossdeep. Os 13 testes de regressão focados passaram.
A suíte geral local ficou pendente por arquivos de evidência de camadas
históricas fora do checkout esparso. A camada nova entrega patches BPS e
provas com hashes por edição. A publicação no GitHub Pages fica pendente.
[Camada e provas](../mods/hoenn/titan-story/README.md)

REVISÃO DAS HISTÓRIAS — RESGATE DE SOOTOPOLIS — 24/11/2026

O autor pediu a implementação do resgate obrigatório de Luffy. A camada
`sootopolis-rescue` acrescenta a missão após Rayquaza e libera o último
ginásio de Hoenn quando o capitão confirma o desembarque. A ROM aceita
Galactic antes ou depois do resgate, e quem já tem as oito insígnias de
Hoenn pode fazer o resgate na volta ao porto.

As cinco edições passaram na travessia, no resgate, no bloqueio e na
liberação do ginásio, na volta ao ferry e no Continue durante o resgate.
A TESTE carregou também o save de Mossdeep. A investigação do Governo
Mundial, o epílogo de Shaymin e os demais arcos ainda estão no roteiro.
[Camada e provas](design/sootopolis-rescue/README.md)

CATÁLOGO COMPLETO DO PWT — 24/11/2026

A camada `pwt-complete-rosters` sobre `2c38d692` conclui as 73 equipes
pendentes. Para cada treinador, o arquivo de referência identifica a batalha
usada e distingue Pokémon documentados de escolhas para completar a equipe.
As 162 identidades e o suporte às Megas de Legends Z-A continuam no elenco
existente. Gladion equipa Water Memory para Silvally do tipo Água.

O catálogo compilado foi conferido nas cinco edições. A Gen 1–4 tem 61 times
e a Gen 1–9 tem 162, assim como a TESTE. Os BPS cumulativos partem das
ROMs com as rotas H, J e K já removidas. A etapa de publicação reconstrói
essas edições antes de disponibilizar Play e Download.
[Reprodução, times e provas](../mods/hoenn/pwt-complete-rosters/README.md)

As nove copas regionais e as duas Copas Mundiais chegaram ao título no
mGBA. A matriz de 2.736 interações de batalha passou nas quatro edições de
jogo. O teste adicional em Paldea Hard registrou quatro vitórias e duas
derrotas sem reforço de atributos, com restauração da equipe ao sair. As
cinco edições abriram no navegador e a TESTE carregou o save de Mossdeep.

A revisão das histórias dos lendários, do mundo durante as missões e da
campanha completa fica para a etapa final, na ordem solicitada pelo autor.

GALAR E MEGAS DE LEGENDS Z-A NO PWT — 24/11/2026

O pedido atual é usar as Mega Evoluções de Legends Z-A quando couberem
nos times do elenco existente. A camada `pwt-galar-za-megas` parte do merge
`526876ca` do PR119. Revê 13 equipes do Champion Cup e usa os vínculos de
Mega e as pedras já compilados para equipar adversários compatíveis.

As quatro edições mostraram Raichu Mega Y do jogador e Raichu Mega X da IA
de Lt. Surge na mesma partida do PWT. A Gen 1–4 permite 17 formas e a Gen
1–9 permite 49, com 45 pedras no estoque de Ever Grande. A matriz conferiu
446 times nas quatro edições. Os relatórios e os patches cumulativos ficam
em [mods/hoenn/pwt-galar-za-megas](../mods/hoenn/pwt-galar-za-megas/README.md).

O catálogo completo acima registra as 73 equipes que restavam neste lote.

PWT E MECÂNICAS DE BATALHA — 23/11/2026

Pedido atual: “vamos primeiro sobre fechar o pwt e testar mais mecânicas no
jogo”. A prioridade das equipes é PWT oficial, equipes fortes dos jogos,
mangá e por último anime. As vagas precisam combinar com o treinador.

Na branch `work/pwt-mecanicas`, sobre o merge `48dfb952`, a camada
`pwt-official-parties` revisa 54 equipes de PWT e 14 de Liga. Quarenta e oito
equipes elegíveis têm dados próprios para Gen 1–4. A primeira compilação
revelou as repetições de Glalie e Drifblim. Os dados atuais corrigem os dois
casos e preservam a duplicação de Gengar da revanche oficial de Agatha.
Reprodução, fontes e patches de revisão ficam em
[mods/hoenn/pwt-official-review](../mods/hoenn/pwt-official-review/README.md).

As quatro edições passaram na matriz de 446 equipes, em 2.736 verificações
de batalha e em 70 verificações novas. As copas Normal de Kanto e Unova
chegaram ao título. Glacia e Shauntal foram derrotadas no Hard com equipes
sem reforço. Dipplin e Girafarig passaram pelos menus e pelo recarregamento
do save. A edição Gen 1–9 Normal testada tem SHA-256
`d5c1fa8b9490cdb72da76d2ce7bcadf272f85233c8252f09e795eb362b54a643`.

O próximo lote do PWT cobre 13 referências de Galar e o uso das Megas de
Legends Z-A pelos treinadores existentes. As histórias dos lendários, a revisão
do mundo durante as missões e a validação integral da campanha ficaram para o fim.

ROTAS H, J E K — 23/11/2026

H, J estendido até o cruzamento ao norte e K foram retirados da arte do
Atlas e dos corredores reais de Surf. A linha superior de Kanto–Sevii
e seu acesso sul continuam funcionais. A nadadora 39 foi movida dentro
do mesmo mapa. A migração 9 reposiciona saves nas áreas encerradas e
renova os blocos de câmera salvos. Pokédex de Finneon e Lumineon aponta
para um gatilho alcançável. A revisão foi compilada nas cinco edições,
com patches BPS e mapa em mods/hoenn/atlas-route-pruning.

A publicação do player reconstrói as cinco ROMs a partir desses patches
e valida seus hashes antes de servir Play e Download. O endereço
world-map.html abre a imagem do mesmo Atlas. As capturas do menu MAP
confirmam os cortes em 1× e 2×. As ROMs-base 172 e seus relatórios
continuam como referência de reprodução.

ATUALIZAÇÃO — FUNCIONALIDADE E TESTES DA CAMADA 172 — 23/11/2026

Pedido atual: “Quero a rom passando em todos os testes primeiro, pra depois
colocarmos essas funcionalidades.” Ideias futuras ficam documentadas.

A ROM de referência atual tem SHA-256
5d42387c5ec934239fcdeeb2e030ef3f3d4b763030b38f49538e3eb02fdf6cab.
Sete ilhas recuperaram o gatilho de encontro em areia seca e 66 referências
da Pokédex. As duas caps passaram na auditoria de espécies. Os testes de
câmaras, navegação, treinadores, pedras e saves usaram a compilação atual.
As cinco edições abriram no navegador, a TESTE preservou o save de
inspeção de Mossdeep e o player do GitHub Pages foi preparado localmente.

O contrato e as provas atuais estão em docs/design/atlas-functional-review-2026-11-23.
Os registros abaixo são históricos. A ROM C e os seus resultados permanecem
separados dos resultados atuais.

PRIORIDADE ATUAL — CONCLUIR FUNCIONALIDADE E TESTES —23/11/2026
Pedido literal: "Quero a rom passando em todos os testes primeiro, pra depois colocarmos essas funcionalidades."
Histórias/ideias futuras ficam guardadas; não implementar novas funcionalidades.
Branch:fix/final-rom-validation-2026-11-23, baseada emmainatual. Preservar fontes
congeladas e preparar PR normal apenas depois dos checks obrigatórios verdes.

NaROMC preservada passaram487/1025captura+SAVE+coldContinue,Pacifidlog,
ThreeIsland,7portos/14baterias dry/Surf e5edições com batalha+flag+coldContinue.
TESTE passou600frames sem abordagem e batalha manual. As chegadas de porto
precisam usar o marker atual; balsa mundial volta ao interior, Seagalloptem
outra chegada exterior. O validador novo comprovou percursos sem alterar aROM.

Bloqueio real novo: auditoria de todas as entradas AREA nativas encontrou9
espécies sem local naGen1–4 e36naGen1–9. Famílias terrestres declaradas emilhas
arenosas ficaram sem gatilho. Corrigir predicado nativo estreito e AREA com
censo real, gerar fonte privada nova e repetir provas pelos hashes novos.
Não afrouxar cobertura, selo ou testes; as ROMs públicas continuamV7.
Provas/diagnósticos:docs/design/atlas-functional-review-2026-11-23/README.md.
FonteC:.local/final-atlas-src;freeze:.local/final-atlas-frozen.json.
Próximo:reparo de habitats/Dex,censo/compilação/provas finais,contrato172,
publicação5edições,leitores históricos,browser/Pages e suíte completa.

HISTÓRICO PRESERVADO (pedidos anteriores de abrir PR de progresso não mudam a prioridade atual):

CHECKPOINT PARA PR DE PROGRESSO — 18/11/2026
Pedido literal mais recente: "ABRA UM PR COM TODO PROGRESSO ATÉ O MOMENTO POIS O LIMITE VAI ACABAR."
O autor agora solicita abrir o PR com todo o progresso existente, mesmo com
validação final pendente. Esta instrução substitui a espera anterior por todos
os testes para a abertura. PR normal, conforme sua preferência persistente;
registrar pendências explicitamente e não executar merge.

ROM privada C d296428c98f989a815e24d9def5a51bfd284c50f1ca9831547cb42fb7ce8c0ce:
105câmaras,9exteriores grandes,96vitórias Surf,34costas,5Dive,18baterias reais
V7→8→SAVE→Continue,103+6fragmentos e2divisas131 PASS. Articuno144 capturado
por controles, flag/ator/bola conferidos e equipe preservada em SAVE/Continue;
não foram certificadas105capturas. A Pokédex foi corrigida na fonte e compilada:
978referências efetivas realocadas(261trocam proprietário),72linhas antigas
ineficazes removidas; gatilhos exatos de espécie/cap alcançáveis, sem mudar encontros.
Prova compilada independente:34396entradas,2604saídas,2046mapas,3118warps,
401atores afetados e2473linhas AREA. Arte do atlas preservada.

Provas novas C, PNGs, baterias, delta completo, freeze, logs e SHA256SUMS:
docs/design/legendary-chambers-review/compiled-c-v8/README.md.
Fonte preservada:.local/final-atlas-src;freeze:.local/final-atlas-frozen.json.
As provas A/B permanecem históricas; nunca relabelar seus hashes como C.
Último subpedido concluído: preservar/rever as provas atuais da C e preparar o
checkpoint solicitado para o PR. Pedido principal incompleto: concluir a ROM.
Faltam487/1025,percurso dos7portos com ports.arrivals atual,capitão/ThreeIsland
na C,cincoedições/regras/caps/TESTE/coldboots,encontros,browser e contrato/publicador172.
O planejador dos7portos usa coordenadas históricas e falha antes dos controles;
a hipótese de pontes não resolveu e foi retirada. Não declarar defeito da ROM sem prova.
As cinco ROMs públicas continuamV7; os8FAIL+1ERROR do selo legítimo continuam
pendentes. Abrir PR de progresso não significa testes verdes ou ROM publicada.

Verificação deste checkpoint: Sea Routes12/12PASS; Hoenn1218testes em126.358s,
8FAIL+1ERROR+26skipped. Permanecem apenas as9recusas de selo; fixtures originais
ausentes no clone foram restaurados, sem modificar testes. Logs emcompiled-c-v8/checks/.

HISTÓRICO PRESERVADO (instruções antigas de esperar o PR foram substituídas):

EM ANDAMENTO — CONCLUIR A VALIDAÇÃO REAL —17/11/2026
Pedido literal mais recente: '"as 8 falhas e 1 erro continuam bloqueados pela validação final da Rom." o que falta pra solucionar, finalizar e concluir isso? Faça.'
Mantém a exigência: próximo PR somente depois de TODOS os testes obrigatórios.

Na ROM B aa258f74, passaram9exteriores (729células de montanhas completas,
189PNG),18baterias reais7→Continue8→SAVE pelo menu→Continue8,105flags de captura
preservadas por Continue, templates atuais e sem repetição da migração. O C
real passou1728posições antigas. Regressões:103+6fragmentos/54casos/210PNG,
48bumps;2divisas131;5Dive;2viagens do capitão dentro da casa dePacifidlog;
ThreeIsland e4percursos costeiros nativos ida/volta. Provas eSHA256SUMS:
docs/design/legendary-chambers-review/large-caves-v8/followup.

Falha de retorno diagnosticada no validador: usar0x500+ID para os novos IDs
ultrapassou o banco nativo e ativouFLAG_SYS_CRUISE_MODE. A CPU confirmou
SSTidalCorridor_EventScript_ReachedStepCount repetido. Corrigido o fixture para
as96flags privadas autenticadas. Os9percursos passaram após a correção, inclusive
Artisan após Alvorada. Não atribuir essa falha de preparação ao terreno daROM.
Alvorada conserva a entrada nativa inundada comSurf; as outras8são secas.

Auditoria compilada de ecologia preserva190/383famílias e todas as famílias das
rotas novas têmgatilhos alcançáveis. Ainda261linhasAREA apontam para mapas
aposentados; as261espécies/caps já têm gatilhos atuais reais, mas o cabeçalho
precisa ser corrigido e compilado. Não relabelar provasB como provas da novaROM.
Próximo: corrigirAREA, fonte nova privada, build/freeze e provas atuais,
treinadores/capturas/edições/browser/contrato172, suíte completa; então PR.
Os8FAIL+1ERROR finais não foram mascarados. CincoROMs públicas continuamV7.

HISTÓRICO PRESERVADO:

Atualização do mesmo lote: a matriz105 também PASSOU na ROMBaa258f74,
com210PNG novos e48600pixels de espécies, verificados independentemente.
ProvasB emdocs/design/legendary-chambers-review/large-caves-v8/native.
Os7testes anticorrupção dessas provas passaram. As demais pendências e a
exigência de abrir PR somente com toda a suíte aprovada continuam ativas.

EM ANDAMENTO — PR SOMENTE COM TODOS OS TESTES APROVADOS —17/11/2026
Pedido literal mais recente: “Ok, quero o próximo PR passando em todos os testes, já resolveu aquele?”
Resposta dada: ainda não; as8falhas+1erro continuam no gate final legítimo.
Não abrir o próximo PR enquanto toda a suíte e as verificações obrigatórias
não passarem. Commit/push de checkpoint na branch continuam autorizados.
Nenhum PR novo foi aberto. O avisoPython foi corrigido, mas isso não resolve
a aprovação final; não omitir testes, mudarflags ou reutilizar prova antiga.

Implementação concreta:105câmaras próprias em48cavernas, entrada/retorno
recíprocos,105sprites de espécie, flags/scripts de captura e NPCs/warps de
campanha preservados. Há7famílias nativas de salas,37geometrias completas,
sem recortar objetos. DEX consolidado em uma localização atual por espécie;
os quatro arrays de arte do atlas não mudam. IDs antigos mantidos e dois
grupos novos anexados; migração candidata8 renova os objetos somente nos mapas
alterados, preservando jogador/seguidores e os eventos de captura.

A primeira compilação privada(protótipoA) passou105viagens nativas de entrada,
aproximação e retorno por controles,210capturas e48600pixels visíveis das
espécies. O verificador independente lê cada PNG, seus hashes, OAM/frames e
as identidades ROM/ELF/marker; captura/batalhas/saves não foram certificados.
ROMprotótipoA:e8b3d8e5e009fe2c4f9c6ddc4521e1f2670d33a3e35ed73af83f70c20cbeedf5.
Provas/delta emdocs/design/legendary-chambers-review/prototype-v8a. Essas
provas são somente do protótipoA, não da compilação que inclui os exteriores.

A nova compilação privadaB integra nove massas costeiras ampliadas e variadas
por faixas nativas inteiras, e troca cada caverna3x3 pelo objeto Seafoam
completo de81células. Recifes, bocas de conexão e o pixel fixo do atlas ficam
preservados. Há1728posições antigas para resgate local uma vez, com destino
do mesmo modo; ainda exigir testes do C e baterias antigas reais.
FonteB:.local/legendary-caves-src;freeze:.local/legendary-caves-frozen.json.
ROM:aa258f7498df10f1fc4ea57104d499b474d837d6ba8f4b3484832f0e74471051
ELF:9b75417a2b2123e50c6a9b80abfe25c9b51527d225b3c6bbd46419d485d8977d
marker:9a1c2e7211e153155f18bfa03e1e6406d69a694c86b1844564ab1a495647c1e3
34396inputs/2604outputs;33367284bytes usados/33554432; uma componente Surf,
sem fuga para água decorativa na auditoria de fonte. Galeria dos9exteriores
inspecionada. Nova matriz105 está sendo executada na ROMB; outras provas de
costa, colisão, Surf, saves, edições e release continuam pendentes.

Corrigido também o renderizador: tabelas static de mesmo nome em unidades C
diferentes não podem ser concatenadas. Espécies usam as tabelas de pokemon.c,
e não a arte antiga do NPC clássico. Sete testes do renderizador e oito testes
portáteis das105salas passaram. Comparação nativa aceita os64x64 reais montados
por duas peças64x32; não reduzir a espécie para32x32 para contornar o teste.

As cinco ROMs públicas continuam no checkpointV7; não foram substituídas por
uma compilação sem as provas novas. A/B e os snapshots anteriores foram
preservados. Somente caches regeneráveis e pacotes.deb já instalados foram
reclamados por espaço, com hashes/proveniência em.local. A preparação B foi
retomada após ENOSPC conferindo todos os arquivos parciais antes da cópia.

Último subpedido concluído:105câmaras implementadas/compiladas e105entradas,
corpos de espécies e retornos provados no protótipoA. Pedido global incompleto:
concluir/provar exteriores e migração naB, repetir105/rochas/câmeras/costas,
treinadores, ecologia/DEX, cinco edições, browser e contrato172, passar TODA a
suíte e somente então abrir o PR. Não promover nativeA como prova deB.

HISTÓRICO PRESERVADO:

RETOMADA APÓS MERGE112 — CORRIGIR GATES E CAVERNAS —17/11/2026
Pedido literal: “Fiz o merge com esse erro. Corrija isso e as outras coisas que
pedi pfvr”. Depois:“Continue”. Merge confirmado emmain9dff8c370ddd6d718b1164cbaefa47050c88509e.
Branch nova:fix/cave-chambers-release-validation-2026-11-17, baseada nesse merge.

O log fornecido executou12testes sea_routesPASS e1173Hoenn, com8FAIL+1ERROR e
50skipped. As nove recusas são o selo final aindafalse (Unvalidatedrelease),
inclusiveSootopolis.validated. Não foi demonstrada nova regressão de pedra ou
câmera. Não trocarflags/SHAs, afrouxar contratos ou ignorar testes para aprovar.
A candidata atualc08cb777/versão7 e todas as suas provas continuam preservadas.

Corrigido oSyntaxWarning deescapes\l/\p no gerador do workshop, mantendo
exatamente osbytes do script emitido (SHA256d2a32a6d1a1891efb3cddd1699ce96133e88ef87467a16f5412406a1e474df4d).
CompilaçãoPython comSyntaxWarning comoerroPASS. Isso corrige o aviso; não o selo.

Trabalho retomado das cavernas: inventário confirma105eventos especiais em48
cavernas,14santuários,8cavernas costeiras e26grupos em mapas nativos. Há18
exteriores no atlas atual; nove usam o mesmo terreno compacto. Prévia técnica
dos interiores e bancos nativos preservada em.local/chamber-native-review.
Próximo: acessos próprios e105câmaras variadas com os próprios sprites,
exteriores maiores/distintos, migração8 e provas nativas; então completar
contrato/edições/ecologia/DEX/browser até a aprovação real dos gates.
Preservar IDs, NPCs de campanha, warps originais, flags de captura e arte doatlas.
Usar os lembretes deHere/AGENTS; não reutilizar provas antigas como atuais.

Último subpedido concluído: merge identificado, causa doCI confirmada e aviso
corrigido sem mudar saída do gerador. Pedido atual global ainda EM ANDAMENTO.
Nenhum PR novo aberto ainda, nenhum merge executado pelaIA e nenhum selo final.

HISTÓRICO PRESERVADO:

CONCLUÍDO — DUAS DIVISAS COM VISÃO DESATUALIZADA —17/11/2026
Pedido atual, trecho literal: “Consegue reparar isso em alguns lugares?
Identificar esse padrão, assim como identificou as rotas? Esses termos técnicos
tem que ser atualizados no aqui, como se fosse um lembrete skill pra não repetir isso”.

Identificado e reparado o desacordo entre layout declarado e ativo naRota131.
O cabeçalho agora aponta paraSkyPillar, já selecionado incondicionalmente pelo
script. Não redesenha terreno ativo, atlas, NPCs, warps ou flags. Os mapas
condicionais130/MirageIsland e111 não foram forçados a uma variante permanente.
Auditor reutilizávelaudit_neighbor_layouts.py:663mapas conectados; antes3variantes,
2com diferenças nohalo; após o reparo2variantes e1candidata comhalo diferente.
Os12patches literais próximos de conexões continuam candidatos para análise de
estado. O censo não certifica execução de todos os scripts nem alterações emC.

ROM congelada atual:c08cb7771a9731db995b7d99297c8b1ebcdd98d75a9ac5e50cdaef8dcff62c82
ELF:36989019fbf9b14e8ce93b96701c3c517bee965a6ab755d3c380ebcb9a16449f
marker:10a2b57e222d642aac218b0a4e04e4a296378fa0f5e237cff73c753123a97114
Fonte:.local/neighbor-layouts-src;freeze:.local/neighbor-layouts-frozen.json.
2212outputs,34080inputs exatos;532ativos/606slots;33207772bytes. Auditoria de
fontePASS, uma componente jogável e nenhum escape para aágua decorativa.

Na mesmaROM:Pacifidlog↔Rota131 eRota130↔Rota131 por controles. Quatro peças
de cada rocha corretas ANTES da entrada, depois e no retorno; três fases e18
capturas, BG/VRAM/paleta/pixels/quatro quadrantes conferidos. Dois bloqueios por
controles: um pela cidade e outro dentro da131; não atravessa as rochas. Uso de
fixtures iniciais declarado; após isso só controles/getters read-only. São dois
casos locais confirmados, não uma certificação de todas as divisas do jogo.
A regressão nativa das103peças+6extras passou novamente naROM atual:54casos,
210capturas e48aproximações de colisão; seis grupos sem aproximação segura.

Saves reais produzidos na6 junto às duas divisas reproduzem o fundo antigo.
Continue7 lê a rocha completa no grid; SAVE pelo menu e segundoContinue7
preservam o reparo, posição, altura eSurf. A versão7 limpa o fundo uma vez,
sem repetir traduções ou mudar atores/flags de saves6. Cinco edições candidatas
exportadas e coldbootsPASS; TESTE pública6→Continue7→SAVE→Continue7PASS.
356testes AtlasPASS; verificadores extras rejeitam prova de outraROM e água
antiga antes da entrada mesmo comflagfixed=true. Manifestos/ROMs/TESTE/save doPR
atualizados, sem selo final. Provas emdocs/design/neighbor-layout-camera-review,
referência compacta ematlas-surf-layout/neighbor-camera-checkpoint.json e cadeia
compilada ematlas-surf-layout/neighbor-layouts-v7. DeltaV7 reproduzível sobreV6/C8.

Lembrete obrigatório:Aqui/SKILL-DIVISAS-E-CAMERAS.md, apontado porAGENTS.md e
pela skillgba-map-review. Inclui apron/halo, map popping, layout declarado/ativo,
setmaplayoutindex, scripts condicionais, bancos/paletas/callbacks, diagonais e
cachemapView, com o roteiro antes/entrada/retorno/SAVE/Continue. O ZIP foi
sincronizado; nenhum freeze histórico foi substituído ou certificado como novo.

Último subpedido concluído: identificar o padrão, reparar essas duas divisas,
provar emROM/saves e registrar o lembrete técnico noAqui. Pendentes anteriores:
cavernas/câmaras, outros bancos/estados de mapas,39facesDive, treinadores/sprites,
DEX e release/browser globais. Continuamfalse os gates finais históricos.
PR112 normal aberto, sem merge; conferir SHA remoto após o commit deste lote.

HISTÓRICO PRESERVADO:

EM ANDAMENTO — VISÃO DO VIZINHO DESATUALIZADA —17/11/2026
Pedido atual (resumo): “Ok, uma coisa, temos que ter cuidado também com
rotas uma do lado da outra, modificadas, porque ao andar de um lado pro outro,
as vezes em uma rota, a visão da outra rota não fica carregada atualizada,
fica como se tivesse antes da edição, somente ao andar um pouco pro lado e
efetivamente chegar na rota modificada, que fica igual. Consegue reparar isso
em alguns lugares? Identificar esse padrão, assim como identificou as rotas?
Esses termos técnicos tem que ser atualizados no aqui, como se fosse um
lembrete skill pra não repetir isso”. Consulte a conversa para a formulação exata.

Censo fonte:663mapas conectados,3variantes declaradas por script,2com diferenças
na faixa de conexão e12patches literais perto de bordas. São candidatos, não
uma contagem de bugs confirmados. ROM5b5b confirmou duas divisas daRota131:
Pacifidlog→131 e130→131 exibem água onde o layout ativo tem uma rocha inteira.
Pela cidade, a faixa velha ainda é copiada para dentro pelo cache da travessia.
A Rota131 sempre selecionaSkyPillar; o cabeçalho estático aponta paraRoute131.

Reparo preparado: alinhar somente o cabeçalho131 ao layout já incondicional no
jogo e limpar uma vez o fundo salvo de6→7. Terreno ativo/NPCs/flags/warps não
são redesenhados. Rota130/MirageIsland eRota111 continuam condicionais. Quatro
testes da nova lógicaPASS. Fonte privada nova em preparação, sem editar freezes.
Nativebefore/after do reparo e publicação nova AINDA pendentes; atuais continuam
nas cinco candidatas103/versão6. Próximo: auditar/build/freeze novo; provar as
mesmas rochas antes/entrada/retorno, colisão, animação eSAVE/Continue; cinco edições.

Novo lembrete técnico obrigatório:Aqui/SKILL-DIVISAS-E-CAMERAS.md, vinculado por
AGENTS.md e gba-map-review. Cobre layout declarado/ativo, connectionapron/halo,
map popping, bancos/paleta/callback, diagonais e cachemapView. Auditor reutilizável:
audit_neighbor_layouts.py. Provas:docs/design/neighbor-layout-camera-review.
PR112 aberto; sem merge. Pedido anterior103+6concluído. Cavernas/câmaras e gates
globais anteriores seguem pendentes. Não alterar flags finais para mascará-los.

HISTÓRICO PRESERVADO:

CONCLUÍDO —103PEÇAS +6FRAGMENTOS DE VARIANTE —17/11/2026
Pedido literal: “Resolva essas 103 peças suspeitas”.

As103peças de52grupos/20mapas General foram reparadas; censo principal0órfãos,
462rochas completas preservadas. A revisão das12variantes de layout encontrou
mais6fragmentos reais naRota131, também reparados, com56instâncias completas
preservadas nas variantes. A rocha(2,7)..(3,8) daRota131/SkyPillar está inteira:
não foi apagada para imitar o layout principal. Altura, colisão, eventos, warps,
conexões, atlas e definições gráficas/paletas/animações existentes preservados.

ROM atual congelada:5b5b1ace4c9b681c22540168d0d142abd30b57628d26da9264d508a82bed929c
ELF:6242e03fda753aaf193ec584bcfe7494b15a7319f30e9f598728f913de487056
marker:6046b165b9fd07ff455f4eca7facc115e12827718a2735cee02e98ff70aef6d5
Fonte:.local/atlas-rocks103-runtime-src;freeze:.local/atlas-rocks103-runtime-frozen.json.
34080inputs conferidos;2211outputs;532mapas ativos/606slots;33207772bytes.
Versão6 limpa o fundo salvo de4/5 uma única vez e preserva migrações anteriores.

Prova na mesmaROM:54casos,103células originais+6extras, duas testemunhas da
rocha completa preservada,210capturas, três fases, quatro quadrantes/oito words,
BG/VRAM/paleta/scanout/RGB conferidos. Colisão lida em todas;48aproximações
seguras testadas por controles contra bloqueio. Nos outros6grupos, não havia
aproximação adjacente nessa componente física preservada; não inventar passagem.
Fixture de party/progresso/posição/modo declarada; após colocação só controles
e getters read-only. Isso não equivale a percorrer20mapas ou jogar a campanha.

Cinco edições exportadas e coldboots PASS; TESTE pública2→Continue6→SAVE pelo
menu→coldContinue6 PASS. Baterias privadas4 e5 passaram o mesmo roundtrip.
Prova adicional junto ao fragmento: save real naROM4 com055A/055B naRota110,
Continue6 lê0589/0589, SAVE e segundoContinue mantêm o reparo e posição/modo.
Grid lido só daRAM, com offsetof da struct compilado emARM; nenhum setter no
coldboot.349testes AtlasPASS; depois10testes checkpoint e2de corrupção nativa
PASS, incluindo pixel adulterado comhash renovado e prova deROM antiga.

As cinco ROMs candidatas, bateriaTESTE, checksums e manifestos doPR112 foram
atualizados. Provas novas versionadas emdocs/design/atlas-surf-layout/rocks103-v6;
freeze históricof2 e seus testes permanecem intactos. Evidência completa em
docs/design/native-rock-fragments-review, incluindo antes/depois20mapas, variante,
54casos e saves. Snapshotdelta preparado contraC8 preserva todos os2211hashes.
O ZIP mantém referência autenticada ao material completo do repositório.
Reprodutores:prepare_atlas_surf_redesign.py;validate_atlas_103_rocks_native.py;
verify_atlas_103_rocks_native.py;validate_cold_boot.py --expect-cell X Y WORD;
verify_atlas_surf_checkpoint.py. Não compilar fontes congeladas.

Último subpedido concluído: corrigir/provar as103peças e os6extras encontrados.
Pendentes do pedido anterior: cavernas externas grandes/diversas,105câmaras com
entradas próprias, demais bancos de rochas,39faces de bordas/Dive, provas nativas
de96treinadores/7sprites,261declaraçõesDEX, browser e release global. Flags de
release continuamfalse;8FAIL+1ERROR históricos não foram mascarados. Sem merge.
PR112 normal:https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/pull/112

HISTÓRICO PRESERVADO:

CHECKPOINT 103 + VARIANTES REAIS —17/11/2026
Pedido literal: “Resolva essas 103 peças suspeitas”.

As103correções da fonte foram compiladas na preparação preservada
.local/atlas-rocks103-src (ROM1ab2baa41aac5b5bb4ea3d1bcb7866b5c6fa67f9c7280766d900747724f78fea).
O emulador verificou os47primeiros grupos, mas aRota131 carrega pelo script
LAYOUT_ROUTE131_SKY_PILLAR. A rocha(2,7)..(3,8) dessa variante está completa:
conservar suas quatro peças. O censo adicional das12variantesGeneral encontrou
seis fragmentos reais diferentes naRota131; todos recebem reparos explícitos.
Preservar as56instâncias de rochas completas nessas variantes, além das462
nos layouts principais. Seis testes de integridade/deriva/eventos/doadoresPASS.

Preparador e runner agora verificam layouts nativos ativos por ponteiroELF,
54grupos e109células, com duas testemunhas extras da rocha completa daRota131.
Versão6 preserva migrações anteriores e limpa só o fundo salvo de baterias4/5.
Fonte nova em preparação:.local/atlas-rocks103-runtime-src, sem alterar nenhum
snapshot congelado. Próximo: compilar/congelar, provar pixels/animação/colisão,
SAVE/Continue e cinco edições. NENHUM PASS nativo completo ou release final
é declarado neste checkpoint. PR112 aberto; públicos aindaf2. Cavernas,
câmaras individuais e demais requisitos anteriores permanecem pendentes.

HISTÓRICO PRESERVADO:

PEDIDO ATUAL — “Resolva essas 103 peças suspeitas” —17/11/2026

Prioridade atual: concluir as103peças antes de retomar as cavernas/câmaras.
Fonte:103fragmentos em52grupos/20mapas corrigidos;0restantes e462rochas grandes
inteiras preservadas. Altura, colisão, eventos, warps, posições, conexões e
arte do atlas intactos. Encostas/praias recompostas e quartos isolados trocados
por pedras nativas inteiras18C/194. Um doador193 de vegetação foi rejeitado
na prévia, corrigido antes de compilar. Todos os doadores são autenticados
pelos oito words e vistos; nenhuma definição gráfica ou animação muda.

Quatro testes de fontePASS. Auditoria atualPASS,1SCC jogável e0água decorativa
alcançável. Versão5 atualiza apenas o fundo salvo de baterias4, uma só vez,
preservando posições/NPCs/flags. Antes/depois completos e52recortes revisados
emdocs/design/native-rock-fragments-review. Resumo e manifestohash em
docs/design/atlas-surf-layout/rocks103-checkpoint.json; imagens completas
ficam no repositório, sem alegação de replay offline pelo ZIP das quatro ROMs.

AINDA NÃO compilado este reparo103. Próximo: fonte privada nova, build/freeze,
verificação das103células/BG/VRAM/paleta no emulador, colisões por controles,
SAVE/Continue e cinco edições; atualizar PR112. Não editar fontes congeladas.

O lote anterior de bordas/96nadadores/7sprites foi compilado em fonte separada
.local/atlas-borders-swimmers-src, ainda sem provas nativas novas. ROM65f11271630f6e5b212d2dabc28bc48570c883aa12427692b07b788b1c4e5b5b;
ELFe958471761613f50618bab7e977d8e8a9105e86c7a48aab18045e2e73807ba98;
marker2e6c26d45681533fe69f1533bd95668d1186031638b64d95fd3362cbc96ae6f8.
34080inputs exatos;532ativos/606slots; versão4;33207700bytes ROM. Preservar.
Públicos aindaf2; C8 e baselines permanecem. PR112 aberto, sem merge.
Trabalhos anteriores de cavernas grandes/diversas,105câmaras e demais gates
continuam pendentes após esta prioridade explícita do usuário.

HISTÓRICO PRESERVADO:

BUILD PRIVADO EM PREPARAÇÃO —17/11/2026

Fonte nova materializada em.local/atlas-borders-swimmers-src:2191outputs,
34080inputs conferidos sem divergência.499mapas inteiros comNPCs renderizados;
contatos00..04 e20 inspecionados. O renderer usa quadro estático padrão e não
certifica orientação/abordagem nativa. Comando reproduzível:
render_atlas_surf_redesign.py --source <fonte> --output <fora-da-fonte>.

Erro novo reproduzido no make-j4: process_groups chamava clean_heal_locations
em paralelo; mesmo42destinos válidos reescreviam o mesmoJSON autenticado.
Uma corrida retirou a vírgula entreRoute4/Route10. O gerador agora só valida,
e exige reparo explícito se referência inválida. JSON original exato restaurado
na preparação parcial, sem alterar C8/171. Dois testesC++ com chamadas paralelas
PASS; geração de mapas/learnsets repetidaPASS e34080inputs continuam exatos.

Caches derivados antigos foram regeneravelmente liberados; apenas exports
privados reproduzíveis das5ediçõesC8 foram retirados após conferir seusSHA.
ROMrawC8/ELF/fontes/manifests/provas preservados. PNGs imutáveis iguais entre
snapshots antigos compartilham inode somente leitura, com todos caminhos e
bytes preservados. A fonte nova permanece independente para escrita.

Próximo: compilar/congelar esta fonte e testar pelos controles. Essa nova
reforma ainda não tem prova nativa nem publicação. Exteriores/câmaras/rochas
globais/DEX e demais pendências listadas abaixo continuam em trabalho.

HISTÓRICO PRESERVADO:

REFORMA EM ANDAMENTO —17/11/2026 — BORDAS, NADADORES E SPRITES NA FONTE

O pedido literal mais recente continua registrado abaixo; o usuário confirmou
“Ok?”. Preparação nova reproduzível em prepare_atlas_surf_redesign.py, sem
editar171/C8, preserva todos os antigos IDs e células passáveis.66.669células
de enchimento viram água real além das linhas de recifes. Primeira análise
porSCC omitia atalhos deEmerge(3538células); corrigido com auditoria dirigida
e guardaC deDive/Emerge baseada na tabela real de água decorativa. Fonte
finalPASS,1SCC jogável,0células decorativas alcançáveis; obrigações antigas
continuamPASS. Halo indefinido muda só desenho; colisão/altura/BorderId intactos.

96nadadores distribuídos na água jogável, com corredor3x6 e quatro orientações.
Flags novas compiladas contra macros/aliases antigos, sem ampliar save. Sete
estátuas restantes trocadas pelos próprios sprites nativos, com todos os
scripts/flags/IDs de captura intactos. Versão4 preserva migração3 e renova
templates só nos mapas alterados, com96resgates laterais para saves exatamente
sobre um novo treinador.339casos na suíteAtlas:337PASS na primeira execução; dois erros eram fixtures
históricos ausentes no sparsecheckout. Restaurados3arquivos exatos doHEAD,
os5testes desse módulo passaram, incluindo os dois.6testes de fundo/lookupC/
ABIARM e3de migração4PASS. Não são provas nativas da ROM.

Evidências emdocs/design/atlas-surf-layout/boundary-swimmers-review. Ainda
NÃO compilado na ROM; público seguef2 eC8 congelada é o checkpoint anterior.
Próximo: materializar fonte privada, renderizar mapas inteiros, compilar,
congelar e testar bordas/Emerge/câmeras/sprites/batalhas/saves pelos controles.
Continuam pendentes39faces nativas/Dive da troca visual de recifes, exteriores
grandes/variados e105câmaras com entradas próprias, pedras globais,261declarações
DEX,5edições/release/browser. PR112 aberto; não houve merge nem release final.

HISTÓRICO PRESERVADO:

RETOMADA —17/11/2026 — C8 TESTADA; NOVA REFORMA AUTORIZADA

Pedido literal atual do usuário:
“Ok vamos continuar os trabalhos, avance mais, verifique se tem mais coisas mal
feitas, até porque essa situação da pedra tem em outros lugares. Algumas massas
de terra em caves estão iguais, eu falei que queria aleatório como as outras
estão, e eu quero cavernas grandes, como as maiores dali, digo do lado de fora.
Sobre os lendários nas partes de dentro, gostaria que cada um deles tivesse uma
entrada e uma câmara dentro, no estilo dos lagos de pokemon platinum, só que
diversificado por dentro, cada caverna dessas tem mais de um lendário, então
deve ter uma entrada diferente pra cada câmara, certo? E dentro dessas câmaras,
o pokemon deve ter sua aparência, e não a de uma estátua. A propósito, nas rotas
de surf está faltando treinadores. Sobre as bordas de pedra, não precisa ser
amontoado de tudo ser pedra, basta as bordas limites de onde está a rota, o
resto deve ser água comum, do ambiente mesmo, só que bloqueadas de passar
devido as linhas de pedras.” Depois confirmou:“Ok?”

O usuário pediu abrir PR normal agora; PR112 aberto, sem merge:
https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/pull/112
A espera antiga pela release final para abrirPR foi substituída por esse pedido.
Objetivo original de validar/publicar aROM continua junto com as novas mudanças.

CHECKPOINT CONCLUÍDO, ANTES DA REFORMA NOVA
Fonte privada.local/atlas-unified-src congelada,532ativos/606slots/2180outputs.
ROMc8b38210ee63de35b7cb0e3a391626e603375f00e40b6280fd7ce8d30a4605b5;
ELFf0d58a150ecf0516b41ac8bf667855d20d232dc8ea022ca68cf678d86b0d2198;
marker400c392356c2db4ef3d60e0cccf280ba67116a28331ce27d50d3452809fb7f20.
34077inputs conferidos; manifesto7eb8c72a83cafd4b973ccf54fb2f36ec02ad451d9b32b57240462d058798a697.
Compilação33145420/33554432bytes(98,78%),409012livres. Não editar snapshots.
O primeiro erro de alinhamento ARM foi corrigido com RLEpacked6bytes e teste
real-mabi=apcs-gnu.322testes atlas PASS. Três cópias runtime532rows e quatro
arrays completos de migração conferidos byte a byte noROM/ELF compilados.
Fonte1SCC;34costas/18cavernas/5Dive/62testemunhas nativas/7portos PASS na fonte.

PROVAS NA MESMA ROMC8
Slateport8células/barreiras, pedra sul inteira/Route109 ida-volta PASS(11capturas).
CapitãoHouse3, ponte livre, porta, moradores/barco, ferryMossdeep ida-volta eSAVE
PASS(8capturas). ThreeSurf/terminal/recife/Coast/retorno/SAVE PASS(10capturas).
Birth saída/retorno/Harbor/madeira/avatar PASS. Quatro viagens reais deRoute12,
Treasure,Pacifidlog eBond às costas e de volta à origem seca PASS.
CincoDive do mundo verdadeiro, não probes isolados: mergulho, portal, santuário,
saída eEmerge aos donos físicos corretos PASS(5casos/25capturas). Rejeições de
Emerge em todos os limites ainda não cobertas por esse runner.
SaveTESTE público e save171 preservado: Continue→SAVE pelo menu→coldContinue
novamente PASS, sem segunda translação. Versão3 lida via offsetofARM+literal
GetVarPointer noELF, sem RAMwrites no coldboot. Não afirmar versão original
lida naROM171, apenas origem da bateria preservada e versão3 na saída.
Três saves produzidos por controles naROMe8(com a geometria533 publicada):
Sea000Surf inalterado,Sea004Surf aposentado,Scene002pé em terreno movido.
OldcoldContinue2→newContinue3→SAVE→newcoldContinue sem repetir migração PASS.
Inicialização de posição/versão/party nesses três casos é fixture declarada.
As cinco edições privadas C8 foram exportadas e todas passaram coldboot;TESTE
com save migrado e versão3 também PASS. Boot não certifica encontros/batalhas.

ECOLOGIA/DEX
Censo deC e gatilhos preservou190famílias493 e383famílias1025. Na componente
oceano há62/111famílias; todas as famílias das novas rotas têm testemunhas
alcançáveis. Campanha nativa fora desse grafo não foi revalidada integralmente.
O reparo deDEX bloqueia corretamente261declarações antigas de espécie/área
sem gatilho do proprietário esperado. Não são261espécies extintas: contagem
de famílias preservada não prova cada forma/área antiga. Falta atribuir donos/
substituições de área alcançáveis, sem esconder o bloqueio nem só apagar linhas.
Reprodutor novo diagnose_atlas_connected_ecology.py autentica freeze e produz
relatórios completos; não escreve fonte/ROM. Antes doDEX, donos das entradas
geométricas ordinárias são vinculados ao aliasC compilado, sem mover terreno.

REVISÃO E PRESERVAÇÃO
24mapas inteiros de fonte renderizados e contact sheet visto:6locais+18cavernas;
23comNPCs. Birth tem VAR_0 dinâmico não resolvido no renderer; arquivo dele está
explicitamente terrain-only, e a capturaROM existe separadamente. CapturasC8
deSlateport,House3 eDimensoes também vistas. Objetos/margens globais ainda
precisam da nova revisão pedida; não declarar todas as famílias de pedras limpas.
Provas, capturas, baterias, perfis,2180outputs exatos e freeze estão em
docs/design/atlas-surf-layout/unified-native-review. Baselines anteriores intactos.

O ambiente caiu por transporte exec-server. A causa de infraestrutura não foi
confirmada; o status do provedor chegou a dizer running enquanto comandos
falhavam. Recuperou. Antes da recuperação, o commit13cc14dbfc033f84a4f0b1113ec1569d84ad1363
preservou o reparo e runners pelaAPI. Após recuperar, backup tar+patch e stash
seletivo foram guardados, fetch/fast-forward aplicado, e os cinco arquivos
locais resultaram byte a byte MATCH com o commitAPI. Nada de reset/clean.
Boots/provas pendentes foram retomados e concluídos. O guia/estado/ZIP agora
recebem este checkpoint juntos. Dados locais não foram perdidos.

INCOMPLETO E PRÓXIMO
A reforma nova do usuário AINDA NÃO está naROMC8. Criar fonte privada nova;
não modificarC8 nem171. Ampliar/diversificar18exteriores, dar entrada própria
para cada câmara/lendário, preservar105scripts/flags de captura e referências,
usar sprite próprio comprovado, adicionar treinadoresSurf e auditar rochas.
Substituir enchimentos de recifes por linhas contínuas nos limites das rotas,
com água normal além delas e prova física de que o jogador não atravessa as
linhas. Água decorativa inacessível precisa classificação explícita no grafo,
resgates de saves e ecologia; não fingir colisão em tiles de água passável.
Muitos eventos atuais já declaram OBJ_EVENT_GFX_SPECIES; verificar pixels e
resolução de sprite naROM, pois isso sozinho não prova ausência de estátuas.
Câmaras separadas exigem warps/retornos, IDs, geração, flags eDEX coerentes.
A arte fixa do atlas permanece intacta. Expansões de chão precisam preservar
acessos e migração única de saves2 e3; salvos171/publicados continuam suportados.
Depois: fechar261pendênciasDEX, viagens/câmeras/tempos restantes, encontros/caps
nas5edições, verifier/publisher172, browser/Pages e publicação final.8FAIL+1ERROR
finais evalidated=false não foram burlados. ROMs/save públicos seguem anteriores.

HISTÓRICO PRESERVADO:

MIGRAÇÃO533 — IMPLEMENTAÇÃO GUARDADA, ANTES DO BUILD UNIFICADO

Ferramentas novas:atlas_surf_candidate_history.py autentica fixture+freeze e
reconstrói1932inputs do terreno publicado; atlas_surf_candidate_migration.py
emite RLE/targets e instala migração3 sem alterar a migração1/2 histórica.
Versões0/1 vão direto à geometria atual; versão2 usa a tradução533 uma vez;
versão3 é idempotente. Posição salva é autoridade; preserva seguidores,
18IDs de portal e sentinelas, reconstrói templates só em nativos com atores
movidos e limpa o mapView antigo. Nenhum avanço de missão é alterado.

Oito testes de C de restauração passaram: versões, quatro registros de warp,
posição de objeto desatualizada, modoSurf/pé, seguidores, IDs/sentinelas,
capitão salvo antigo e retornoidempotente. A primeira tabela conferiu388660
casos/194330células/18portais emC+terreno; esse ensaio NÃO prova bateriaROM.
A preparação final adiciona filtro obrigatório: todo destino também precisa
ter ida/volta física à componenteoceano, inclusive destinos a pé. O resultado
dessa preparação e o build unificado ainda serão executados após este checkpoint.

prepare_atlas_connected_layout.py somente aceita o diagnóstico fontePASS1SCC,
IDs estáveis, viagens autenticadas, reconstrução1932inputs, migração com
censo exaustivo e destinos seguros com saída física. Cria cópia privada nova,
sem overwrites de preparações antigas nem hardlinks. Não publica ROM nem
marca validação nativa/final. Os testes rejeitam fonte/provas alteradas,
destino já existente e tentativa de escolher resgate sem grafo físico.
321testes atlas PASS (log local journey-v3-source-tools-tests.log).

Próximo: preparar.local/atlas-unified-src pelo novo comando, auditar o filtro,
compilar/congelar e testar os saves antigos naROM3. Último remoto confirmado
e97a1239e8083ecc5142863c1fede57372f93795. Fix visual já está lá; cincoROMs
públicas/8FAIL+1ERROR/PR ainda dependem das provas finais do trabalho original.

ESTADO ANTERIOR PRESERVADO:

REVISÃO COMPLEMENTAR — 16/11/2026 — pedido literal: “Ainda tem uma aqui ó”

A captura mostrou a fatia horizontal sob a plataforma nordeste deSlateport,
que a primeira correção dequatrocélulas deixou passar. Corrigidas também
(35,17)/(36,17):055A/055B→0589, e(3,57)/(4,57):0552/0553→052C na praia.
São oito células no total, com os bits físicos originais intactos. Censo
completo dos24metatiles General que usam os gráficos de rocha grande cinza:
8fragmentos→0, três objetos completos preservados, inclusive a divisaRoute109.
Isso certifica essa família emSlateport; não declarar todas as famílias do jogo.

ROM privada completa3cf3b629f294ac6c40970986da50370dd1d38773ed94bd512c4067355048b9e8;
ELFf0acdd5c37db32a5ad70e6d8dc4d34d6797d2691f4ed2736da56915d860e4f43;
marker18a507a63d2cfb995cec34ffbd26a45535d77d25bbccc72d58f3e9d2fdcf40fd.
Source.local/atlas-harbor-complete-src congelado,533mapas/1959inputs. Provas
nativas por controles das8células/barreiras e divisaSul PASS,11capturas;
capitão/ferryida-volta/SAVE/novo bootContinueHouse3 PASS; Three eBirth refeitos
PASS nos mesmos bytes. Cincoedições3cf ainda não exportadas; não confundir
com boot5ediçõese8 anterior. Fonte antes/depois inteira e capturasROM/inputs/
hashes emdocs/design/atlas-surf-layout/slateport-complete-review.

REDE NOVA: quatro viagens ROMe8(rota12,Treasure,Pacifidlog,Bond) comprovam
água nativa→saída física real→retorno à origem seca. Cada uma usa só uma
colocação inicial declarada e progresso de história real; depois controles,
sem escrever terreno/warp. Os12pixels isolados correspondentes são glifos
de mapas nativos, autenticados porUI+COracle+word+33857hashes+viagens, não
rotas oceânicas duplicadas. IlhaScene002/treinador movida inteira dentro da
região original, sem perder IDs/eventos. MB_ROCK_STAIRS é caminhável no
motor nativo e no percursoBond, não warp; demais escadas direcionais bloqueadas.

PRÉVIA532mapas: sourcePASS,1SCC de água;34costas,18cavernas,5Dive,62testemunhas
nativas e7portos PASS na fonte. Ainda NÃO está numaROM compilada. Fonte/provas
emdocs/design/atlas-surf-layout/native-chart-connected-review. Reproduzir com
--additional-native-edges --native-travel-proofs <native-trips-e8>
--native-travel-source .local/atlas-harbor-fixes-src --preserve-candidate-ids.
IDs antigos preservados:459ativos mantêm slot,74aposentados viram placeholders
bloqueados,73novos anexados;606slots/532ativos. Antes de materializar, falta
migração versão3 das coordenadas/warps de saves da candidata533 publicada.
Fixture portátil do preparador533 b8bdb774… e freeze04ddaea4… permitem refazer
seu terreno exato;1932inputs de mapas/layouts conferidos sem divergência.
Não usar os23hashes de cavernas/Dive de uma prévia antiga como terreno dof2.

Públicos continuamf2cac1ec… evalidated=false.8FAIL+1ERROR ePR permanecem
pendentes até migração, build final, provas nativas/visuais/ecologia/saves,
5edições/browser e publicação. Último remotoe2a6f31c42521128116a4d4ed1cf1f11b4199309.
Próximo: migração533→532 antes de permitir materialização; não encerrar o
pedido original de ligar e validar aROM com este checkpoint parcial.

ESTADO ANTERIOR PRESERVADO:

# Continuidade técnica de Pokémon Journey

## Retomada atual — 16/11/2026 (precede o histórico abaixo)

PEDIDOS ADICIONAIS: mover barqueiro para a casa mais próxima em Pacifidlog e
eliminar pedras partidas de Slateport. Implementados na fonte e ROM privada.
CapitãoTown(11,27)→House3(7,6), porta(12,24); mantémJourney_FerryPort11/ID4,
barcoID5, todos os outros atores/warps. A aproximação e saída ficam livres.
Slateport: duas fatias verticais0x164/0x16C na encosta em(36,6) e(38,15)
retiradas inteiras; quatro células viram0x190 do mesmo banco, mantendo todos
os bits físicos. Nada de prolongar pedra por cima de floresta/chão da cidade.
Renders inteiros fonte antes/depois de cidade/House3/Slateport revisados.

Build privado533mapas/1959inputs em.local/atlas-harbor-fixes-src, congelado:
ROMe8e0ae3d33c1b77d3cc5c6012a67f44f920ddd70fd40c46b4ffac781937fc413;
ELFdde63270413a14aa79350a05573f3b83a33d22711f26f04175fdbcbcd62c37b5;
marker6b7dd869595e21b9f90672fd1202fd08a3d79d32755a8598cb63aeb180cab411.
Uso32922104bytes. Derivados do build anterior foram COPIADOS para cache
privado após conferir hashes congelados; nenhum source verificado substituído.
Capitão PASS por controles: ponte nos dois sentidos, porta real/House3,
moradores1/2 ecapitão4 presentes, barco5 preservado, menu/port11,
ferryHouse3→Mossdeep e volta ao píer, reentrada na casa, SAVE pelo menu.
Boot novo sem writes de memória e Continue emHouse3[7,7], pedestre3 PASS.
Queries durante menus usam leitura direta de RAM; não usar a trampoline
de script paraVarGet enquanto o evento está ativo, pois interfere na conversa.
Encostas: quatro metatiles carregados0x190, colisão1/altura0, barreiras reais
por controles e capturas nativas revisadas PASS.
O quarteto sul150/151/158/159 foi conferido carregado na câmera deSlateport;
travessiaSlateport→Route109→Slateport por controles e capturas dos dois lados PASS.
As metades que atravessam essa conexão nativa pertencem ao mesmo objeto
completo. Preservadas; um render recortado na borda não autoriza apagá-las.
Three/Birth PASS na mesma ROM, sem reaproveitar8602. Cinco edições privadas exportadas e bootadas,
TESTE com save distribuído.302testes atlas PASS em77,902s. Evidência completa
e1959inputs exatos compactados:harbor-native-review. ROMs públicas continuam
anteriores; não declarar validação global ou novas ROMs públicas neste lote.
O grafo dessa composição533, igual aos inputs compilados, continua15SCCs.

Prévia nova separada: saída de Slateport na face leste em39,45..58, água
nativa real e livre de conexão; Route134 existente cobre só0..39. Doadores
Route109 dos mesmos bancosGeneral/Slateport, recife inteiro1tile0x1F9.
Guardas rejeitam contato inventado e sombreamento de conexão nativa anterior.
EverGrande: altura3 mantém face nativa completa; novos contatos laterais com
mar1 ganham transição0 só a partir do segundo passo, em água nova. Fonte
538mapas/5SCCs,18cavernas e7portos na maior componente, globalFAIL. Esse delta
NÃO está na ROMe8e0. Relatóriocoast-new-exit-review; reprodutor recebe
--additional-native-edges. Nova partição exige migração da candidata533 antes
de materializar. Restam4clusters: BondBridge,Pacifidlog,TreasureBeach e ilha
com treinador emRoute12. Projeção nativaUI localiza candidatos, não autoriza
exclusão completa nem substitui acesso físico/retorno por controles.

Detalhes emerrors/2026-11-16-harbor-actors-rocks.txt. As duas correções visuais
pedidas não encerram o objetivo anterior. Revisão global das outras famílias
de rochas, rede/migração/ecologia/saves/5edições/publicação/PR seguem em curso.
8FAIL+1ERROR finais persistem, flagsfalse preservadas, não abrir PR ainda.
Checkpoint remoto anterior3f77734dd98790e5feaa4a1a8033d24e3440b5e2.

Lotes anteriores:

Pedido atual: “Tá e por que não resolveu? Faz as ligações e valide a rom. Já pedi.”
Trabalho continua até ligações/provas finais; checkpoint parcial não encerra o pedido.

Three: oceano sul nativo de seis tiles contorna o terminal inteiro;48x20→48x27,
apenas nove recifes anteriores abertos. Eventos/barcos/terminal e coordenadas
preservados. Source171 imutável; source privado.local/atlas-connections-src,
1956inputs, ROM8602c36db5f3329d93f56d50138b6eb54785c8892fc7f6f2419b99e568675a81,
ELFb6087220302cc2263d98b6738afbedb98d9faa046b9cdb7a7ee4292e3d13dc82,
markera14a081092c7a545c33bec1a6787bfb7d550b2f6a71a1b0566014d6315c36776.
Build usado32922104/33554432bytes. Não escrever nesse source/ELF/ROM congelado.
Circuito Three por controles PASS: bloqueio de pedestre, promptSurf, contorno
leste→oeste, terminal bloqueado, conexão Coast31 e retorno, recife sul bloqueado,
oeste→leste, desembarque. SAVE real pelo menu/export131072bytes e novo boot
Continue(Three13,17,pedestre,altura3) PASS. Birth refeito na mesma ROM PASS;
boot sem bateria PASS. Cinco edições privadas exportadas/bootadas PASS,
TESTE com/sem bateria distribuída. Não extrapolar boot para gameplay completo.
Fonte preparada compactada e hashes/capturas/controles/saves em
docs/design/atlas-surf-layout/three-native-review. As cinco ROMs públicas/save
e gates de release continuam anteriores. Essa ROM não contém os deltas abaixo.

Titans NA FONTE: extração do stamp JourneyWorldSea03:000 incorporou as duas
colunas62/63 de recifes do limite antigo. No novo local,12células(y19..24)
atravessavam a rota literal. São12objetos completos0x243, words0x1643; oito
words BG conferidos: água41C6/41C7, recife superior41E2..41E5. Substituídos por
água0x112B do mesmo banco em(61,19), nunca por recorte da montanha/praia.
Guardas de hash/posições/doador/rota/eventos e teste real dos374stamps com
allowlist independente desses12. Migração exata pula bloqueios antigos e
continua rejeitando alteração de célula antiga transitável. Renders completos
fonte antes/depois revisados em titans-perimeter-review; ainda sem provaROM.

Costas NA PRÉVIA: esquinas molhadas do raster6/8 eram recusadas por não terem
vizinho antigo molhado. Reabertura exige opt-in explícito, componente/altura
nativos, conexão antiga recíproca limitada, words/hashes de ambos e nenhum
edit do nativo. Route105 encaixa a curva no pixel19,101. Route128 usa sua
saída sul real na mesma componente, em(128,95). As reservas de cenários/Dive
continuam protegidas. Franjas de cavernas agora se vinculam ao underlay atual
na prévia. Diagnóstico reproduzível, sem monkeypatch ou escrita na fonte:
python tools/hoenn/diagnose_atlas_connection_repairs.py --source .local/generated-area-review-src --output docs/design/atlas-surf-layout/coast-connection-review
Banco C real + censo nativo recalculado + grafo:7SCCs,537mapas gerados,
18cavernas e7portos na maior componente. Auditoria continuaFAIL porque ainda
há sete componentes. Não aceitar flags falsas nem reusar prova8602 para isso.
Ficam correntes oeste/Pacifidlog, pixels de mapas nativos, ilha com treinador
junto a Route12 e contato lateral altura3 em Ever Grande. ProjeçãoUI ajuda a
localizar, mas sozinha não autoriza excluir raster nem inventar conexão.
Nova partição altera identidades/retângulos da candidata533: migração dessa
candidata para geometria nova é obrigatória antes da materialização/entrega.
`compose(coast_proposals=...)` reautentica todos os inputs/bocas/bancos/planos;
prepare/publicação seguem sem atalho para essa prévia. PR continua adiado,
8FAIL+1ERROR finais ainda pendentes. Não houve publicação de ROM nova.
Testes do lote:297atlas PASS em56,496s. Os dois erros iniciais desse conjunto
eram arquivos rastreados ausentes pelo sparse checkout; recuperados do mesmo
HEAD e testes repetidos sem alterar seus contratos. Não confundir com os
8FAIL+1ERROR de aprovação final, que continuam pendentes.

Lotes anteriores:

Segundo lote concluído NA FONTE: franja nativa das18cavernas usa9tiles da
reserva existente em vez de3; todas as células precisam de palavra Surf
exata no parent. Nenhum core/objeto/evento foi cortado ou movido. São5126
células adicionais,19outputs alterados (18map.bin e tabela de migração).
Os533IDs/origens/dimensões permanecem iguais à candidata distribuída;
core de374stamps e todos os eventos continuam sujeitos ao teste real.
Auditor C de bancos e grafo físico:17->16SCCs, Alvorada reunida à maior
componente;15/18cavernas e6/7portos nela. Esse diagnóstico não éPASS global.
Titans/Artisan/Mare e Three ainda pendentes, além dos demais clusters regionais.

287testes atlas PASS; guarda adicional verifica cada palavra da franja contra
o parent e identidades da candidata172. Renderizadas/revisadas18cavernas
inteiras com NPCs de fonte antes/depois. Não são capturasROM, nem certificam
câmeras/animações/viagens. Relatório e provas em
docs/design/atlas-surf-layout/cave-fringe-review. Fonte privada materializada
em.local/atlas-fringe9-src,1955inputs preparados, sem compartilhar inodes.
Sem compilação/novaROM neste lote; não reutilizar Birth/capturas anteriores
como validação do reparo. Gates finais e cinco ROMs/save preservados.

Checkpoint anterior confirmado4aeaaa5a2ced857137fb63595376ff54f75add50.
Pedido principal continua incompleto; PR só após corrigir os nove bloqueios,
conforme pedido atual. Próximo: ligações restantes, build privado/freeze,
provas por controles e saves/edições, depois publicação/PR.

Registro do primeiro lote:

Pedido literal mais recente: “Então bora progredir, comece a fazer”. Antes:
“Ok corrigiu os erros? Aqueles 8 erros em código e + 1? Abra o pr ao corrigir”.
Não abrir PR enquanto os8FAIL+1ERROR de release persistirem. Checkpoints/pushes
continuam autorizados. PR111 integrado em main8a7b78a6ca59bdc0d16c112093866cc127c157c8;
branch nova fix/atlas-continuity-2026-11-16. Workspace antigo não recuperado.

Base171 reconstruída por restore_generated_area_review.py e conferida:
171camadas/32250inputs/manifesto d3a06e90f222f83a3e7778df52895594f6bd02719a8bc925151d7d80bfa1fed7.
ToolchainARM14.2.1 instalado; ainda não há novo build. Ocaso WIP reparado com
endpoint histórico(141,111) e contrato exato das nove branches publicadas,
sem modificar os hashes da arte ou os geradores históricos. Divergência do
marker completo foi registrada, não aprovada trocando seu pin.

Diagnóstico independente baseline/prévia:533mapas,622mapas auditados,
86175células de água,17SCCs nos dois;1955outputs idênticos byte a byte, IDs,
origens/dimensões preservados. Os sete pixels autenticados não viram conserto
físico porque estão nas máscaras nativas das reservas. Não atribuir os15->10
componentes do raster abstrato à rede do jogo. Fonte/graficamente histórico,
não prova de viagemROM.285testes atlas passaram neste primeiro lote.

Arquivos novos: atlas_surf_occluded_routes.py, diagnose_atlas_occluded_routes.py,
test_atlas_surf_occluded_routes.py, fixture portátil171, relatório/gz em
docs/design/atlas-surf-layout/occluded-routes-review e registro em
errors/2026-11-16-cave-underlay.txt. Prévia exige preview_output e não pode
materializar fonte. Fonte normal e cinco ROMs/save mantidos.

Último concluído: reparar/reproduzir a extração WIP e provar seu efeito nulo
na candidata física atual. Incompleto: as17SCCs, Three/costas/projeções,
saves/ecologia/visuais/edições e provas de release. Próximo: estudar e testar
a franja nativa completa das cavernas, mantendo core/bancos/atlas, depois
build privado/freeze e provas reais. Não abrir o PR nem promover flags finais.

> Entrada consolidada e atual para a próxima janela: [Aqui/README.md](../Aqui/README.md).
> Estado até o checkpoint1bf71eda2d8276a377e38e84cc4baaaad070c085.
> Atualização atual: guia e pasta Aqui sincronizados também no ZIP; integridade conferida. ROMs/save não foram alterados.

Atualizado em 15/11/2026 (UTC). Este é o ponto de entrada permanente para
outra IA ou outro ambiente. Atualize-o a cada lote verificado, antes do
checkpoint remoto. Mantenha o pedido pendente até a entrega completa.

## Estado executivo verificável

As **cinco ROMs desta branch foram atualizadas** para a candidata **172 /
atlas-surf-layout**: quatro edições, TESTE, save e ZIP. A base anterior validada
é **171 / generated-area-review**. A geografia global continua em correção;
não existe release 172 final validado. O workspace antigo não foi recuperado e não foi
apagado, resetado, substituído nem arquivado por esta tarefa.

Repositório: https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR
Branch de trabalho: `fix/atlas-surf-layout`.
Base do jogo: `7ec174b8f7d0c621ec9a60d8b771619e86628889` (PR #108).
Checkpoints de reconstrução: `c03dac777eae6199d4be2643f77d4c862c111851` e
`f0860a7434112f0a16ed0f413322ee3240479a6b`.
O [PR #109](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/pull/109)
foi integrado externamente em `9db77933fba27108b00e4d717219e5d01c165df6`.
Esse merge preservou ferramentas e documentação, sem atualizar as ROMs.
O pedido mais recente exige **PR normal, sem rascunho**, mesmo durante a
continuidade; suas pendências devem estar explícitas no corpo do PR.
O PR normal [#110](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/pull/110)
foi integrado externamente em `5dc9e1b1273515f7837c1ba7013273157e641aec`.
Ele incluiu diagnóstico, ferramentas e documentos, sem publicar ROM172.
A branch foi atualizada por fast-forward, preservando o trabalho. O [PR normal #111](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/pull/111)
está aberto para a integração, com pendências explícitas. Push conferido:
`3ae46505cc076d0ad9a9582f0791f1fd6f3ca860` (inclui as cinco ROMs).
O reparo atual da consulta às provas históricas está descrito no fim deste guia.
Os binários atuais e suas provas estão em [roms/CANDIDATA-172.json](../roms/CANDIDATA-172.json);
boot passou nas cinco e a TESTE passou Continue → salvar pelo menu → Continue.
O ZIP contém este guia e as provas atuais. A publicação final/Pages permanece
pendente, sem promoção artificial dos contratos.

O documento histórico completo recebido está em
[RETOMADA_TECNICA_POKEMON_JOURNEY.json](RETOMADA_TECNICA_POKEMON_JOURNEY.json).
Leia as 35 seções e siga `recovery_plan`, usando este arquivo para distinguir
o estado atual dos relatos do ambiente antigo. Só os dois identificadores
privados foram omitidos da cópia pública; o original integral foi salvo fora
do Git como `/workspace/RETOMADA_TECNICA_POKEMON_JOURNEY.json`.

O usuário acrescentou o delta integral
[ULTIMO_PEDIDO_POS_PR108.json](ULTIMO_PEDIDO_POS_PR108.json), com 21 seções.
Ele fixa o pedido principal: corrigir a malha física gerada conforme o atlas,
sem mexer na arte e sem usar apenas GPS para esconder o defeito. Suas
contagens e resultados de execução são históricos; não substituem provas
atuais. A referência histórica a rascunho não revoga o pedido posterior de
PR normal. Último checkpoint remoto conferido antes deste lote: `bd8c477d9145e44e56e687900de35f7f67220537` (integrado no merge110 acima).

## Pedidos do usuário e resultado

### Último pedido de continuidade, completo

> Continue o progresso, o outro ambiente deixou esse documento. Abra um pr de verdade, e não um em rascunho. Crie um documento dentro no jogo tbm, totalmente técnico, pra próxima I.A. em outros ambientes entender do que se trata, dessas regras, do que fazer, e do último pedido completo, resolvido e do último pedido incompleto, não finalizado também, sempre atualizando ele.

Atendimento nesta etapa: JSON histórico salvo, este guia criado, leitura
obrigatória registrada em AGENTS.md e inclusão dos documentos no empacotador
do jogo. O PR #110 foi aberto como normal e seu estado foi confirmado.
A manutenção contínua deste guia
é um requisito permanente, não uma tarefa que termina com sua criação.

### Últimos pedidos resolvidos

- “Mas eu quero que atualize as roms com as modificações feitas, já pedi.”:
  as cinco ROMs foram recompiladas e substituídas nesta branch, com ZIP, save
  TESTE e manifestos de candidata. O PR normal #111 recebe esses arquivos.
  Isso conclui o checkpoint de binários solicitado, sem concluir a correção
  global do jogo; os resultados e hashes atuais estão no fim deste guia.

- “Conecte ao meu github” e seleção do repositório: conta e acesso de
  leitura/escrita confirmados para `brunotellesbt-sys/AiKalicaAiCrlBR`.
- Subtarefa da retomada: reconstruir uma base operacional verificável da
  revisão 171. As 171 camadas, os 32.250 inputs e a compilação ARM foram
  reproduzidos. ROM e ELF coincidem exatamente com os hashes históricos.
- Preservação remota dos dois primeiros lotes: pushes confirmados, PR #109
  criado e posteriormente integrado. Isso não recuperou os arquivos antigos.
- Pedido de 14/11 para documentação técnica permanente e PR normal: guia e
  JSON no repositório, AGENTS atualizado, inclusão no ZIP verificada,
  checkpoint 6aa7e90 e PR #110 normal confirmado. O pedido principal de
  corrigir e entregar o jogo continua incompleto, como descrito abaixo.

### Pedido principal incompleto — manter aberto

> O trabalho pendente é corrigir o jogo, especialmente a geometria das rotas de Surf, os acessos e os defeitos visuais, validar as ROMs e entregar as alterações pelo GitHub. Configure apenas o necessário para executar esse trabalho e prossiga autonomamente.

O escopo completo desse pedido, regras e roteiro constam no JSON histórico,
especialmente `primary_user_goal`, `latest_generation_plan`,
`completion_order`, `release_contract` e `earlier_user_requirements_to_preserve`.
A entrega só termina com geografia correta, cinco edições atualizadas,
provas atuais, save TESTE, ZIP, manifestos, navegador, Pages e PR. Não pedir
ao usuário que reconte o histórico ou execute os comandos técnicos.

Resumo fiel confirmado no último delta recebido:

> Consertar as rotas de Surf geradas para corresponderem ao mapa-múndi. Não alterar o mapa-múndi. Se necessário, mudar posição, formato, dimensão, conexões e acessos das rotas físicas.

Essa confirmação preserva o escopo principal. Não reiniciar ginásios, torneio
ou conteúdo integrado, nem reduzir o problema a mais uma passagem local.

## Regras permanentes

Leia `AGENTS.md`, `.agents/skills/gba-map-review/SKILL.md`, `errors/README.md`
e o RESUMO de `docs/AJUSTES-GBA.txt` antes de modificar mapas. Consulte
`assets/tiles/` e `tools/hoenn/inspect_map_tile.py`; IDs dependem dos bancos.

1. **Não alterar a arte do mapa-múndi.** Corrigir posições físicas, formatos,
   distâncias, direções, conexões e acessos. Ciano é o jogador; vermelho é o
   cursor. O nome sob o cursor não prova a localização do jogador.
2. Não usar GPS para esconder uma rota física errada. O erro de referência é
   Sea01(44,10), GPS(137,55): dez passos UP deslocavam vinte pixels para leste.
3. Escala de oito tiles por pixel; corredores de seis; posição afim global.
   Evitar tabelas novas de GPS por célula; limite da ROM: 32 MiB.
4. IDs append-only; manter IDs aposentados para saves. Nos grupos novos,
   `mapNum<100`; tanto `WarpData.mapNum` quanto `mapGroup` são `s8`.
5. Preservar objetos inteiros, eventos, NPCs, barcos, grafismos, atributos,
   paletas, animações e missões já integradas. Não gerar desenhos novos.
6. Não apagar ou limpar preparações parciais sem diagnóstico e preservação.
   Não editar árvores congeladas por hardlinks compartilhados.
7. Não compilar, gerar nem empacotar enquanto leitores usam o mesmo source,
   ELF ou ROM. Congelar bytes antes das provas e conferir hashes ao terminar.
8. Declarar fixtures iniciais. Depois delas, viajar por controles; getters
   read-only podem usar trampoline declarado. Não escrever posição, altura,
   câmera, VRAM ou resultado para aprovar um percurso. A bridge não passa
   automaticamente argumentos extras além dos quatro registradores ARM.
9. Não promover hashes, flags de aprovação ou NATIVE_CONTRACT_FINALIZED para
   aceitar trabalho incompleto. Capturas antigas não validam uma nova ROM.
10. Atualizar este guia e `errors/ESTADO-DA-TAREFA.txt`, verificar, commitar,
    fazer push e conferir SHA remoto a cada lote. PR normal foi pedido
    explicitamente; abrir o PR não significa publicar uma ROM incompleta.

## Arte imutável: hashes dos bytes reais

Os hashes são dos bytes little-endian das arrays interpretadas, não do
header completo nem de sua serialização JSON. A base reconstruída coincide
com os quatro valores recebidos:

| Array | SHA-256 |
| --- | --- |
| sWorldTiles | 09e5334176c31cc5c6fa30ed9a2e46b6f90df524ebfa0a92b3f2403742fa7b9f |
| sWorldTilemap | ae2c327dad6d9ab1a1897369b793969e1229d18f45d0add22a79e4ba5a7a3196 |
| sWorldDetailPixels | a7a9ce35ca044ee2df75bd49878a79536fa42f05fb1cdb0cd0593593db3b58f2 |
| sWorldPalette | da38567f7f701d0d76c5c53ef00407fc6eeb75632efdf6121590b9b2f7aca73a |

## Arquivos reais desta reconstrução

| Módulo | O que existe agora | Limitação |
| --- | --- | --- |
| restore_generated_area_review.py | Reaplica/valida a cadeia 171, preserva e recusa inputs alterados | Não recupera o ambiente antigo |
| atlas_surf_truth.py | Decodifica arte, hashes dos bytes e classificação com testemunhas explícitas | A classificação física dos 45 pixels nativos falta |
| atlas_surf_geometry.py | Raster afim e chunks/conexões sem GPS por célula | Não integra cenário, atores ou adaptadores |
| validate_atlas_surf_layout_plan.py | Auditor independente do raster, eixos, distâncias, IDs e emendas | Prova do plano, sem certificação source/ROM |
| atlas_surf_layer.py | Materializa chunks com doadores de banco explícitos e IDs preservados | Não aposenta a rede antiga nem move os eventos |
| atlas_surf_runtime.py | Índice direto de mapa, bins espaciais de 32 tiles, GPS e hook visual | C dos chunks com stride 8; desempenho na rede final pendente |
| atlas_surf_physical.py | Clipping de cópia, halo físico por dono global, prioridade de costa nativa e guarda de conexão | C e travessias nativas de três mapas passaram; repetir na rede final |
| prepare_atlas_surf_diagnostic.py | Prepara três mapas privados em L, um com quatro tiles de largura | Fixture sintética, sem substituir a geografia real ou release |
| atlas_surf_ecology.py | Aliases explícitos dos pools/habitats e header nativo | Auditoria de gatilhos, áreas Dex e Gen4/Gen9/TESTE final falta |
| atlas_surface_batteries.py | Código da migração 2 e validação dos destinos | Não é o harness histórico de baterias; Save/Continue nativo falta |
| atlas_surf_source.py | Lê bancos/terreno e compila o enum/flags C nativo, detectando alterações dos inputs | Componentes locais, sem certificado do motor |
| atlas_surf_coasts.py | Inventário dos 273 IDs antigos e fechamento exato de duas células de Route114 em overlay | Não aposenta nem reloca mapas na candidata |
| atlas_surf_adapters.py | 33 componentes costeiras candidatas em 29 hosts; 32 com contato de altura compatível | Ever Grande requer revisão; nenhum novo destino atribuído |
| atlas_surf_pois.py | 18 portais recíprocos, cinco Dive e sete portos com terreno real | Inventário, sem criação dos novos acessos |
| inventory_atlas_surf_parent.py | Relatório reproduzível vinculado a 1.699 inputs e ao contrato completo 171 | Não prova conectividade global nem ROM |
| atlas_surf_native_scenery.py | 17 células e gráfico privado de Birth, corpo bloqueado | Prova do corpo passou no diagnóstico v2; repetir na candidata final |
| validate_atlas_surf_physical_native.py / verify_atlas_surf_physical_native.py | Quatro travessias, timing em frames, direção, diagonal, bloqueio e pixels | Diagnóstico de três mapas, sem certificar escala436 ou release |
| validate_atlas_surf_birth_native.py | Viagem por controles, avatar, bloqueio, Surf e Harbor | Repetir sobre o artefato final |

As APIs reconstruídas diferem das antigas descritas no JSON. Não supor que
um nome de módulo significa recuperação ou equivalência de implementação.
POIs/costas/adaptadores têm inventários e APIs de integração. Dive, cenário,
SCC e auditoria ecológica agora existem, com testes C/source; a aplicação à
rede completa ainda está pendente. Faltam registros concretos de todas as
costas, colocação completa de cenário e candidata integral, contrato172 e
pipeline final de publicação. Não confundir módulos existentes com release.

O diagnóstico de todos os pixels azuis produz 347 chunks, 74.688 células de
água e 15 componentes. Inclui pixels nativos e ícone; **não é plano final**.
Não alterar regras para obter os números históricos 436/273/33/171.

## Base e diagnósticos disponíveis nesta máquina

Não presumir que `.local` existe no ambiente seguinte. Verifique cada arquivo.

| Caminho | Conteúdo |
| --- | --- |
| .local/generated-area-review-src | Fonte 171 estável, sem compilar nessa árvore |
| .local/generated-area-review-restored.json | Relatório dos 32.250 inputs e 171 markers |
| .local/review171-build-src | Cópia privada compilada, ROM/ELF 171 exatos |
| .local/review171-build.log | Build base; ROM usada 32.647.568 bytes (97,30%) |
| .local/atlas-smoke-build-src | Dois pixels de atlas num chunk isolado, sem ligação à rede completa |
| .local/atlas-smoke-build.log | Build diagnóstico; não é candidata final 172 |
| .local/atlas-birth-smoke-native/birth-native.json | Prova nativa de Birth e capturas ligadas à ROM diagnóstica |
| .local/atlas-smoke-v2-src | Nova cópia com corpo de Birth bloqueado, stride 8 e guard ecológico corrigido |
| docs/design/atlas-surf-layout/diagnostic-birth-native | Relatório e capturas v2 preservados no Git; explicitamente diagnósticos |
| .local/atlas-reconstruction-tests.log | Testes atuais da infraestrutura de reconstrução |
| .local/ci-python/bin/python | Python com Pillow 13.0.0, numpy 2.3.5 e scipy 1.16.3 |
| .local/ci-env.sh | Toolchain ARM 14.2.1, binutils e dependências locais |
| .local/mgba-bridge-ci.so | Núcleo mGBA 0.10.5 e bridge preparada |

Base 171:

```text
ROM:    52156af727381fb5b47dacf83f8f57696e05dae05c4971368310b98515eba935
ELF:    000a4795be90877c83c4b133b3efa5234d042e8414e832d5e0e687ae4304bd46
marker: a5e99f28bc3fbb682a496561a48a0334609afe4c4651cf6b5f8b5a015ad34fa9
inputs: d3a06e90f222f83a3e7778df52895594f6bd02719a8bc925151d7d80bfa1fed7
```

Diagnóstico de integração (marker `.journey-atlas-stage-smoke`):

```text
ROM: f424aaf4511161d83f6bf87f886e4665e5a82e6f0b8310ae2476f92ce57daeda
ELF: 02f7af0b36a04101e9365894f1caecf9a66a6bffb3ed645d581d3f8cf10d2358
```

Esse smoke usa um chunk isolado e uma relocação sintética. Não distribuir
essa ROM, não transformar o mapeamento sintético em migração final e não
reutilizar suas provas para outra candidata. Sua compilação precede os
ajustes posteriores do stride 8 e da ordem do guard de espécies de evento.

O novo smoke v2 também usa dois pixels de atlas em **um único chunk**;
não há prova de travessia entre chunks nesse diagnóstico. Compilou com
stride 8 e o guard ecológico corrigido:

```text
ROM: b058983d8c07cb7a501d426592dd1ed574cd4858880da94cd52c5f63d8c29fa7
ELF: 8fc3803a6cec06ff72ca07eae435658b6e29836d7abaaa6d99b94daec8c6ccb0
ROM usada: 32.649.504 bytes (97,30%). EWRAM: 245.436; IWRAM: 28.660.
```

Fonte, ROM e ELF v2 ficaram estáveis durante a prova de Birth. Ela passou
com bloqueio do corpo contra Surf, saída/retorno pelo lado, Harbor nos dois
sentidos, pixels de cabeça/corpo/pés e bloqueio de pedestre na borda.
O relatório e seis capturas estão no diretório diagnóstico versionado acima;
o resultado mantém `diagnostic_build=true` e `final_release_validated=false`.
Uma repetição com vínculos completos conferiu, antes e depois do percurso,
os hashes da ROM, ELF, marker e dos 21 inputs preparados desse smoke. Seu
relatório local está em `.local/atlas-birth-smoke-v2-bound-native`.

Comandos úteis, sem substituir a inspeção dos arquivos:

```sh
git status --short --branch
git ls-remote origin refs/heads/main refs/heads/fix/atlas-surf-layout
df -h /workspace
df -i /workspace
free -m
.local/ci-python/bin/python tools/hoenn/restore_generated_area_review.py --source .local/generated-area-review-src --verify-only
.local/ci-python/bin/python -m unittest discover -s tools/hoenn -p 'test_atlas_*.py' -v
```

O proxy do sandbox recusava Git e o socket Docker; as mesmas operações
funcionaram fora do sandbox com autorização da plataforma. Não extrair tokens
nem contornar TLS/proxy. Esse problema não explica o 404 do ambiente antigo.

## Provas atuais e limites

64 testes de plano, geradores, materialização, runtime, halo físico, ecologia,
migração C e inventário nativo passaram no lote atual. Runtime: todos os 65.536 IDs e centenas de milhares
de coordenadas; divisão negativa usa floor verdadeiro. Migração C: versões
0/1/2, Treasure +8 uma vez, jogador, cinco referências, warp por ID, view e
idempotência. Um teste adicional verifica documentos legíveis no plano do ZIP.
Esses testes não são baterias do emulador.

Birth na primeira ROM diagnóstica: ponta de madeira, avatar com pixels nativos,
pedestre bloqueado na borda, saída com prompt Surf, retorno para Harbor,
volta à ilha por controles e hashes ROM/ELF intactos. NPC/progresso/posição
inicial e supressão de encontros foram fixtures. Não é campanha completa,
nem prova final das cinco edições, animação de todas as praias ou Save/Continue.
O JSON posterior esclareceu que o corpo 5x3 deve continuar bloqueado. O
primeiro reparo abria água nesse espaço; foi substituído por corpo inteiro de
madeira preservando todos os bits de colisão/altura. A prova foi repetida e
passou na v2, incluindo o corpo bloqueado, sem reciclar o resultado v1.

## Inventário físico da base 171, reproduzido nesta etapa

Relatório versionado: [parent-inventory.json](design/atlas-surf-layout/parent-inventory.json).
SHA-256: `19c48184ecc6e3ab80e30cf0f2ec387af50a4cdd616adc721677f9cccb81eeac`.
Manifesto dos 1.699 inputs lidos pelo inventário:
`90f69251d9080c45778560214cfe1c39bf74d7f11544ee15f578e78ed13bc8e7`.
O contrato completo dos 32.250 arquivos da base 171 foi verificado antes e
depois; nenhuma fonte foi alterada e as quatro arrays do atlas coincidem.

Os 273 IDs derivam dos dados: 266 mapas oceânicos Journey ativos e sete
exteriores de portos antigos sem eventos. O protótipo isolado HoennCrossing
fica fora. O Shipyard (96,40) conserva porto, nove atores e warp completos;
seu centro azul autenticado de ícone não vira rota oceânica duplicada.

Das 56 interfaces antigas com mapas preservados, as células de Surf reais
formam 33 componentes candidatas em 29 mapas nativos. Uma tem revisão de
altura pendente: EverGrandeCity, componente 2, 16 células; os 11 contatos em
(39,60)..(39,70) têm `0x3170` (altura 3), enquanto JourneySurfLink00500 tem
`0x1170` (altura 1). Não mudar alturas nativas indiscriminadamente nem contar
essa borda como passagem aprovada. As seis interfaces sem par de água e o
fechamento rejeitado de Route114 também estão explícitos no relatório.

As 18 entradas têm warps de retorno verificados contra os eventos reais.
As cinco Depth preservam portal, entrada/saída e âncoras fixas. Os sete portos
usam sementes secas/molhadas reais e o deslocamento histórico Treasure +8
uma única vez na leitura dos metadados. Isso ainda não redireciona a balsa.
A âncora fixa do interior Artisan é (119,105); ela não substitui o ponto de
acesso (119,104) na borda do ícone nem autoriza abrir oceano sob a caverna.

Nove testes novos cobrem enum C implícito, cutoff/width de banco, colisão,
alturas 0/1/3, piscinas separadas, offsets positivos/negativos, conexão sem
retorno, portal com piso 0, alteração durante leitura, Route114 exata e
Treasure +8 sem mutação do parent. Total atual: 55 testes atlas e um teste
de empacotamento da documentação. Nenhuma ROM pública foi substituída.

Comando de reprodução somente de leitura:

```sh
.local/ci-python/bin/python tools/hoenn/inventory_atlas_surf_parent.py --source .local/generated-area-review-src --output .local/atlas-parent-inventory.json
```

## Halo físico: diagnóstico compilado e validado

`atlas_surf_physical.stage(layer, plan)` deve rodar após o runtime indexado.
Limita fonte/destino antes de formar ponteiros em FillConnection, preenche o
halo pelos retângulos globais reais e preserva todas as células do mapa atual.
O índice direto por layout evita depender de uma posição de save intermediária.
Costa nativa direta precede o background Atlas; tradução desconhecida ou
conflito fica indefinido. Bits de altura/colisão são preservados, inclusive0.
Uma célula diagonal visível não cria conexão de movimento: a borda exige o
vizinho direto correto naquele offset. Cópias entre mapas históricos preservados
continuam no caminho original do motor.

Cinco testes C executados:500 retângulos solicitados com origens negativas e
limites independentes, mapa estreito, célula diagonal, costa nativa, terreno
runtime, caminho sem conexão, alvo errado, header obsoleto,64 combinações de
altura/colisão e tradução desconhecida. São shims do motor no host; não provam
câmera, VRAM, desempenho ou viagens na ROM. A prova nativa abaixo cobre o
diagnóstico. Mais quatro testes rejeitam evidências alteradas ou promoção a
release. Total atual:64atlas+1continuidade.

Comando reproduzível do preparador, exigindo um destino novo:

```sh
.local/ci-python/bin/python tools/hoenn/prepare_atlas_surf_diagnostic.py --source .local/novo-diagnostico-privado --clone-from .local/review171-build-src
```

O preparador verifica o parent171 antes/depois, cria cópia sem hardlinks e
recusa qualquer destino já existente, inclusive parcial. A fixture tem três
mapas em L, um com largura4, derivada de cinco pixels sintéticos. Não é a
classificação real do atlas. A migração limitada incluída é fixture sintética,
**nunca mapeamento de saves para release**. O build diagnóstico e as provas
abaixo já terminaram; não extrapolar seus resultados para a rede completa.

## Próximo trabalho técnico, em ordem

1. Conferir o merge do PR normal #110 e o PR seguinte de integração; preservar cada
   novo lote antes de operações longas; os artefatos diagnósticos estão no Git.
2. Repetir as provas em cada candidata que mudar: o guard de espécie/evento
   e o stride 8 passaram nos testes C e no build ARM diagnóstico v2.
3. Completar a classificação física dos pixels nativos e do ícone (96,40).
   Costa: quatro pixels oceânicos interiores entre (128,89) e (133,89).
   Artisan: endpoint (119,104) é ícone de caverna, não oceano livre.
   Inventário formalizado e testado: 273 IDs, 18 warps recíprocos de cavernas,
   cinco Dive e sete portos. Há 33 componentes costeiras candidatas em 29
   hosts; 32 têm contato com altura compatível e uma exige revisão em Ever
   Grande. Isso não prova conectividade final nem novas posições.
4. Integrar 157 conjuntos autenticados e 14 ilhotas de trainers, POIs,
   eventos, 18 cavernas e 33 adaptadores. Preservar os 273 IDs históricos.
   Route114: conferir (0,17)/(0,18), 0x1170→0x15F9, sem tocar a margem y16.
5. Integrar o clipping de FillConnection e halo **físico** à candidata final.
   O módulo já compilou em ARM e passou quatro travessias nativas de três
   mapas, incluindo largura4 e terreno diagonal. Repetir com toda a rede,
   bancos/costas, cenários e carga de mapas reais; escala436 ainda não provada.
6. Integrar cinco Dive conforme âncoras/fórmulas do JSON e migração segura de
   todas as posições/warps/saves, incluindo atualizações de templates.
7. Auditoria independente da SCC global e ecologia por gatilho: 383/190
   famílias são metas históricas; 403/200 eram só união de pools. Preservar
   269 células de grama sem criar ilhas arbitrárias; corrigir áreas Dex.
8. Preparar candidata final identificada, medir recursos, compilar, conferir
   32 MiB e congelar source/ELF/ROM. Provar a eliminação da pausa real, sem
   aumentar só o timeout. Repetir Birth, sete portos, viagens, colisão/câmera,
   cavernas, Dive, ecologia, animações e baterias antigas/novas pelos controles.
9. Congelar cinco edições, executar 12 provas principais, revisar mapas
   inteiros, atualizar ROMs/save TESTE/ZIP/manifestos, navegador e stage_pages.
10. Atualizar docs/errors/este arquivo com hashes finais e limites; enviar
    checkpoint remoto e manter PR normal com descrição do resultado real.

## Como manter este documento

Após cada lote, registrar data, pedido literal novo, escopo autorizado,
último pedido totalmente concluído, pedido ainda incompleto, commits/PRs,
arquivos reais e ausentes, comandos/resultados, hashes, fixtures, limitações
e próximo passo concreto. Nunca substituir pendências por um resumo vago.
O JSON recebido é um relato histórico; atualizar o estado aqui e em
`errors/ESTADO-DA-TAREFA.txt`, preservando essa distinção.

Este guia e o JSON técnico integram a documentação do pacote ZIP do jogo.
Mudanças só de continuidade não justificam recompilar ou publicar ROMs.


Registro da preparação do diagnóstico físico: o primeiro destino
`.local/atlas-physical-smoke-src` foi preservado sem marker, após a guarda do
preparador rejeitar uma suposição incorreta sobre o banco doador. A fonte
real171 usa `gTileset_General_Frlg` + `gTileset_IslandHarbor_Frlg` em Sea00;
a guarda agora confere esse par e o comportamento Surf compilado.
Nova cópia `.local/atlas-physical-smoke-v2-src` preparada com28inputs e3mapas.
Marker SHA256 `1d38cf4d7ce85cb4bebb122fb6338efeb797a16c18d56758f712015d3bc84f17`.
Parent171 íntegro antes/depois. Esse foi o checkpoint anterior ao build;
a execução posterior foi concluída, como registrado abaixo. Nenhum destino anterior foi apagado ou reutilizado.


Resultado atual do diagnóstico físico, congelado antes das provas:

```text
Fonte: .local/atlas-physical-smoke-v2-src (28 inputs preparados)
ROM: 3e4cd81123c776de390c13f6f8c628ed275106ff7fe3c6e07ded4c05e53b081b
ELF: 7429b6ad085531ae5690a1d1496f1216dcc2ac6bfecc74d253cde2f67036c8ad
Marker: 1d38cf4d7ce85cb4bebb122fb6338efeb797a16c18d56758f712015d3bc84f17
ROM usada: 32.652.272 bytes (97,31%); EWRAM245436; IWRAM28660.
```

Prova exportada em `docs/design/atlas-surf-layout/diagnostic-physical-native`:
seis capturas e relatório. A→B, B→C, C→B e B→A passaram por controles; A tem
largura4. Coordenadas coincidiram com o novo mapa3–5frames após publicar o ID;
total24–33frames por caso, incluindo20frames consecutivos de estado estável.
Nenhuma consulta nativa roda no intervalo cronometrado: leitura direta e
controles somente, com timestamps no relatório. O teste rejeita atraso acima
de30frames entre ID e coordenadas, sem aumentar timeout para aceitar pausas.
Isso mede três mapas e **não certifica desempenho da rede final com436**.

Oito tiles para norte mantiveram X e reduziram Y em8; GPS afim reduziu apenas
um pixel emY. Recifes bloquearam Surf. Água/collision/altura do vizinho de
largura4 apareceram antes da entrada. O terceiro mapa diagonal teve terreno
físico correto, quatro quadrantes BG e64pixels nativos conferidos; sua célula
não ganhou conexão de movimento. Avatar Surf teve pixels de cabeça/corpo/pés
comparados com a captura, além de flags/altura.

O verificador independente confere frames, ausência de queries durante o
timing, direção, capturas, pixels BG/OBJ e vínculos com os28inputs, marker,
ROM e ELF atuais. Os quatro testes de contrato rejeitam adulteração de pixels,
hashes, direção, pausa longa, query no intervalo ou promoção desse diagnóstico
para release. O primeiro export sem timestamps foi preservado localmente;
a prova versionada foi repetida com os vínculos completos.

Birth foi repetida na MESMA ROM nova e passou, com seis capturas adicionais
em `diagnostic-physical-birth`; relatório anterior v2 permanece preservado.
Ponta/corpo de madeira, pedestre/Surf bloqueados, saída/retorno pelo lado,
Harbor nos dois sentidos e pixels do avatar. Isso continua sendo prova local
de fixture, sem Save/Continue, campanha completa ou cinco edições finais.

Reverificação somente de leitura:

```sh
.local/ci-python/bin/python tools/hoenn/verify_atlas_surf_physical_native.py --report docs/design/atlas-surf-layout/diagnostic-physical-native/physical-native.json --source .local/atlas-physical-smoke-v2-src
```

O ambiente reiniciou durante a exportação e voltou disponível; os arquivos
foram conferidos novamente. O ambiente antigo perdido não foi recuperado.
Última medição:1,7GiB e97.983inodes livres; medir antes da próxima preparação.


## Última instrução do usuário e checkpoint de integração

O usuário observou literalmente: “Continue, só achei estranho uma coisa,
nenhuma rom atualizada. Última semana passada.” Em seguida: “Continue os
trabalhos”. A observação é correta: as ROMs públicas ainda são171. A ROM nova
compilada e provada até agora é o diagnóstico de três mapas, sem a rede
completa. Não foi entregue172 final. Prosseguir integrando o jogo; não voltar
à configuração de editores nem encerrar o pedido principal como resolvido.

Última entrega totalmente concluída: PR normal110 integrado, base171
reproduzida, diagnóstico do halo físico e Birth com hashes/capturas preservados.
Último pedido incompleto continua a rede de Surf conforme arte fixa, com
acessos/save/ecologia e todas as cinco ROMs/publicação verificadas.

O lote posterior ao merge110 passou141 testes atlas e1 teste de continuidade.
Inclui código pronto para integração, ainda sem nova ROM integral:

- `atlas_surf_plan.plan_reserved_geometry`: recorta retângulos ordinários ao
  redor de reservas exclusivas de objetos completos, sem cortar cenário para
  caber em32 tiles. Máscara de água nativa é autoritativa; terra nunca vira água
  porque o raster passava ali. Obstrução de corredor exige evidência explícita
  e continua sujeita à SCC/ROM. Margem gráfica de 9 tiles evita banco desconhecido antes
  de mudar de mapa. Grupos seguem100 mapas e coordenadas assinadas válidas.
- `atlas_surf_scenery`: extrai terreno, bancos, callbacks, sprites e eventos;
  preserva 379 componentes candidatas (18 com portal, 140 de terreno, 196 de decoração e 25 de atores),
  com 478 componentes de limites registradas separadamente. Isso não força os
  números perdidos157 + 14; colocação final e exceções Dive ainda são auditadas.
- `atlas_surf_adapters`: ligações nativas recíprocas e transições locais3→0→1
  somente no adaptador novo, sem nivelar a água nativa. Registros concretos33
  ainda em elaboração. Continentes nativos NÃO têm embedding uniforme de 8 tiles por pixel; a
  escala de 8 é da malha nova. Registrar interfaces locais por arte/âncora/costa,
  com direção e terreno autênticos; não inventar prova de antigoGPS.
- `atlas_surf_dives`: cinco patches/75células, transformação global↔Depth,
  GPSDepth afim e hook anterior a GetMapConnection. Preserva DoDiveWarp,
  Depth/NPC/portais; remove somente 5 pares antigos. Treze testes em C e no source
  passaram; ainda precisa execução na ROM final. Doador Emerald autenticado;
  nunca copiar0x14F para FRLG como IDuniversal.
- `atlas_surf_reachability`: CSR/SCC compacta, alturas/colisão/bancos,
  conexões/warps reais e requisitos explícitos. Dezessete testes iniciais e
  diagnóstico real3 mapas passaram source-only. O suporte às transformações
  Dive novas está sendo integrado; não aceitar falsas conexões iguais antigas.
- `validate_atlas_surf_ecology_source`: enums, predicados e pools C reais
  reproduziram383 na Gen9 e 190 na Gen4; união403/200 não significa gatilho. Na fonte 171,
  as 269 células de grama estão em3 mapas: Sea05 = 17 (bbox [6,38]..[12,42]),
  Sea08 = 126 (9,31..27,42), Sea09 = 126 (9,26..27,37). A divisão em 6 trechos era
  do plano 172 perdido. Preservar essas três fontes/donos em reservas específicas.
  O DEX remove somente claims ordinárias aposentadas sem gatilho demonstrável
  e exige testemunhas finais alcançáveis para substituir as efetivas.
- `atlas_surf_classification`: proveniência gráfica de 19 pixels azuis regionais
  foi reconstruída semGPS. Isso NÃO prova propriedade física desses 19, nem a
  contagem histórica de 45. A classificação nativa final depende das interfaces
  e testemunhas físicas/retorno. Não forçar número para aprovar candidata.
- `atlas_surf_ports`: sete destinos C do Seagallop e sete warps de chegada antigos
  passam aos tablados secos autênticos, com Treasure +8 lido uma vez. Stage em
  memória da fonte 171 passou; cena, NPCs, terminais e outros destinos intactos.
- `atlas_surf_overlay.OverlaySource`: audita a camada staged sem escrever a
  fonte; qualquer input modificado exige uma visão nova. Enum C staged diferente
  do header realmente compilado é rejeitado.
- `atlas_surf_names`: registra labels dos novos mapas, mantendo as quatro
  arrays da arte byte a byte. Label/posição do cursor não prova local do jogador.

Relatórios completos preservados em JSON.gz determinístico, comSHA do JSON
original e do arquivo comprimido em
[integration-source-checkpoint.json](design/atlas-surf-layout/integration-source-checkpoint.json).
São relatórios do source171 e extração/investigação, NÃO provas de ROM 172.
Leitura portátil: `json.loads(gzip.decompress(Path(caminho).read_bytes()))`.

Trabalho seguinte já atribuído e ainda não certificado: GPS legado em RLE
para migração apenas, retirada dos grids aposentados da navegação, fallback
seguro para os 273 IDs, preenchimento das reservas e registros de costa. Depois,
preparar candidata íntegra, auditar e compilar; as cinco ROMs só mudam após as
provas finais. Não publicar o diagnóstico como se resolvesse a rede completa.


Diagnóstico dos cinco Dive, preparação em andamento posterior ao checkpoint111:
`prepare_atlas_dive_diagnostic.py` criou cinco probes isolados, sem classificar
ou publicar a rede final. A cópia privada anteriormente chamada
`.local/atlas-physical-smoke-src` foi verificada novamente:32.250inputs e ROM/ELF
171 exatos; não continha camada172parcial. Foi preservada por renomeação para
`.local/atlas-dive-smoke-src`, sem apagar arquivos. O marker histórico
`.journey-atlas-route-tracking` pertence à cadeia171 e foi autenticado; só
markers Atlas novos impedem reutilizar uma cópia limpa.

A primeira seleção do doador mostrou que Route127 não contém a pedrinha1F9,
embora tenha o banco correto. O preparador agora lê água/pedra inteiras de
JourneyHoennNorthSea e o DeepWater real de Route127(72,49), com os MESMOS
bancos Emerald General/Mossdeep. Log da tentativa sem pedra foi preservado.
São42inputs preparados, incluindo cinco transforms Dive e os sete destinos
de balsa. Marker SHA256:
`977de91864b104dcfa8f1f8d791075d9a618db0c20f86abf9b4172292880de4c`.
Build ARM e prova nativa desse diagnóstico ainda pendentes neste checkpoint.
Essa preparação não comprova geografia global, migração ou publicação172.


## Resultado nativo dos cinco Dive no diagnóstico

A preparação anterior já compilou e seus bytes ficaram congelados:

```text
Fonte: .local/atlas-dive-smoke-src;42 inputs preparados.
ROM: dc80c3a05901ba2dcf0e963d7002ac1b884ad674eb9d4239a01e513d7355a016
ELF: 2c55a6dd4251cd52ab6ab5843c0e90f92b22d4caeb856426cfa02304702cf13c
Marker: 977de91864b104dcfa8f1f8d791075d9a618db0c20f86abf9b4172292880de4c
ROM usada:32.653.064bytes(97,31%);EWRAM245432;IWRAM28660.
```

`validate_atlas_surf_dives_native.py` passou os cinco casos por controles:
Surface→Depth, entrada real no santuário, saída e Emerge→Surface. O deslocamento
local foi preservado nas duas direções. B não emergiu sobre recife nem célula
sem dono. Cada caso teve fixture inicial explícita de party/progresso/posição,
Surf e encontros; após a partida não usou setters, warps, FieldEffectStart ou
TrySetDiveWarp como consulta. Dive e Emerge foram iniciados por A/B e diálogos
nativos. O piso0x0364 do santuário foi aceito em altura0; avatar/pixels reais
foram conferidos. Isso é prova local, não campanha completa ou Save/Continue.

Quarenta capturas, relatório e runner exatamente executado estão em
`docs/design/atlas-surf-layout/diagnostic-dives-native`. O verificador separado
confere as40capturas/pixels, destinos, estados e todos42inputs/marker/ROM/ELF
com o source atual. Índice com hashes em `diagnostic-dives-review.json` e
`diagnostic-dives-frozen.json`.145testes atlas e1decontinuidade passaram;
quatro testes novos rejeitam destino/modo/piso adulterados, imagem inválida,
consulta mutável ou promoção desse diagnóstico a release.

O perfil lido no ROM congelado é maxNational1025, perfectTrainerIvs=true,
reviewMode0. Não é uma prova das outras edições, da TESTE ou dos encontros.
A rede completa ainda não foi preparada/publicada; as ROMs oficiais continuam
171. Conservar este resultado como diagnóstico e repetir no artefato final.


## GPS legado compacto para migração (checkpoint posterior à prova Dive)

`atlas_surf_legacy.py` separa os 273 mapas aposentados da navegação ativa.
Mantém seu GPS exato em RLE indexado e uma máscara nativa de água para auxiliar
migração; bit seco NÃO certifica chão seguro. Os IDs, eventos, layouts e arte
permanecem intactos. Comparação do C real: todas as 235.650 células antigas,
65.536 IDs, clamps e 149 grids retidos passaram. Os dados diminuem de
1.057.272 para 784.870 bytes, economia de 272.402 bytes antes de código/padding.
Isso ainda precisa ser integrado, compilado e validado no Continue real.

Relatório íntegro comprimido e hashes em
`docs/design/atlas-surf-layout/legacy-navigation-review.json`. A visão de fonte
staged também preserva os quatro JSONs nativos sem identidade compilada,
rejeita novos mapas não registrados e qualquer reordenação dos IDs antigos;
a leitura do registro original confere o hash do parent antes da auditoria.

167 testes atlas passaram neste checkpoint (incluindo os registros costeiros
em elaboração); os arquivos concretos desses registros ainda serão congelados
no lote seguinte. Pedido literal mais recente: “Continue os trabalhos”.
Último lote concluído: GPS legado compacto e guarda da auditoria staged.
Pedido principal incompleto: geometria integral, cenários, classificação,
migração funcional, provas finais e atualização das cinco ROMs públicas.
O PR normal111 continua aberto; ROMs públicas seguem171. Próximo: materializar
os 33 acessos e posicionar todos os objetos completos na rede física.


## Colocação concreta de costas e cenário completo

Pedido literal atual: “Continue”. O PR normal111 permanece aberto. Foram
registrados os 33 acessos de costa por arte e terreno reais, com boca, direção,
offset, banco e retorno local autenticados. Nenhum dado de GPS antigo escolheu
os encaixes. Onze testes costeiros passaram. Quatro bocas são mais estreitas
por causa do terreno nativo, e Ever Grande mantém altura3 com transição3→0→1
somente no adaptador novo. A análise separada do GPS antigo encontrou saltos
em32/33 bocas: integração da projeção nativa ainda PENDENTE. Não ocultar esse
problema nem declarar as viagens aprovadas por ter encaixes source-only.

O empacotamento colocou374 componentes inteiras:18 cavernas nas âncoras
originais e356 componentes em82 reservas decorativas. Objetos do mesmo banco
E mesmo dono ecológico compartilham a margem de câmera9, mantendo cada core
inteiro e IDs de NPC sem colisões. Decoração fica ao lado do corredor real,
em oceano da arte, num raio autoral de12pixels da âncora lógica do mapa antigo;
não usa seu GPS interpolado. Os cinco quadrados Dive antigos5x5 são substituídos
explicitamente pelos cinco patches nativos5x3, total75células; nenhum evento
é descartado. Zero componentes sem colocação. Sete testes de empacotamento
passaram. Os13 conflitos residuais entre corredor e terreno seco de cavernas
fixas estão registrados; precisam de SCC e percurso real, sem chamar terra de água.

Relatórios integrais comprimidos, imagem do atlas REAL anotada e hashes em
`docs/design/atlas-surf-layout/whole-layout-placement-review.json`.
Limite: geometria conjunta ainda não materializada/auditada/compilada. Faltam
classificação nativa, ajuste funcional da projeção nas costas, migração real,
ecologia alcançável, ROMs finais e publicação. Último lote concluído:33acessos
e inventário inteiro com colocação. Próximo: aplicar reservas/objetos/eventos
no source staged e auditar acessos globais antes de compilar.


## Composição integral e migração — 15/11/2026 UTC

Pedido literal atual: “Continue”. Último lote concluído: composição em memória,
sem escrita na fonte171, de533 mapas novos/1955inputs preparados,74eventos
(56NPCs) transferidos,273IDs aposentados preservados e migração v2 completa
implementada. Os33 retângulos nativos têm propriedade exclusiva:1.018células
do raster gerado foram removidas, incluindo o recorte dos próprios retângulos
dos mapas novos. Não basta deixar água bloqueada dentro de um mapa sobreposto.
O censo encontra9pixels comnúcleo totalmente nativo e12parciais;35tocamraster,
47incluemfranjas. Esses números são novos, NÃO o histórico45 forçado.

O reempacotamento conserva374stamps em18cavernas+83reservas decorativas;cinco
marcasDive5x5 viram cinco patches5x3 explícitos. Acrescenta7.590células de franja
molhada copiadas de testemunhas nativas adjacentes, preservando palavra inteira,
para não criar piscinas isoladas nos cantos dos objetos. As533 dimensões cabem
no buffer nativo10.240células comhalo (máximoatual5.120), além de coordenadas s8.

O backend mapjson agora aceita native_local_id numérico e mantém local_id como
nome de macro; seu C++ real foi compilado e a saída171 padrão inteira continuou
idêntica. Grupos acumulam os vários objetos no mesmo map.bin sem sobrescrever
os anteriores. IDs, scripts, trainers e flags sobrevivem à troca de índices.
Retirement exige cobertura exata antes de limpar os eventos antigos, desconecta
as faces antigas já bloqueadas e o acesso falso autorizado de Route114; somente
suas duas células pedidas mudam, mantendo a margem y16 e o restante da lagoa.

A migração usa GPS legado RLE uma vez, prioridade de translação dos cores
seguros e destinos reais para todos273IDs. A comparação C conferiu235.650células;
5117pixels legados usam1985destinos (380pedestres/1605Surf),42.612bytes de tabela,
mais980retângulos exatos para6781células. Resgate aproximado máximo22pixels,
declarado para posições sem correspondência segura; não é GPS de viagem nova.
A migração histórica1 permanece uma vez; ID de warp desconhecido usa resgate
explícito pelo mapa, nunca interpreta coordenadas sentinela como posição.
Continue→salvar→Continue no emulador continua PENDENTE.

O auditor Dive lê as tabelas C/índices reais e o hooktri-state antes do lookup
antigo:5sites/75pares transformados passaram sem conexões JSON falsas.38testes
desse auditor e13testes do C gerado passaram. A suíte atlas completa atual
passou244testes; a composição real confere cada palavra dos374stamps, os IDs
numéricos, bancosDive e a ausência de sobreposição com os33patches nativos.
Índice dos relatórios integrais e hashes: whole-layout-composition-review.json.

Pedido principal AINDA INCOMPLETO: SCC global, bancos nas câmeras/divisas,
projeção geográfica NATIVA (grids antigos tinham reconciliação incorreta),
DEX/ecologia alcançável, referências C pendentes, build/capturas/baterias e
cinco edições finais. Não tratar sWorldPoints como coordenadas locais exatas:
o gerador antigo truncava Y>107 e fazia centros artificiais. A auditoria dos
landmarks nativos está em andamento; não esconder conflito ajustando sóGPS.
Os 273 mapas/arquivos antigos permanecem para migração; layouts/IDs não foram
apagados. ROMs oficiais seguem171. PR normal111 aberto. Próximo: concluir
auditoria física global, materializar candidata privada e medir o buildARM;
publicação segue bloqueada até provas atuais, sem promover contratos à força.


## Pedido explícito de atualizar as ROMs — 15/11/2026

Últimos pedidos literais: “Abra o pr com tudo que implementou e modificou nas
roms pra guardar o progresso.”; depois: “Mas eu quero que atualize as roms com
as modificações feitas, já pedi.” A prioridade agora é compilar a candidata
INTEGRAL atual e enviar as CINCO ROMs modificadas no PR normal111, não apenas
código ou diagnósticos antigos. O usuário foi informado de que essa candidata
terá testes/falhas pendentes e não será apresentada como release final aprovada.
Essa instrução permite preservar binários em andamento na branch/PR; não
promover NATIVE_CONTRACT_FINALIZED nem inventar validação ou publicar Pages
como release final. Preservar a171 e seus hashes/bateria para retorno e testes.

Checkpoint anterior remoto c162689b58bceb73923e18077361a7c62c26cc90 confirmado.
Novos códigos: prioridade física da primeira conexão no halo nativo quando há
Atlas, reaplicação depois de LoadSavedMapView mantendo core/runtime, ciano
clipped em y111/desenhado sobre cursor sem mudar coordenadas, auditor C real
entre bancos, obrigações marítimas e acessos curtos autenticados dos cinco
Dive (Origens evita a terra abaixo do glifo). A expansão de água nativa de
cavernas usa somente células Surf reais do doador e respeita os limites do atlas.

A auditoria com bancos autenticados reduziu110componentes para22; os cinco
acessos Dive corrigidos reduziram para17. Isso é FALHA global ainda aberta,
não PASS:14/18 cavernas no diagnóstico de pertinência à componente principal. Seis
portos têm dry/wet na componente principal; Three ainda está isolado na fonte.
O censo sem filtro SCC confirmou383/190famílias e269células de grama novas;
não é prova de alcançabilidade ou ROM. O projetor regional nativo e a proveniência
de rotas ocultas por glifos seguem em desenvolvimento. A arte continua fixa.

Próximo imediato: checkpoint de código atual, clonar PRIVADAMENTE a cópia171
compilada/verificada, preparar, make -j4 com recursos medidos, corrigir erros
ARM, congelar ROM/ELF/marker, exportar quatro regras de geração/dificuldade e
TESTE mantendo supressão, fazer smoke/coldboot possível e atualizar os arquivos
e manifestos no PR com status de candidata e as pendências reais. Não editar
ou compilar enquanto um leitor usa o MESMO source/ELF/ROM; o parent171 segue
intocado. Depois continuar os consertos até a validação final pedida originalmente.


## Cinco ROMs recompiladas para o checkpoint solicitado

Pedido literal: “Mas eu quero que atualize as roms com as modificações feitas,
já pedi.” A candidata integral foi compilada e exportada nas cinco edições;
esta atualização de binários no PR é autorizada mesmo com validação global
pendente. Não é uma publicação final aprovada. Foram261testes atlas aprovados
antes do build e os oito testes da migração passaram após corrigir um erro real
do ABIARM: structs de seis bytes precisam de __attribute__((packed)), pois
APCS arredondava para oito. O compilador confirmou os asserts após a correção.
O parent171 foi preservado; o build usou cópia privada com cache derivado
verificado e nenhum inode gravável compartilhado. O primeiro preparo com o
cache como source foi recusado por um agregado gerado não autenticado; log
preservado, e a fonte passou a ser a171 congelada, com cache só para derivados.

ROM bruta compilada:f2cac1ecb79e23c3b6a6a43e07568b7c5b03579dc265ba99d33bc3bad7940c0e
ELF:618b0556e031fee25a1aace83f33bb8491b7e316ebd910a34f968098b135ba73
Uso:32.920.992/33.554.432bytes(98,11%);EWRAM245456;IWRAM28660.
Três cópias reais da tabela de533chunks/stride8 foram extraídas da ROM e
comparadas com todos os IDs/origens/dimensões preparados; passaram. Relatório:
`candidate-compiled-tables.json`. Os1955inputs preparados foram conferidos.

SHA256 das CINCO ROMs atuais:
Gen1-4Normal:a24b7304d4dda4a7d1abd60849161409468a4a29d00528a9549643333e7cb40d
Gen1-4Hard:a2103c4bebe2f8fecc12d863b16f7e0971fb35040b6cf15bf2f0a95f5275146c
Gen1-9Normal:47a3a75c36b50bcd96584bd7c7ced7f121f68b8e5b14e93338f503c17b7f951f
Gen1-9Hard:14ebe89fc88f3d4d55cc8a48f7ed1edf36bf997a26d397a8c653e5d6320bf36d
TESTE:b7445c29804f36f188e0b753849ac4bb55fa605218c7486c04ee73d3fc7945ae

As cinco passaram cold-boot real por controles até NovaPartida. A TESTE também
passou com a bateria171:Continue→campo→salvar pelo menu→exportar pela API de
bateria→novo boot→Continue. Manteve Mossdeep[0,6],tile[28,18],a pé,altura5 nativa;
não impor altura3 a essa cidade. Bateria nova131072bytes:
36ace517a44bc0315a4a5309054a4913f39e0f1872a073763ba685c3421e5861.
A primeira extensão do runner teve erro de closurePython; corrigido, execução
válida repetida e runner exatamente executado preservado. Nenhuma escrita de
callback/posição/flags/EWRAM foi usada nestes cold-boots ou no menuSalvar.
A supressão global da TESTE foi mantida via sua regra real de ROM; a suíte
completa de encontros/trainers da candidata continua pendente.

Estado de entrega:roms/ e os quatro espelhos de mods/hoenn/versions recebem
os binários novos, a TESTE/save/hash recebem seus bytes atuais, ZIP inclui as
quatro edições e este documento técnico (TESTE separada). Manifesto fica
explicitamente candidate=true,validated=false,scope atlas-surf-layout-candidate.
Não alterar contratos finais ou forçar CI/Pages a aprovar. A171 anterior está
preservada no históricoGit e seus manifests/save em atlas-surf-layout-validation/baseline.

Último pedido concluído neste lote: compilar/exportar/testar boot e salvar as
cinco ROMs modificadas no PR normal111. Último pedido AINDA INCOMPLETO: consertar
e validar toda a geografia/acessos/visuais/ecologia e entregar release final.
A fonte ainda tem17componentes de água gerada;14/18cavernas e6/7portos estão na
componente principal no diagnóstico, mas o validadorglobal permanece FAIL por
não haver uma únicaSCC. Não confundir esse diagnóstico com aprovado. Faltam
underlay autenticado de glifos, propriedade nativa/projeção/registros costeiros,
ThreeIslandPort e demais ligações, revisão visual integral, provas por controles
e edição/TESTE completas, DEX e Pages. Trabalhos readonly de projeção regional
e glifos ainda não aplicados em runtime precisam ser preservados como WIP,
sem afirmá-los incluídos nos binários. Próximo passo: seguir esses consertos
sobre este checkpoint verificável; cada novo build precisa de provas próprias.

Revisão dos auxiliares deste checkpoint: o empacotador vincula cada arquivo
real ao freeze de cinco ROMs antes da cópia; os hashes públicos e o conteúdo
do ZIP são conferidos depois. O projetor regional readonly foi preservado
como pesquisa WIP, sem alterar a candidata: filtra mapas sem identidade
compilada e seu shim define os tipos usados no C nativo. Dois testes, incluindo
cinco casos comparados com o C real da171, passaram. Isso não prova domínio
físico de pixels nem resolve as ligações nativas.


## Continuidade de 15/11: falha de CI recebida após atualizar as ROMs

Última mensagem do usuário: log integral da Actions iniciado em
2026-11-15T16:24:20Z; resumo literal: "Ran 1074 tests in 32.571s / FAILED
(failures=12, errors=13, skipped=34)". Retomar a correção desse diagnóstico
sem desfazer o checkpoint de binários solicitado.

Último checkpoint remoto conferido antes deste lote:
3ae46505cc076d0ad9a9582f0791f1fd6f3ca860 no PR normal111. As cinco ROMs e a
bateria preservam todos os hashes registrados acima. Este lote altera cadeia
histórica, ferramentas, metadados, documentos e ZIP; não recompila o jogo.

Causa confirmada: ao gerar versions.json da candidata, as referências a
provas históricas foram descartadas. Leitores esperavam proofs/previous_* e
flags antigas, ou escolhiam layout202 por não reconhecer o novo escopo. A
comparação221/202 e o SHA203c... se referem ao histórico; não provam regressão
nova da arte, que não mudou. O bloqueio "Unvalidated release" é correto:
as viagens e demais validações172 ainda não terminaram.

Correção: proofs=[] explícito e ponte171 pinada SHAeca26adf...; somente refs
historical_validation e previous_validation são herdadas. Resolvedores
validam caminho/hash/retested=false/ancestral aprovado/prefixo. Históricos
usam seus próprios bytes e SHA, nunca a ROM172. Onze testes anticorrupção do
resolvedor e nove de integridade da candidata passaram. Três casos de atlas
passaram com leitura readonly dos blobs históricos. O novo CLI
verify_atlas_surf_checkpoint.py verifica bytes/profíles, TESTE/save, cinco
coldboots, freeze, tabelas compiladas e ZIP/docs; não aprova gameplay global.

A suíte completa foi tentada localmente via harness readonly de sparse Git:
1011testes,8FAIL,381ERROR,27skipped. A maior parte dos erros locais corresponde
a blobs históricos não materializados no clone parcial, sem fetch automático;
esse resultado NÃO é CI aprovada nem prova de regressão da ROM. Relatório local
.local/CI-repro-hoenn.log. A execução integral de Actions deve confirmar a
correção dos leitores num checkout com todos os arquivos. Não substituir
arquivos ausentes por fixtures inventadas nem omitir falhas do resultado.

CI agora registra integridade do checkpoint, alpha histórica e gate final em
passos distintos. verify_versions(require_seal=True) permanece intocado e
DEVE recusar a candidata; browser/Pages continuam condicionados ao sucesso.
Não marcar validated=true, fabricar provas ou pular o gate para Actions ficar
verde. Registro técnico: errors/2026-11-15-candidate-history-ci.txt, incluído
no ZIP juntamente com este guia e a baseline171 pinada.

Último pedido concluído: atualização e preservação remota das cinco ROMs,
TESTE/save e guia. Lote atual: reparo dos leitores históricos em validação.
Último pedido incompleto continua corrigir todas as rotas/acessos/visuais,
ecologia/DEX, saves e provas172 para a release final. Há17componentes no
último diagnóstico fonte,14/18cavernas e6/7portos na componente principal.
Próximo passo: conferir Actions após o checkpoint deste reparo e seguir as
ligações nativas/ThreeIsland/underlay, sem tratar smoke/boot como prova final.

Classificação dos381erros locais:380FileNotFoundError sobmods/ (237paths) e
1gateExtraGyms legítimo. Dos8FAIL,7são Unvalidatedrelease e1não encontra
shore-animation por sparse. Não houve KeyError nem rejeição de hash/prefixo
no resolvedor. Relatório enxuto:docs/design/atlas-surf-layout/ci-history-repair.json.


Resultado remoto confirmado — reparo dos metadados
Actions43737388074/job132882888189, commit8d1164f296d76294a570c1cff2fcd06b452bda60:
12/12testes sea_routes PASS. Hoenn executou1094testes em30,306s:
8FAIL,1ERROR,34skipped. ZEROKeyError. Os6casos históricos de Fuchsia/atlas
passaram no checkout integral. Os12erros de integração anteriores desapareceram.
A integridade da candidata (cincoROMs/perfis/TESTE/save/boots/freeze/tabelas/ZIP)
e a alpha histórica passaram em passos próprios. O job global continua FAIL:
7casos rejeitam Unvalidatedrelease; Sootopolis exige manifest.validated=true;
ExtraGyms.setUpClass é o únicoERROR e também rejeita Unvalidatedrelease.
São9exigências de aprovação final ainda não satisfeitas. Não torná-las verdes
apenas editandoflags, trocandoSHA, ignorandotestes ou pulandoo gate. Browser e
Pages ficaram bloqueados. Nenhum defeito funcional novo da ROM foi demonstrado
por essas9recusas; a rede física172 já tinha suas pendências reais conhecidas.

Último subpedido concluído: reparar os leitores/metadados históricos do log
recebido e verificar o resultado na CI integral. Último pedido incompleto:
concluir e provar geografia, cenas, saves/ecologia/edições para release172.
Os5binários e a bateria preservam os hashes do checkpoint3ae4650; este lote
finaliza documentação e ZIP e registra a evidência remota acima. A próximaIA
deve seguir o conserto da rede e a validação nativa, não remover os gates.


## Checkpoint urgente solicitado: PR antes do limite

Pedido literal mais recente: “Abre o pr, meu limite vai acabar”. O PR111 já
está aberto como NORMAL, sem rascunho; este lote preserva os novos arquivos.
Último remoto confirmado antes dele:f5e9ef0a4adf788a44cc29bfb40bc1afaaf962a6.

Progresso REAL desta etapa: BirthIsland passou na ROM integral atual533mapas,
rawROMf2cac1ecb79e23c3b6a6a43e07568b7c5b03579dc265ba99d33bc3bad7940c0e.
Fonte/ELF/marker e1955preparedinputs foram conferidos antes/depois. Percurso
por controles: rampa/ponte, pedestre bloqueado na lateral, Surf saída/retorno,
corpo de madeira bloqueado, Harbor e volta à ilha, avatar visível por pixels
reais de OBJ/VRAM/scanout. Captura birth-wood-tip.png foi inspecionada: madeira
inteira sem metal na ponta. Prova/copias no diretório current-ROM-birth-native.
Não é aprovação da rede inteira, das cinco edições nem do release final.

Diagnóstico fonte confirmado: ThreeIsland_Port_Frlg48x20 tem duas componentes
água; embarque(14,17) na0/leste, adaptador na1/oeste. Terminal/ponte separa as
águas e os recifes fecham embaixo. Nenhuma correção foi aplicada ainda. Avaliar
redirecionar boca do adaptador com referência ao atlas; não apagar terminal,
NPCs ou abrir canal arbitrário. As17SCCs e demais clusters foram preservados
em urgent-progress-checkpoint.json, sem promover diagnóstico a PASS.

A pesquisa dos7pixels escondidos por glifos foi interrompida pelo limite dos
agentes. Os arquivos completos existentes foram preservados byte a byte em
WIP-occluded-routes/*.py.txt, com hashes no relatório. NÃO estão integrados
nem compilados. Seu teste ainda falha antes dos casos: endpoints Ocaso.
A próximaIA deve corrigir essa interpretação contra o marker171, testar e só
então integrar. Não enfraquecer contratos para passar. Outros agentes não
chegaram a escrever seus relatórios; os achados recebidos estão registrados.

Último subpedido concluído: guardar o progresso atual no PR normal, com prova
Birth e pesquisa WIP preservada. Pedido original INCOMPLETO: corrigir e provar
a rede Surf,17SCCs, acessos restantes, visuais, saves/ecologia e release172.
As5ROMs continuam atualizadas com os mesmos hashes; nenhum novo build neste
lote. CI ainda8FAIL+1ERROR de release não validada. Próximo: consertar Ocaso/
glifos, Three e lacunas nativas; repetir fonte/bancos, preparar/build privado,
congelar e repetir todas as provas/edições antes da publicação final.

## Atualização exclusivamente documental — pasta Aqui

Pedido literal mais recente:
“Ok, uma coisa, atualiza o documento técnico especificando o que falta, crie
uma pasta dentro do repo com nome "Aqui" pra eu indicar pra próxima janela
de I.A codex sobre do que se trata, como funciona, como atualizar, o que foi
feito, o que falta, o que não fazer (coisas erradas que não são pra serem
feitas) e como é o correto que eu quero. Tudo de forma técnica nesse arquivo.
Atualize bem feito, cuidado com meu limite, faça apenas isso nesse commit
dentro do mesmo pr.”

Aqui/README.md consolida identidade, arquitetura, requisitos do usuário,
hashes/provas, pendências concretas Ocaso/Three/17SCCs, CI, ambiente, erros
proibidos e operação correta. Último remoto anterior:
1bf71eda2d8276a377e38e84cc4baaaad070c085. PR111 normal permanece aberto.
Último subpedido documental atendido neste lote; pedido de terminar e validar
o jogo continua incompleto. Apenas documentação: sem builds/provas novos,
código/ROM/save/ZIP/manifestos/workflow intocados. O ZIP conserva o texto
anterior; a comparação estrita contra documentos do HEAD pode acusar
Stale archive entry. Reempacotar com Aqui/guia atualizado somente na próxima
etapa autorizada do pacote, sem relaxar verificador.


15/11/2026 — erros recebidos para a próxima IA
Pedido: criar documento de erros na mesma pasta Aqui e preservar os três
logs de CI para corrigir em outra janela. Criados Aqui/ERROS-PARA-PROXIMA-IA.md
e Aqui/LOG-CI-2026-11-15.txt, com origem Actions43761665375/job132957596992,
commit29b1dca, log completo e SHA. README aponta para o registro.
Resultados recebidos:1094testes,8FAIL,1ERROR,34skipped; Unvalidated release
na suíte/gate e Stale archive entry no guia dentro do ZIP. O último decorre
da atualização somente documental sem reempacotamento. Correções pendentes:
sincronizar pacote quando autorizado e concluir as provas reais da release.
Subpedido atendido: documentação dos erros. Erros NÃO corrigidos neste lote;
código/ROMs/save/ZIP/manifestos/workflows intocados. Conferir push ao entregar.


15/11/2026 — sincronização do guia antes do merge solicitado pelo usuário
Último remoto anterior:846aa59b0d2d2e6d00babb7bca259eb9ef251d9d.
O guia no Git estava atualizado, mas o ZIP preservava a edição anterior por
pedido de somente documentação. Nova solicitação autoriza sincronizar o
pacote. Guia Aqui atualizado; README/erros/log entram no ZIP; empacotador e
verificador incluem Aqui e conservam comparação estrita. Regressão testa
alteração do guia e dos registros após empacotar. Hash/tamanho externos do
ZIP atualizados. ROMs/save/source/ELF não foram modificados ou recompilados.
Este lote resolve o desencontro documental do pacote, não a release172:
17SCCs/Ocaso/Three/lacunas e provas finais continuam pendentes, assim como
8FAIL+1ERROR do gatefinal. Logs originais preservados com seu SHA. O usuário
pretende fazer o merge, sem autorizar a IA a marcar release validada.
Após reempacotar: verificar integridade, commit/push e conferir SHA remoto.

01/12/2026 · IA 2 · Gen 1–4. A campanha Hard chegou a sete insígnias com vitória sobre Brock. A saída de Fiery Path acionou o segundo Eren com cinco e a divisa 14 → 13 de Kanto acionou o segundo Luffy com sete. A equipe de Hoenn venceu nas duas ROMs. Saves antes e depois em Aqui/provas-ia2-gen1-4/campanha-sete. Diário em Aqui/IA2-DIARIO-GEN1-4.md.

01/12/2026 · IA 2 · Gen 1–4. Campanha Hard com 20 insígnias ganhas nos ginásios (6 Hoenn, 8 Kanto e 6 extras). Terceiro e quarto encontros de Eren e Luffy vencidos nas duas ROMs com cópias da equipe de Hoenn. Ambos os saves finais na Rota 123 registram 0x368d. Entradas, resultados e atalhos no diário Aqui/IA2-DIARIO-GEN1-4.md. Saves em Aqui/provas-ia2-gen1-4/quatro-encontros.
