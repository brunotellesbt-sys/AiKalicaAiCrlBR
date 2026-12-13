# IA 2 · Duas Ligas, a TV de Littleroot e a Creation Cave

**Red conquistou Hoenn e Kanto nas quatro partidas.** Continue reabriu os registros do segundo Hall em casa. As baterias guardam as 24 insígnias, os dois títulos, a seletiva, os 18 recrutas derrotados, o desfecho da Galactic e suas três recompensas. As partidas partem do [retorno do primeiro Hall](README.md) do #211. São duas ordens regionais por edição, com origem comum e o mesmo protagonista.

**Depois do epílogo** · [Balcão de Oldale, viagens assistidas e controle de Lorelei no #228](ilhas-228/README.md).

## Onde continuar

Use uma cópia do SAV da sua edição. Cada ZIP tem as pastas `A` e `B`. O primeiro par de arquivos permite jogar o pós-jogo antes de usar o atalho das quatro Master Balls. O segundo reabre a partida no salão depois das capturas.

| Arquivo para extrair | Normal | Hard |
| --- | --- | --- |
| `dois-titulos.sav` | [Segundo Hall](segundo-hall/Normal.zip) | [Segundo Hall](segundo-hall/Hard.zip) |
| `criacao.sav` | [Epílogo](criacao/Normal.zip) | [Epílogo](criacao/Hard.zip) |

| Partida | Primeiro título | Segundo título | TV | Ordem do pós-jogo |
| --- | --- | --- | --- | --- |
| A | Hoenn | Kanto | Vermelho | Porygon, depois as quatro capturas |
| B | Kanto | Hoenn | Azul | Quatro capturas, depois Porygon |

Os 104 SAVs e 604 PNGs desta rodada estão nos oito pares de ZIPs. Os prefixos SHA-256 abaixo identificam os pontos de retomada nas candidatas sobre o #215.

| SAV | Normal A | Normal B | Hard A | Hard B |
| --- | --- | --- | --- | --- |
| Dois títulos | 614440b9b592 | 66392d12ed4f | 4871f78fd6a6 | 5b4de9ac9672 |
| Criação | bcc31183c693 | b0933b0edf30 | f156e833e30c | 3ac1cdad1002 |

### Birth Island

Em uma cópia de cada partida de dois títulos, atravessei Mossdeep a pé a partir da frente do ginásio. Recusei o AuroraTicket, aceitei a segunda oferta e reabri o save. A nova conversa preservou um S.S. Ticket e um AuroraTicket. Depois de um atalho até a porta do porto em Lilycove, entrei no edifício e embarquei pelos controles. Na ilha, usei as onze posições do triângulo, capturei Deoxys com uma Master Ball acrescentada após o desembarque e salvei. Voltei de barco após reiniciar. A gravação em Lilycove manteve Castform e Deoxys no PC e os dois bilhetes na bolsa.

[Normal](aurora/Normal.zip) · [Hard](aurora/Hard.zip). Em A ou B, extraia `aurora.sav` para jogar a viagem, `deoxys.sav` para retomar na ilha ou `lilycove.sav` para reabrir em frente ao porto. Esta sequência parte de `dois-titulos.sav`, separada do teste de Porygon. [Percurso de referência da IA 4](../../provas-gen1-4/ia4/deoxys/verificar.py) · [Sequência do triângulo](../../ia5-camaras-e-treino/lavender/provas.py)

| Enigma | Combate | Depois da viagem |
| --- | --- | --- |
| ![Última posição do triângulo](aurora/triangulo-10.png) | ![Deoxys](aurora/batalha-386.png) | ![Retomada no porto](aurora/lilycove-continue.png) |

### Família e Ligas

Depois de Hoenn, a mãe entrega um S.S. Ticket. A TV abre a escolha de cor. O professor Birch espera na saída e acompanha Red ao laboratório. Em B, antes de vencer Hoenn, a mãe oferece descanso e o professor permanece ausente. A visita repetida após SAVE e Continue preservou uma unidade do bilhete e a escolha da TV. O evento não se repetiu ao retornar com o segundo título em A. O S.S. Ticket é o item 727. O Eon Ticket é outro item. O teste verifica a escolha da cor e a conclusão da cena. O [código da família](../../../tools/hoenn/prepare_family_postgame.py) mantém os encontros errantes desativados nas rotas. O [roteiro do cartógrafo](../../roteiros-gen1-4/eventos-originais.md#latias-e-latios) prevê reabri-los depois do capítulo e ainda depende de revisão. Na versão atual, os [testes da IA 5](../../ia5-camaras-e-treino/bilhetes/README.md#latias-e-latios) associam vermelho a Latios em Southern Island e azul a Latias na ilha.

| Bilhete | Escolha de cor | Segundo Hall |
| --- | --- | --- |
| ![Entrega do bilhete em casa](segunda-liga/bilhete.png) | ![Escolha na TV](segunda-liga/cor.png) | ![Cerimônia em Kanto](segundo-hall/cerimonia.png) |

A primeira ida a Kanto após o título de Hoenn revelou que o Continue trocava o time de Lorelei. Para isolar a causa, joguei o duelo pela porta, depois de reiniciar no #215 e com o mesmo arquivo reiniciado na candidata. Os dois primeiros casos usam cópias da mesma origem do #211. O terceiro usa exatamente a gravação do segundo, inclusive o mesmo SHA-256. Em B a revanche era legítima e também precisava sobreviver ao reinício. [Causa, equipes e BPS](../../../mods/hoenn/gen1-4-regiao-continue/README.md).

Na campanha corrigida, entrei na Liga pela portaria, salvei na primeira sala e após cada vitória. Percorri as demais salas até a cerimônia pelos controles. Foram 16 duelos da Elite e quatro com os campeões. Usei as Poções disponíveis pelo menu. A verificação confere a quantidade consumida, o aumento de PS e a contagem na mochila salva.

### Porygon e o quarteto

Em cada partida recusei a conversa inicial, salvei e voltei para aceitar. Retomei nas lembranças e no teclado, testei uma nota errada e toquei meio, esquerda e direita. Os dois Porygon permaneceram no Centro e o epílogo continuou disponível no salão.

Entrei em cada uma das quatro câmaras a pé, confirmei o encontro, usei a bola pelo menu, salvei diante do local da captura e voltei ao salão. Conferi o desaparecimento do ator, a espécie da batalha e o conteúdo dos registros do PC após reiniciar. Castform permaneceu na primeira vaga. As seguintes receberam Dialga, Palkia, Giratina e Arceus. A conclusão do capítulo preservou as capturas anteriores em B e deixou as quatro disponíveis em A.

| Primeira nota retomada | Encontro com Arceus | Epílogo retomado |
| --- | --- | --- |
| ![Teclado](criacao/teclado-continue.png) | ![Batalha](criacao/batalha-493.png) | ![Creation Cave](criacao/criacao-continue.png) |

## Limites e reprodução

As candidatas usam [o manifesto da correção sobre o #215](../../../mods/hoenn/gen1-4-regiao-continue/manifest.json). O primeiro ensaio, preservado no commit `cb1f674b`, utilizou a base do #210. O mGBA 0.10.5 rodou sem limitador e com texto FAST. Usei posicionamento assistido em viagens longas, inclusive para chegar ao Centro, às portarias e ao salão. Os saves anteriores já haviam usado Rare Candies e Master Balls. Para o quarteto, cada cópia recebeu quatro Master Balls no primeiro espaço livre sem remover as bolas anteriores. Não houve edição de títulos, vitórias, etapas da história ou capturas. A diferença de níveis entre Swampert e os cinco reservas ainda impede concluir o balanceamento de Normal e Hard.

Na pasta deste documento, com Python e Pillow, execute os verificadores a seguir. Eles leem os SAVs de 128 KiB, conferem a bateria de origem, os 15 setores do registro anterior, o contador, os checksums, as telas e a sequência de controles. Os cenários de Birth Island, de Lorelei e das seções especiais usam cópias à parte. Apenas `segunda-liga`, `segundo-hall` e `criacao` formam a continuação principal.

```sh
set -eu
python3 conferir_duas_ligas.py
python3 conferir_segundo_hall.py
python3 conferir_lorelei.py --porta
python3 conferir_lorelei.py --publica
python3 conferir_lorelei.py
python3 conferir_lorelei.py --integrada
python3 secoes.py
python3 conferir_criacao.py
python3 conferir_aurora.py
python3 test_provas.py
```

A opção `--integrada` usa os [registros do #221](../../../mods/hoenn/gen1-4-escadas-ligas/README.md) e preserva os ZIPs da candidata do #219. Para renovar os registros do #221, use o coletor daquele pacote.

Para jogar novamente, use a [ponte de campo](../rodada-144/bridge_campo.c). Defina `BASE` como a ROM do #215, `ROM` como a candidata da mesma edição e `PONTE` como a biblioteca compilada. Exemplo para Hard A, com diretórios separados. O caminho de cada trecho começa no ZIP correspondente. Para renovar um ZIP, execute as quatro combinações da etapa e use `--empacotar DIRETORIO` no verificador correspondente antes de seguir.

```sh
set -eu
out=$(mktemp -d)
python3 duas_ligas.py Hard A "$ROM" "$PONTE" "$out/elite"
python3 segundo_hall.py Hard A "$ROM" "$PONTE" "$out/hall"
python3 lorelei.py --porta Hard A "$BASE" "$PONTE" "$out/porta"
python3 lorelei.py --publica Hard A "$BASE" "$PONTE" "$out/publica"
python3 lorelei.py Hard A "$ROM" "$PONTE" "$out/corrigida"
python3 secoes.py --jogar Hard A "$ROM" "$PONTE" "$out/secoes"
python3 criacao.py Hard A "$ROM" "$PONTE" "$out/criacao"
python3 aurora.py Hard A "$ROM" "$PONTE" "$out/aurora"
```
