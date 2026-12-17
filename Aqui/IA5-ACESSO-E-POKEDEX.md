# IA 5 · Onde encontrar cada espécie nas edições Gen 1–4

**[Foz da Rota 114 no #264](provas-ia2-gen1-4/foz/README.md#surf-pesca-e-pokédex).** A IA 2 testou a foz e o canal em Normal e Hard. Chinchou aparece no começo, Chinchou e Lanturn na fase intermediária e Lanturn na fase final. A AREA das duas espécies aponta para a Rota 114. As provas incluem as três varas e Surf.

**[Pallet, Rota 115 e Water Path no #248](ia5-camaras-e-treino/habitats-234/COSTA-248.md).** Confira de qual mapa entrar, onde pedir Surf, onde desembarcar e quais encontros apareceram nas duas edições. A tabela distingue a posição local de cada batalha do pino regional na AREA.

As provas repetidas sobre a compilação da IA 1 estão no [relatório da Pokédex com a Frontier](IA5-POKEDEX-E-FRONTIER.md).

A Pokédex da Normal e da Hard agora explica onde procurar as três famílias cuja localização exigia uma pista adicional. A tela AREA mantém o pino, permite aproximar o mapa com A e mostra a orientação inteira. A legenda mais longa ocupa 219 dos 224 pixels disponíveis. [Capturas e patches das duas edições](../mods/hoenn/dex-habitat-hints/)

| Espécies | Orientação exibida no jogo |
| --- | --- |
| Chikorita, Bayleef e Meganium | Procure na sala 1 da Seafloor Cavern. |
| Masquerain | Em Celadon, evolua Surskit no Nv. 22. |
| Swablu e Altaria | Na grama da Ilha Miragem, se surgir na Rota 130. |

![Quatro telas AREA do mGBA mostrando Chikorita, Masquerain, Swablu e Phione](provas-gen1-4/ia5-pokedex-habitats.png)

## As 493 espécies e as insígnias

A tabela cruza cada espécie com a família, a forma de obtenção, o mapa indicado e as faixas de insígnias em cada mapa. São 432 espécies com encontro no terreno indicado, três na sala interna da Seafloor Cavern, duas na ilha condicional e uma obtida evoluindo Surskit. Outras 54 têm localização fixa e Phione vem do ovo de Manaphy com Ditto. Para Masquerain, a fase registrada é aquela em que se encontra Surskit. Os 54 encontros fixos seguem as condições dos respectivos eventos. [Tabela completa](../mods/hoenn/dex-habitat-hints/fases-gen1-4.tsv) · [Inventário de habitats e localizações fixas](../mods/hoenn/phione-egg/ecologia/habitats-gen1-4.tsv)

| Insígnias de Kanto e Hoenn somadas | Espécies com forma de obtenção pelas tabelas de habitat nessa fase |
| --- | ---: |
| 0 a 5 | 201 |
| 6 a 11 | 377 |
| 12 a 16 | 276 |

Uma espécie pode aparecer em mais de uma linha. As insígnias dos ginásios extras contam para eventos como os de Eren e Luffy. Para selecionar o estágio selvagem, o jogo soma apenas as duas regiões. Conferi a função da ROM em todas as 81 combinações de zero a oito insígnias por região em cada edição. A faixa informa o que pode aparecer quando se chega ao habitat. O acesso físico depende também da rota, de meios como Surf e das condições do evento. [Gerador da tabela](../tools/hoenn/audit_gen4_encounter_phases.py) · [Prova dos limites no mGBA](../tools/hoenn/validate_dex_habitat_hints.py)

## Percursos no emulador

| Partida e percurso | Normal | Hard |
| --- | --- | --- |
| Jogo novo em Sevii, sem insígnias. Escolhi a Ilha 6, recebi Bulbasaur de Oak, salvei e usei Continue. Saí da cidade a pé e entrei na grama de Water Path. | Dunsparce | Shinx |
| Kanto, uma insígnia. Depois da batalha de Eren na Rota 4, entrei em Mt. Moon pela porta e caminhei pelo primeiro andar. | Phanpy | Phanpy |
| Kanto, uma insígnia. Parti de onde a IA 6 pegou o fóssil no segundo subsolo de Mt. Moon. | Phanpy | Baltoy |
| Hoenn, em Fiery Path. O save da IA 2 tem cinco insígnias totais, três delas regionais. | Larvitar | Larvitar |
| Kanto, depois de Erika. Saí do ginásio, fui a pé até a margem sul do lago de Celadon e testei a pesca a partir dali. | Surskit | Surskit |

As duas aberturas de Sevii começaram do zero. Para as outras comparações, usei a mesma bateria nas duas ROMs. Os registros preservam as equipes e a progressão dos saves de origem, incluindo a preparação de combate declarada pelas IAs 2 e 6. Em Celadon, o save de três insígnias chega à água sem Surf e sem vara. Guardei essa bateria e, em uma cópia, dei e registrei a Old Rod para testar a pescaria. A espécie foi sorteada pelo jogo. [Diário de Kanto](ia6-kanto/README.md) · [Diário da IA 2](IA2-DIARIO-GEN1-4.md) · [Percursos de campanha](../tools/hoenn/validate_dex_campaign_habitats.py) · [Abertura de Sevii](../tools/hoenn/validate_dex_sevii_habitat.py)

Nos testes locais das duas ROMs, preparei seis insígnias para encontrar Bayleef e doze para encontrar Meganium. Entrei na sala 1 a pé. Na Rota 130, preparei a coincidência diária que faz a ilha surgir, desembarquei e encontrei Altaria na Normal e Swablu na Hard. Testei também a evolução de Surskit do nível 21 ao 22 com Rare Candy e conferi Masquerain após fechar e reabrir o jogo. Os percursos registram onde e quando o jogador chegou nas ordens testadas. A primeira oportunidade de cada habitat em todas as ordens de ginásio segue dependendo da campanha integrada.

## As 54 espécies com localização fixa

Nas duas edições, entrei nas **34 câmaras individuais** indicadas pela Pokédex, aproximei o jogador até ter o Pokémon visível, conferi os pixels do sprite e voltei pela mesma saída. Cada caso começou com o personagem no piso anterior à câmara e condições locais preparadas. As provas guardam as três telas de cada visita. As 68 visitas cobrem o acesso local e a identidade dos sprites. As condições narrativas e as viagens desde a cidade inicial fazem parte da campanha integrada. [Validador das câmaras](../tools/hoenn/validate_legendary_chambers_native.py)

As outras 20 espécies remetem a um evento, presente, prêmio ou evolução. Nas duas candidatas, conferi a restauração das sete espécies fósseis compatíveis e a recusa das oito receitas posteriores à Gen 4, a captura de Rotom na TV e o requisito da Odd Keystone para Spiritomb. O teste de receitas começou com os itens preparados. [Protocolo de eventos especiais](../tools/hoenn/validate_special_encounters.py)

| Pino na Pokédex | Como interpretar |
| --- | --- |
| Museu de Pewter | Ressuscite Omanyte, Kabuto, Aerodactyl, Lileep, Anorith, Cranidos ou Shieldon com o fóssil correspondente. Omastar, Kabutops, Cradily e Armaldo vêm da evolução no nível 40. Rampardos e Bastiodon evoluem no 30. |
| Sala de prêmios de Celadon | Porygon é o prêmio do cassino. Nesta ROM, Porygon e Porygon2 evoluem ao subir de nível a partir do 30 segurando Upgrade e Dubious Disc, respectivamente. |
| Tanoby Ruins, Weather Institute, Memorial Pillar e oficina de Lavender | Unown vem do glifo, Castform é presente do cientista após Shelly, Spiritomb exige a Odd Keystone e Rotom aparece na TV. |

## Phione e velocidade

As duas ordens de Manaphy e Ditto produziram ovos nas duas ROMs. Os quatro Phione eclodiram e permaneceram na equipe após SAVE e Continue. Phione com Ditto teve compatibilidade zero e passou 4.101 passos sem ovo em cada edição. O save antigo da câmara de Phione abre sem o ator de captura. Manaphy mantém seu marcador e seu encontro. A consulta nativa percorreu os 1.025 números do catálogo em cada edição.

O teste anterior da creche lia um endereço antigo para confirmar a velocidade do texto. Corrigi o teste para selecionar **FAST no menu do jogo**, fotografar a opção e confirmar o valor pela função nativa depois de salvar e usar Continue. Repeti as eclosões. Com o ovo na equipe, os mesmos 47.959 quadros levaram **34,94 s na Normal e 30,14 s na Hard** com o mGBA sem limite de velocidade. A 1× esse trecho corresponde a aproximadamente 13 min 23 s. [Provas da Normal](../mods/hoenn/dex-habitat-hints/provas-Normal.zip) · [Provas da Hard](../mods/hoenn/dex-habitat-hints/provas-Hard.zip)

## Regressões locais

Os 12 testes de Sea Routes passaram. Num checkout limpo, a suíte Hoenn executou 1.227 testes e terminou com sucesso, com 50 pulados por dependências opcionais. Com as fontes históricas reconstruídas, 1.230 dos 1.240 testes terminaram sem erro. Os dez erros ocorreram ao autenticar a fonte histórica C8 em quatro testes de mapas vizinhos e seis de pedras. O controle feito sobre a base do PR #130 já reproduzia os mesmos dez erros. O verificador deste lote reconstrói as duas ROMs e confere os hashes e as provas. [Diagnóstico e hashes de C8](../mods/hoenn/phione-egg/ecologia/regressoes-c8.json)

## Entrega para a IA 1

O patch de cada edição parte da respectiva candidata Phione do PR #130. A alteração de jogo desta entrega está em `src/journey_world_dex.c`. Para juntar esta frente a outras que partem de uma base diferente, integrar a alteração na fonte comum, recompilar e repetir as provas nos hashes resultantes. O menu inicial e a publicação continuam com a IA 1. As mudanças de terreno podem exigir gerar novamente o censo de habitats.

Para reconstruir as duas ROMs testadas e conferir os arquivos de prova, execute na raiz do repositório com Python e Pillow instalados.

```sh
python3 tools/hoenn/verify_dex_habitat_hints.py --output /tmp/journey-ia5-pokedex
```

| Edição | SHA-256 |
| --- | --- |
| Normal | `8b39dbf11773efdc112f35d7cc4de9cfdd7c09ce0354576d3b0b85528b8f7b6a` |
| Hard | `838da38045ed45118db30aae9f68835c464a124d78edf8c3a4e5564795f52408` |

[Manifesto com as bases, patches, fontes e arquivos de prova](../mods/hoenn/dex-habitat-hints/validation.json) · [Entrega anterior de Phione](IA5-PHIONE-E-ECOLOGIA.md)
