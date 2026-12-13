# Golpes de Scarlet e Violet nas duas Gen 1–4

**Depois do #228.** A [IA 5 corrigiu 381 ocorrências de golpes manuais](manuais/README.md) e testou Frustration com três valores de amizade. O ensaio cobre 5.220 equipes da campanha e 61 adversários do PWT por edição.

A [integração da IA 1](../../integracao-ia1-pos-221/README.md) mantém a progressão dos rivais do #226 ao aplicar a correção de Metapod. [Arquivos jogáveis](../../../roms/README.md)

**Primeira auditoria do [plano do #203](../../PLANEJAMENTO-GOLPES-SCARLET-VIOLET.md).** As duas edições do [#205](../../../mods/hoenn/gen1-4-surf-v12/manifest.json) já distinguem os golpes físicos, especiais e de status da amostra. Verificamos as tabelas compiladas e isolamos três golpes de Água em combate. Este lote acrescenta testes e provas. As ROMs continuam com os mesmos hashes.

Na rodada seguinte, a IA 5 [corrigiu o tutor de Two Island e validou os menus](menus/README.md) nas duas Gen 1–4 sobre o #210. Os 16 saves desse ensaio estão separados dos seis da primeira auditoria.

Na [revisão sobre o #215](formas/README.md), os testes das 208 formas alternativas complementam as 493 espécies principais desta página. A revisão inclui as exceções, a troca de aparelhos de Rotom, equipes geradas e sete turnos adicionais por edição.

Na [rodada do #221](torneio/README.md), a IA 5 corrigiu Metapod sem golpes e testou a recuperação pelo tutor em saves antigos. O relatório cobre também as 5.220 equipes e os 61 adversários do PWT por edição.

## Resultado em batalha

O mGBA executou 15 turnos por edição. Os resultados abaixo foram iguais na Normal e na Hard. Em cada coluna, apenas o atributo indicado passou de 100 para 200. Ataque e Ataque Especial são de Swampert, Defesa e Defesa Especial são de Mewtwo.

| Golpe | Categoria | Dano base | Ataque ×2 | Defesa ×2 | Ataque Esp. ×2 | Defesa Esp. ×2 | PP após Continue |
| --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| Waterfall | Físico | 39 | 76 | 19 | 39 | 39 | 15 → 13 |
| Surf | Especial | 40 | 40 | 40 | 81 | 21 | 9 → 7 |
| Rain Dance | Status | 0 | 0 | 0 | 0 | 0 | 5 → 3 |

Rain Dance iniciou chuva nos cinco controles de cada edição. A IA 5 partiu dos [saves de 24 insígnias](../../provas-ia2-gen1-4/24-insignias) com texto FAST e avanço sem limite. Swampert já conhecia Surf. A rotina de edição de golpes do jogo colocou Waterfall e Rain Dance nos dois primeiros espaços da cópia de teste. A equipe chegou à batalha a partir da posição preparada na caverna. Mewtwo teve 300 HP, velocidade 15, Pressure e Confusion fixos. Os três golpes consumiram dois PP nas condições do teste.

O ensaio restaura o mesmo estado do emulador antes de variar cada atributo. As escolhas de golpe, a fuga e o SAVE usam os controles. Depois do turno de referência, o teste reinicia o emulador pela bateria e confirma os quatro golpes e seus PP. Os números de dano podem variar em outra partida. O critério de comparação é a resposta a cada atributo mantidas as demais condições.

[Normal](Normal.json) · [Hard](Hard.json) · [Seis saves após a fuga](saves.zip) · [Teste de batalha](batalha.py)

## Tabelas das duas edições

Os [resultados por golpe](golpes.tsv) usam a referência de geração 9 do [@pkmn/dex 0.11.2](https://www.npmjs.com/package/@pkmn/dex/v/0.11.2), derivada do Pokémon Showdown. A origem é comunitária. Falta conferir a versão oficial e o conteúdo das expansões antes do aceite final. O [resumo](auditoria.json) identifica os GBAs, arquivos de entrada e a extração por SHA-256. O script só reúne os dois relatórios depois de comparar as tabelas da Normal e da Hard.

- Dos 934 IDs de golpes lidos, 685 correspondem a entradas com número positivo e sem marca de exceção na referência. As categorias coincidem nos 275 físicos, 196 especiais e 214 de status. Os outros 249 IDs estão em `fora_da_amostra`.
- Entre tipo, categoria, poder, precisão, PP e prioridade, a diferença foi **Strength**. O jogo usa Pedra e a referência usa Normal. A [regra do projeto](../../../tools/hoenn/import_battle_database.py) mantém essa escolha. Cut é Grama por outra regra local e está fora dos 685. Preservamos ambas.
- Em 28 golpes de poder variável ou dano especial, o motor usa um valor interno no lugar do zero da referência. A coluna `coeficiente` separa esses casos. O cálculo de cada efeito ainda precisa de teste próprio.

## Repertórios

A [matriz](repertorios.tsv) cobre 493 números nacionais e 701 IDs de espécies e formas dentro do limite. Entre as espécies principais, há 353 com dados diretos e 140 classificadas como `Past`. Somando formas, foram comparados 396 IDs com métodos diretos. Estar na tabela compilada, por si só, não comprova acesso durante a campanha.

| Método direto | Pares da referência | Ausentes na ROM | Pares adicionais na ROM |
| --- | ---: | ---: | ---: |
| Nível ou evolução | 6.165 | 0 | 0 |
| Máquina ou tutor | 19.150 | 0 | 11.797 |
| Reprodução | 996 | 0 | 3.595 |

O script lê os ponteiros de cada espécie e as tabelas efetivas de máquinas e ovos. Compara os códigos de geração 9 `9L` (incluindo nível zero), `9M`, `9T` e `9E`. A contagem por nível inclui o nível de aprendizado. As demais contam cada combinação de espécie ou forma com o golpe uma vez por método. As colunas `outros` listam diferenças em relação ao método direto. A [base local](../../../tools/hoenn/data/nonlevel-moves.json) também admite transferências antigas e herança de pré-evoluções. Remover essas entradas em bloco poderia tirar golpes de campo e quebrar compatibilidade.

Os outros 305 IDs permanecem separados. A fonte marca 227 como `Past`, 17 como `Future` e dois como `LGPE`. Há 29 sem chave na referência do repositório e 30 sem tabela direta para os métodos comparados. Por exemplo, Deoxys Defesa e Rotom Wash exigem conferir o compartilhamento de repertórios e as mudanças de forma. A coluna `geracao_local` indica a origem do repertório por nível no repositório quando conhecida. Um traço indica lista vazia ou falta de comparação, conforme o grupo.

## Criação e aprendizado no mGBA

O teste executou as rotinas nativas da v12 em cópias descartáveis dos saves de 24 insígnias. A matriz inclui todas as 493 espécies principais. O objetivo é verificar se o jogo aplica o repertório que está na ROM. Para as espécies fora de Scarlet e Violet, a comparação usa o repertório local de origem.

| Verificação por edição | Resultado na Normal e na Hard |
| --- | ---: |
| Criação nos níveis 1, 5, 20, 50 e 100 | 2.465 de 2.465 |
| Ofertas por nível acima de 1 | 5.075 em 4.975 grupos de nível |
| Ofertas marcadas como evolução, nível zero | 124 |
| Ofertas adicionais da rotina de evolução, nível 100 | 4 |

Em cada criação, o teste decifra os quatro espaços da equipe, confere a ordem dos golpes e os PP iniciais. Para as ofertas por nível ou evolução, prepara espaços vazios e pede os golpes do grupo à rotina do jogo até encerrar a lista. Isso permite conferir os grupos com vários golpes, sem passar pela escolha de qual golpe substituir.

A rotina de evolução também lista Psychic de Mew, Perish Song de Celebi, Seed Flare de Shaymin e Judgment de Arceus, todos do nível 100. Esses quatro registros seguem o comportamento previsto no [teste histórico](../../../tools/hoenn/validate_learnsets.py). A chamada isolada não demonstra uma oferta antecipada durante uma evolução de campanha.

[Resultados da Normal](aprendizado-Normal.json.gz) · [Resultados da Hard](aprendizado-Hard.json.gz) · [Execução](aprender.py)

Cada vetor no JSON traz os quatro IDs e depois os quatro valores de PP. O verificador compara as duas edições, confere as ofertas com a referência do repositório e exige que cada golpe inicial esteja disponível no nível indicado.

## O que ainda falta

- Resolver a referência oficial de cada exceção e distinguir formas, transferências e acesso real a máquinas, tutores e creche.
- Revisar as 385 ocorrências preservadas em 73 registros e validar confrontos pelos caminhos normais. Conferir selvagens, presentes, alvos, contato, efeitos e interações em batalha. Estender a verificação dos menus além de Swampert e Rotom.
- Testar a campanha e os golpes de campo após qualquer ajuste. As outras três edições do plano não foram abertas nesta rodada.

## Reprodução

Na raiz, `python3 Aqui/ia5-camaras-e-treino/golpes/conferir.py` verifica os arquivos com a biblioteca padrão, decifra a equipe dos seis saves e confere os PP. Para repetir o ensaio, use Python 3.10 ou superior com asserções, Pillow, Node.js, npm, compilador C e libmgba-dev. A execução arquivada usou mGBA 0.10.5. Defina `CAMPANHA205` com os arquivos `Normal.gba` e `Hard.gba` do #205.

```bash
set -eu
p=Aqui/ia5-camaras-e-treino/golpes
tmp=$(mktemp -d)
npm install --prefix "$tmp" --ignore-scripts --no-audit --no-fund @pkmn/dex@0.11.2
NODE_PATH="$tmp/node_modules" node "$p/referencia.cjs" > "$tmp/sv.json"
python3 "$p/auditar_sv.py" "$tmp/sv.json" "$CAMPANHA205" "$tmp/saida"
cmp "$p/auditoria.json" "$tmp/saida/auditoria.json"
cc -O2 -fPIC -shared "$p/estado.c" -o "$tmp/estado.so" -lmgba
for ed in Normal Hard; do
    python3 "$p/batalha.py" "$tmp/estado.so" "$ed" "$CAMPANHA205/$ed.gba" "$tmp/saida"
    python3 "$p/aprender.py" "$tmp/estado.so" "$ed" "$CAMPANHA205/$ed.gba" "$tmp/saida/aprendizado-$ed.json.gz"
done
```
