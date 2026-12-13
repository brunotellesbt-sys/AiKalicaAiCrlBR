# Formas, golpes históricos e equipes da Gen 1–4

Em 13/12/2026, a IA 5 testou a combinação dos PRs #212, #213 e #214 sobre o #210. Os [hashes da montagem](../../../../mods/hoenn/gen1-4-pallet-welcome/joint.json) coincidem com os do [#215](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/pull/215), Normal `c12ace17` e Hard `80b6999d`. Este lote acrescenta provas e propostas de tratamento. Os repertórios foram preservados.

**Resultado principal.** As 23 formas com diferenças em relação à espécie principal passaram nas consultas do motor. Copiar a lista da espécie principal para todas elas apagaria diferenças de aprendizado. Há três divergências de nível em relação à última tabela própria da fonte histórica. As equipes geradas também usam três golpes de gerações anteriores. Os testes de dano desses golpes passaram nas duas edições.

## Leitura dos dados

- [305 entradas fora da comparação direta](excecoes.tsv) · Grupos do [#208](../README.md), espécie principal, origem da tabela de nível, relação com a forma e divergências históricas. Há 140 espécies principais, 142 formas com os mesmos conjuntos e 23 com diferenças.
- [23 formas com diferenças](diferencas.tsv) · Cada linha separa o que só a forma tem e o que só a espécie principal tem. Todas diferem nas máquinas ou tutores, 19 na reprodução e 11 no nível. Os grupos se sobrepõem. Em uma entrada como `13/electroball`, 13 é o nível. Zero indica evolução. Um traço indica ausência de dados ou de diferenças na coluna.
- [249 golpes fora da amostra de Scarlet e Violet](golpes.tsv) · Cada contagem informa quantos dos 701 IDs têm o golpe por aquele método. As três colunas podem contar o mesmo Pokémon. São 137 registros `Past`, 13 `LGPE`, 12 `Unobtainable`, 35 Z, 19 Max e 33 G-Max. Dos 249, 107 têm ao menos uma fonte nesses repertórios. Os nomes vêm das ROMs. Os intervalos de Z, Max e G-Max não têm ocorrências nos três métodos. Manter Cut, Burn Up e Corrosive Gas em revisão separada, pois a fonte os marca como `Unobtainable` e há registros locais, inclusive o uso de campo de Cut.

O [extrator](historico.py) usa os três arquivos de [Pokémon Showdown, revisão 942cda71](https://github.com/smogon/pokemon-showdown/tree/942cda71d14bf0618bd57991708a2e2734b6daba/data), após conferir os identificadores Git do [banco do projeto](../../../../tools/hoenn/data/scarlet-violet-database.json). O grupo de cada espécie vem da comparação do #208 com `@pkmn/dex 0.11.2`. As duas fontes são comunitárias. Para as 305 entradas, a união de máquinas, tutores e ovos reproduz o banco local ao seguir as pré-evoluções e as relações explícitas de mudança de forma. Isso inclui transferências antigas. A disponibilidade de cada item na campanha é uma verificação separada.

## Decisões sobre as formas

Em 155 das 305 entradas, os pares de nível e golpe coincidem com a geração mais alta que tem marca `L` própria na fonte. Outras 147 não têm essa tabela própria. **Três têm diferenças**. A coluna `comparacao_L_propria` registra esse teste. Uma segunda comparação segue a edição de origem nos casos especiais, inclusive nas cinco roupas e nos dois parceiros de Let's Go. A tabela abaixo reúne todas as diferenças dessa segunda comparação.

| Forma | Origem para revisão | Pares só na origem / só na ROM por ID | Tratamento proposto |
| --- | --- | ---: | --- |
| Pikachu Cosplay e cinco roupas, 1009–1014 | Geração 6 de Cosplay | 16 / 18 | Manter a tabela moderna compartilhada de Pikachu. Reservar os golpes especiais para a roupa correspondente. |
| Pichu de orelha espetada, 1023 | Geração 4 | 5 / 6 | Preservar o Pichu atual até verificar o presente original, os golpes de evento e a forma de obtenção local. |
| Marowak de Alola Totem, 1483 | Geração 7 | 14 / 18 | Manter o compartilhamento com Marowak de Alola da geração 8. Conferir a aquisição de Shadow Bone na evolução. |
| Pikachu parceiro, 1487 | Geração 7 de Let's Go | 10 / 18 | Verificar a obtenção dos golpes do parceiro antes de mudar a tabela comum de Pikachu. |
| Eevee parceiro, 1488 | Geração 7 de Let's Go | 9 / 14 | Verificar os tutores do parceiro separadamente da tabela de Eevee. |

As roupas de Pikachu têm fontes de mudança de forma, sem lista própria de nível. Para os parceiros, a fonte agrega marcas de geração 9 e de Let's Go. Usar apenas a marca mais alta ocultaria as diferenças da geração 7. As contagens medem pares. Mudar o nível de um golpe conta uma saída e uma entrada.

Para as demais formas de Alola e Galar e para as variantes de Wormadam com listas independentes, preservar cada método específico. As 27 variantes de Unown e os dois IDs de Mothim sem chave coincidem com a espécie principal. Manter essa associação até confirmar o uso dos IDs. Para os 17 registros `Future`, separar a decisão sobre disponibilidade da análise dos dados internos. A presença de uma forma na ROM não comprova que seja capturável.

### Referências oficiais consultadas

A página de [Pikachu Cosplay em Omega Ruby e Alpha Sapphire](https://www.pokemon.co.jp/ex/oras/feature/08.html) confirma os cinco pares de roupa e golpe. Rock Star usa Meteor Mash, Belle usa Icicle Crash, Pop Star usa Draining Kiss, PhD usa Electric Terrain e Libre usa Flying Press. O motor reconheceu os cinco pares como próprios da forma e os recusou como máquina ou ovo. Também foram testadas as combinações cruzadas e o Pikachu comum.

As páginas de [golpes dos parceiros de Let's Go](https://www.pokemon.co.jp/ex/pika_vee/story/180910_04.html), [Marowak de Alola](https://www.pokemon.co.jp/ex/sun_moon/pokemon/160812_06.html), [Totem em Ultra Sun e Ultra Moon](https://www.pokemon.co.jp/ex/usum/gamesystem/171102_02.html), [Zigzagoon de Galar](https://www.pokemon.co.jp/ex/sword_shield/pokemon/190807_03.html) e [Corsola de Galar](https://www.pokemon.co.jp/ex/sword_shield/pokemon/191211_08.html) documentam formas ou métodos específicos. A [página de HeartGold e SoulSilver](https://www.pokemon.co.jp/game/ds/hgss/) dá contexto da edição. Ainda faltam as listas oficiais completas por nível, evento e transferência, a conferência da versão oficial e das expansões e a validação de cada forma de obtenção. A geração usada nas tabelas é a da fonte técnica.

## O que o mGBA executou

| Por edição | Normal | Hard |
| --- | ---: | ---: |
| Formas alternativas | 208 | 208 |
| Criações nos níveis 1, 5, 20, 50 e 100 | 1.040 | 1.040 |
| Ofertas de aprendizado por nível acima de 1 | 1.918 | 1.918 |
| Ofertas pela rotina de evolução | 69 | 69 |
| Pares de espécie e golpe testados para máquina e ovo | 1.865 | 1.865 |
| Consultas de legalidade para chefes | 2.383 | 2.383 |
| Equipes geradas | 192 | 192 |
| Pokémon nas equipes | 926 | 926 |
| Espaços de golpe com PP conferidos | 3.704 | 3.704 |

[Rotinas nativas](nativo.py) · [Normal](nativo-Normal.json.gz) · [Hard](nativo-Hard.json.gz). As 69 ofertas da rotina de evolução incluem 51 marcadas com nível zero e 18 com nível 100, seguindo o comportamento registrado no #208. Essa chamada isolada não prova que o jogo ofereça golpes de nível 100 antecipadamente. Os testes incluem a espécie principal e a forma, o nível da oferta e o imediatamente anterior quando aplicável. O motor pode autorizar um golpe antes desse nível por outro método válido. Das 2.383 consultas, 1.173 retornaram sim e 1.210 retornaram não.

### Rotom pelo menu

[Controles](rotom.py) · [Normal](rotom-Normal.json) · [Hard](rotom-Hard.json) · [12 saves](rotom.zip)

A preparação criou Rotom no nível 20 e colocou o catálogo na mochila. O cancelamento antes da escolha do aparelho manteve os quatro golpes. O jogador substituiu Thunder Shock por Overheat no forno, passou pela lavadora com Hydro Pump, geladeira com Blizzard, ventilador com Air Slash e cortador com Leaf Storm. Voltando à lâmpada, recuperou Thunder Shock. Cada passo usou a mochila e a seleção da equipe, seguido de SAVE, reinício do emulador e Continue. Confuse Ray, Charge e Electro Ball permaneceram. O verificador decifra a forma, os golpes e PP e confere os setores e o catálogo em cada gravação. A obtenção normal do catálogo ainda requer prova.

### Equipes da campanha

[Gerador](equipes.py) · [Normal](equipes-Normal.json.gz) · [Hard](equipes-Hard.json.gz)

Por edição, os 16 líderes foram testados em oito ordens de ginásio, totalizando 128 equipes. A Liga teve 12 casos, incluindo as três variantes de campeão de Kanto. Para Eren e Luffy, as seis equipes históricas de cada personagem foram geradas em três médias de nível, somando 36 casos. Outros 16 casos cobrem o terceiro rival. O teste inclui registros que podem estar inativos. A campanha prevê quatro encontros com Eren e quatro com Luffy.

A preparação definiu região, mapa, insígnias e tamanho e nível da equipe do jogador em uma cópia descartável. O teste chama `CreateNPCTrainerPartyFromTrainer` com quatro argumentos. O campo `registro` indica o índice absoluto na tabela compilada. Cada membro gerado teve quatro golpes distintos, PP iniciais corretos, espécie dentro do limite nacional e autorização de cada golpe no nível efetivo. O verificador compara os resultados com as listas de nível, máquina, tutor, ovo e forma. A amostra não cobre todos os treinadores comuns, presentes, selvagens ou o gerador independente do PWT.

### Três golpes antigos encontrados nas equipes

[Controles de batalha](efeitos.py) · [Normal](efeitos-Normal.json) · [Hard](efeitos-Hard.json)

| Golpe e controle | Ocorrências Normal / Hard | Dano Normal | Dano Hard |
| --- | ---: | ---: | ---: |
| Signal Beam, alvo Normal e depois Psíquico | 18 / 18 | 24 → 48 | 38 → 76 |
| Wring Out, alvo com 300, 150 e 75 HP de 300 | 6 / 5 | 38 → 20 → 10 | 40 → 21 → 11 |
| Synchronoise, alvo sem e com um tipo em comum | 5 / 5 | 0 → 36 | 0 → 39 |

Cada edição usou um encontro em Cerulean e restaurou o início do turno para isolar cada condição. Os três golpes foram preparados em Swampert apenas para o teste de efeito. O adversário teve HP, tipos, atributos, habilidade Pressure e movimentos controlados. Cada uso consumiu dois PP, inclusive quando Synchronoise falhou. Os valores de dano dependem do sorteio da partida. Os critérios são a resposta ao tipo, à fração de HP e à condição de falha dentro da mesma partida. A chance de confusão de Signal Beam e as interações em duplas continuam em aberto.

## Reprodução

Na raiz do repositório, `python3 Aqui/ia5-camaras-e-treino/golpes/formas/verificar.py` usa a biblioteca padrão para conferir os [hashes](hashes.json), os arquivos gerados e as baterias. Não precisa das ROMs. Os vetores de golpes nos relatórios guardam quatro IDs e depois quatro valores de PP.

Para executar os testes, use Python 3.11 ou superior com Pillow, Node.js 24, compilador C, libmgba-dev e curl. A rodada usou mGBA 0.10.5 sem limitador de velocidade. Defina `base210` como a pasta das duas [ROMs do #210](../../../../mods/hoenn/gen1-4-varas-sevii/README.md). Os testes usam cópias dos saves de 24 insígnias da IA 2.

```bash
set -eu
p=Aqui/ia5-camaras-e-treino/golpes/formas
d=$(mktemp -d)
python3 mods/hoenn/gen1-4-pallet-welcome/compose.py --base "$base210" --out "$d"
ref=942cda71d14bf0618bd57991708a2e2734b6daba
for f in learnsets pokedex moves; do
    curl -fsSL "https://raw.githubusercontent.com/smogon/pokemon-showdown/$ref/data/$f.ts" -o "$d/$f.ts"
done
python3 "$p/historico.py" "$d"
for f in excecoes diferencas golpes; do cmp "$p/$f.tsv" "$d/$f.tsv"; done
cc -O2 -fPIC -shared "$p/../estado.c" -o "$d/estado.so" -lmgba
for ed in Normal Hard; do
    for t in nativo rotom equipes efeitos; do
        python3 "$p/$t.py" "$d/estado.so" "$ed" "$d"
    done
done
```

Os relatórios novos ficam em `$d` e os saves em `$d/Normal` e `$d/Hard`. O gerador de equipes e os danos usam a aleatoriedade do jogo. Os TSV devem coincidir byte a byte. A IA 1 coordena a distribuição.
