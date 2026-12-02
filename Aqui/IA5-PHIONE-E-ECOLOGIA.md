# IA 5 · Phione, ecologia e Pokédex nas duas edições Gen 1–4

Este documento registra o PR #130. Para as ROMs seguintes, consulte as [legendas corrigidas, percursos de campanha, prova atual de FAST e patches para a IA 1](IA5-ACESSO-E-POKEDEX.md).

Na candidata Normal e na Hard, **Phione nasce do ovo de Manaphy com Ditto**, em qualquer ordem na creche. A Pokédex mostra “Ovo de Manaphy com Ditto”. Manaphy conserva seu encontro na Sea Crown Cave e sua participação no resgate de Sootopolis. A IA 1 recebe dois patches para integrar. O menu de abertura e a escolha de região continuam sob responsabilidade da IA 1. [Patches, hashes e provas](../mods/hoenn/phione-egg/)

## O que aconteceu na creche da Rota 117

| Edição | Ordem de depósito | Passos até receber o ovo | Passos no corredor até eclodir | Após fechar o emulador e usar Continue |
| --- | --- | ---: | ---: | --- |
| Normal | Manaphy, Ditto | 1.547 | 2.681 | O mesmo Phione na equipe |
| Normal | Ditto, Manaphy | 271 | 2.681 | O mesmo Phione na equipe |
| Hard | Manaphy, Ditto | 271 | 2.681 | O mesmo Phione na equipe |
| Hard | Ditto, Manaphy | 1.807 | 2.681 | O mesmo Phione na equipe |

Nas duas edições, Phione com Ditto completou **4.101 passos sem produzir ovo**. A função de compatibilidade da própria ROM retornou zero nas duas. O número de passos de uma tentativa positiva varia com o sorteio da creche. Os 2.681 passos medidos começam no corredor escolhido para a caminhada, depois da coleta e da volta à creche.

O mGBA 0.10.5 rodou acelerado, sem espera entre quadros, com texto em FAST. O save inicial de cada caso foi preparado com os pais na equipe, dois acompanhantes, a Pokédex e a posição na creche. Depois de abrir esse save com Continue, os depósitos, a caminhada, a coleta, a eclosão e o salvamento foram feitos pelos controles. Cada ovo também passou por SAVE e Continue antes de eclodir. A identidade individual foi lida da equipe antes e depois da eclosão e depois do último Continue. [Provas da Normal](../mods/hoenn/phione-egg/provas-Normal.zip) · [Provas da Hard](../mods/hoenn/phione-egg/provas-Hard.zip)

Com o ovo já na equipe, o trecho até a mensagem de eclosão levou **27,77 s na Normal e 28,06 s na Hard** no mGBA sem limite. Os mesmos 47.959 quadros correspondem a 13 min 23 s a 1× ou 3 min 21 s a 4×. [Como o tempo foi medido](IA5-VELOCIDADE-E-TEXTO.md)

![Tela do mGBA mostrando a eclosão de Phione na edição Normal](provas-gen1-4/phione-eclosao-normal.png)

## Câmara, save antigo e Pokédex

Um save da versão anterior, gravado em frente a Phione, abriu na mesma câmara nas duas candidatas. O ator de captura desapareceu. O jogador conseguiu sair pela escada. Em outra câmara, o sprite de Manaphy apareceu no local do encontro. A mudança mantém os mapas e as saídas da IA 4. Na creche, um ovo ainda por retirar, gerado por Phione com Ditto na versão antiga, deixou de ser oferecido. Os dois pais permaneceram depositados depois de salvar e abrir novamente.

A consulta nativa verificou os 1.025 números do catálogo em cada ROM. A edição admite os primeiros 493. Phione recebe zero marcadores de captura, Manaphy recebe um e cada uma das outras 491 espécies admite pelo menos uma indicação. A tela AREA foi aberta pela interface com a entrada de Phione pré-selecionada. [Validação da câmara, da Pokédex e dos saves](../tools/hoenn/validate_phione_world.py)

![Pokédex de Phione na edição Hard](provas-gen1-4/phione-pokedex-hard.png)

## Ecologia e acesso

O inventário tem uma linha por espécie e identifica a família ecológica quando ela pertence a um habitat comum. Das **438 espécies com pino de habitat comum**, 432 têm pelo menos uma correspondência de espécie, mapa e gatilho de terreno no censo local. Para 163 dessas 432, a correspondência também aparece no componente navegável do oceano modelado pelo Atlas. Outras 54 espécies têm localização fixa. Phione completa os 493 como origem por ovo. O censo de terreno cobre os mapas no estado carregado para a análise. Eventos, layouts condicionais, evolução e acesso por insígnias exigem provas próprias. [Tabela das 493 espécies](../mods/hoenn/phione-egg/ecologia/habitats-gen1-4.tsv)

| Espécies com pino comum sem correspondência exata no terreno padrão | O que foi encontrado |
| --- | --- |
| Chikorita, Bayleef e Meganium | A Pokédex marca a entrada da Seafloor Cavern. Atravessei a porta e encontrei os três na **sala 1** nas duas edições. Para os estágios seguintes, preparei saves com 6 insígnias regionais para Bayleef e 12 para Meganium. O jogo sorteou as batalhas durante a caminhada. |
| Masquerain | A Pokédex marca Celadon. Nas duas edições, encontrei **Surskit** com Surf no lago e com a **Old Rod a partir da margem**. Num teste separado, comecei com Surskit no nível 21, usei um Rare Candy pela bolsa e acompanhei a evolução para **Masquerain no nível 22**. A forma evoluída persistiu ao recarregar. Para quem procura Masquerain, a indicação precisa explicar a evolução. |
| Swablu e Altaria | A Pokédex marca a Rota 130. A grama fica em **Mirage Island**, que aparece quando o valor diário coincide com o de um Pokémon da equipe. Preparei essa coincidência, salvei e reabri as duas ROMs. Também comecei no mar em cada edição, desembarquei, atravessei a ilha pelos controles e entrei na grama. As provas registram Swablu e Altaria em batalhas comuns. A indicação precisa mencionar a ilha e sua condição de aparecimento. |

Os testes locais começam na entrada da caverna, na Rota 130 ou em Celadon. Para pescar, o save começa em terra com a Old Rod na bolsa e registrada em SELECT. No teste de desembarque, o jogador sai do mar em `(41,31)`, alcança a margem em `(41,29)` e caminha até a grama em `(39,7)`. A primeira oportunidade de chegar à caverna, à rota ou à cidade a partir de cada região inicial ainda depende dos percursos de campanha. [Validador de encontros](../tools/hoenn/validate_phione_ecology_access.py) · [Validador da evolução](../tools/hoenn/validate_item_menu_actions.py)

### Encontros a partir das campanhas das IAs 2 e 6

Abri cópias dos saves das outras IAs nas candidatas. Mantive a equipe, o local, as insígnias e os pré-requisitos de cada partida. Depois de Continue, caminhei com os controles até a primeira batalha selvagem. As três espécies sorteadas aparecem no censo da respectiva rota e a Pokédex indica o mesmo mapa.

| Partida de origem | Insígnias | Local e espécie que apareceu |
| --- | ---: | --- |
| IA 6 · Normal, Kanto | 0 | Rota 1, Spearow |
| IA 2 · Hard, Hoenn | 0 | Rota 103, Snorunt |
| IA 2 · Hard, Hoenn | 1 | Rota 116, Hoppip |

O manifesto guarda o SHA-256 de cada save de origem, da ROM e do arquivo de provas. Os ZIPs incluem a tela de partida, a batalha e os resultados. [Save da IA 6](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/blob/36737fa3ce52b78dd43448dc71cef739f1c797e8/Aqui/ia6-kanto/saves/normal-rota1.sav) · [Saves da IA 2](provas-ia2-gen1-4/) · [Manifesto da IA 5](../mods/hoenn/phione-egg/validation.json)

### Verificações antes da integração

Passaram os 12 testes de Sea Routes, o teste que reconstrói os dois patches, os verificadores da versão publicada e os 52 testes dos três módulos de ecologia costeira executados com as fontes históricas. A suíte Hoenn sem as fontes opcionais presentes na primeira execução completou 1.225 testes com 49 pulados.

Com as fontes históricas reconstruídas, a execução ampliada de Hoenn teve **10 erros em 1.239 testes**. Quatro testes de mapas vizinhos e seis de reparo de pedras pararam na autenticação da base histórica C8. O conteúdo dos 32.250 arquivos-fonte confere com o manifesto histórico. Nove arquivos de metadados das camadas têm SHA-256 diferente. O diagnóstico registra os nomes e os hashes para que a IA 1 possa repetir os dez testes com os metadados originais. Repeti os mesmos dez casos com os validadores da `main` no commit `c45c991d` e a mesma fonte reconstruída. Os dez deram o mesmo erro antes de executar as verificações de terreno. A integração na versão pública segue pendente. [Diagnóstico C8](../mods/hoenn/phione-egg/ecologia/regressoes-c8.json)

## Como testar a candidata

A partir da raiz do repositório, execute o comando abaixo. Ele reconstrói somente Normal e Hard, confere os hashes da base, aplica os patches e grava as duas ROMs na pasta indicada.

```sh
python3 tools/hoenn/verify_phione_egg.py --output /tmp/journey-ia5
```

Os patches BPS partem das ROMs do PR #124 já montadas pela cadeia do player. Antes da alteração, a recompilação reproduziu byte a byte a base Normal, a Hard e o ELF publicado. As duas ROMs candidatas têm os hashes abaixo. [Manifesto completo](../mods/hoenn/phione-egg/validation.json)

| Edição | SHA-256 da candidata |
| --- | --- |
| Normal | `de0eb73114e2eb0abbe11f1b6bf471fbc85155b45457e877b22579037e517584` |
| Hard | `ebc020b0347d55bc6989a781bbade6aa897f95a0d0c1ff2b2e42df97f6310881` |
