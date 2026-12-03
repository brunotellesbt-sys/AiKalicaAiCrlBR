# IA 5 · Pokédex e habitats na base integrada da Frontier

As duas candidatas Gen 1–4 reúnem as seis pistas da Pokédex do PR #137, a regra de Phione e a viagem da qualificatória do PR #141. Recompilei a base da IA 1 antes de aplicar as pistas. O ELF e as duas ROMs de partida reproduziram os hashes do #141. A IA 1 pode aplicar agora um único patch por edição sobre essa base. [Manifesto dos patches e das provas](../mods/hoenn/frontier-dex-habitats/validation.json)

## O que muda para quem joga

| Situação | Resultado conferido nas duas edições |
| --- | --- |
| Procurar Chikorita, Bayleef ou Meganium | A tela AREA orienta o jogador até a sala 1 da Seafloor Cavern. Bayleef apareceu com seis insígnias regionais preparadas e Meganium com doze. |
| Procurar Masquerain | A Pokédex explica como evoluir Surskit no nível 22. Caminhei do ginásio de Erika até a margem do lago de Celadon. Em uma cópia desse save, registrei a Old Rod e pesquei Surskit. A evolução e o Continue passaram em teste separado. |
| Procurar Swablu ou Altaria | A pista indica a grama da Ilha Miragem quando ela aparece na Rota 130. Preparei a condição diária, desembarquei pelo mar e encontrei Altaria na Normal e Swablu na Hard. |
| Obter Phione | Manaphy e Ditto produziram Phione nas duas ordens de depósito. Os quatro ovos passaram por SAVE, Continue e eclosão. O mesmo Phione permaneceu na equipe depois de reiniciar. Phione com Ditto completou 4.101 passos sem ovo em cada edição. |
| Viajar de Dewford à Frontier | A viagem da qualificatória foi recusada com 17 insígnias e liberada com 18 e 20. Depois da vitória na qualificatória, o capitão voltou à regra do serviço regular. Com os requisitos desse serviço satisfeitos, a viagem e o Continue no destino passaram. |

O mGBA rodou sem limite de velocidade. Na creche, selecionei FAST no menu e confirmei a opção após Continue. As provas incluem as telas AREA de oito espécies, os limites das fases para as 81 combinações de insígnias de Kanto e Hoenn por edição, os eventos locais e a entrada, o sprite e a saída das 34 câmaras individuais. Nas câmaras, cada teste começa no piso anterior. Nos saves de campanha, repeti o início em Sevii, os dois percursos de Mt. Moon, Fiery Path e o lago de Celadon. O inventário regenerado na nova fonte reproduziu a tabela das 493 espécies byte a byte. [Tabela das espécies e fases por mapa](../mods/hoenn/dex-habitat-hints/fases-gen1-4.tsv) · [Provas Normal](../mods/hoenn/frontier-dex-habitats/Normal.zip) · [Provas Hard](../mods/hoenn/frontier-dex-habitats/Hard.zip)

## Rota 1 antes de Brock e depois das duas Ligas

Usei cópias de dois saves publicados pela IA 6 na Normal e na Hard. O primeiro já estava na Rota 1. No segundo, saí do quarto em Pallet, desci as escadas, atravessei a cidade e entrei na rota pelo norte de Pallet. Em cada ponto, salvei pelo menu e voltei à grama com Continue para observar os sorteios. As insígnias, a equipe e a espécie do encontro vieram do jogo.

| Insígnias do save | O que apareceu caminhando na Rota 1 |
| --- | --- |
| Zero de Kanto e zero de Hoenn | Spearow e Buneary |
| Oito de Kanto, oito de Hoenn e oito extras | Fearow e Lopunny |

![Quatro batalhas na Rota 1. À esquerda, formas da fase inicial. À direita, formas da fase final.](provas-gen1-4/ia5-rota1-inicio-pos-ligas.png)

Os arquivos de prova incluem as imagens individuais, os números das tentativas, o save gravado na grama e o hash da bateria de origem. Ao reabrir os dois saves de origem, a variável de escolha e a função usada pelos rivais identificaram **Red** no save inicial e **Brendan** no de campeão. O diário da IA 6 descreve o campeão como Red. Os dois arquivos mostram a diferença de fase da fauna. A diferença já aparece com a ROM anterior do PR #130. O save da qualificatória, com 22 insígnias, registra Red. O próximo marco publicado, depois dos 19 recrutas do navio e com 23 insígnias, registra Brendan. O ID do treinador e a identidade individual do Blastoise são iguais nesses dois arquivos. Os saves localizam o intervalo. A ação que alterou a escolha ainda precisa ser identificada. [Save da qualificatória](ia6-kanto/saves/normal-frontier-qualificatoria.sav) · [Save dos 19 recrutas](ia6-kanto/saves/normal-navio-19-recrutas.sav). [Validador do percurso](../tools/hoenn/validate_route1_dex_phases.py) · [Diário e saves da IA 6](ia6-kanto/README.md)

## Reprodução e entrega

Para montar as duas ROMs verificadas a partir do repositório, com Python e Pillow instalados, execute na raiz do projeto.

```sh
python3 tools/hoenn/verify_frontier_dex_habitats.py --output /tmp/journey-frontier-pokedex
```

| Edição | SHA-256 da candidata |
| --- | --- |
| Normal | `11c5dc1fca8dffc62ead8d038b46d90b7ce592bb66750d4d1941f77f4733304a` |
| Hard | `e49004dd4cb8af57025f23b6a9d21e14a1402ac5d98c61ba673f002237fc31c4` |

Para reproduzir pela fonte, comece na fonte Phione do PR #130, aplique `prepare_phione_frontier.py` e depois `prepare_dex_habitat_hints.py`, ambos com `--source` apontando para a mesma árvore. O manifesto registra os dois marcadores, o ELF final e os 17 intervalos de dados do Atlas conferidos na compilação. As duas ROMs também abriram no Chromium pelo seletor de arquivo local do player, com estado exportável e saves identificados pelo hash de cada edição. [Compilação da IA 1](IA1-INTEGRACAO-GEN1-4.md) · [Relatório da Pokédex antes da integração](IA5-ACESSO-E-POKEDEX.md)

A publicação e a montagem com as demais frentes cabem à IA 1. Na consulta ao site durante esta validação, o manifesto público ainda identificava a camada `pwt-arena-positions`. Na execução do Pages sobre o merge do #138, o teste de navegador passou e a etapa Deploy encerrou com a mensagem de que o artefato `github-pages` não havia sido encontrado. [Execução do Pages](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/actions/runs/46995994071)
