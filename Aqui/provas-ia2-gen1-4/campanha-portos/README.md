# IA 2 · Ginásios, portos e reencontros na Gen 1–4

As quatro travas de ginásio funcionaram nas duas ordens e nas duas dificuldades da candidata de campanha do [PR #183](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/pull/183). Antes da 7ª, 11ª, 15ª e 18ª insígnias, a porta avisou que faltava uma vitória sobre o rival. O jogador venceu no porto, salvou, fechou o núcleo do mGBA e entrou pela mesma porta após Continue. Os líderes entregaram as insígnias em batalha.

[Resultados por combate](batalhas.tsv) · [Normal](Normal.zip) · [Hard](Hard.zip) · [SHA-256](SHA256SUMS)

## O que é possível retomar

Cada linha parte de uma cópia independente do save indicado, igual para Normal e Hard. As pastas A e B mudam a ordem dos ginásios e dos portos. As setas indicam a sequência de vitórias. Os deslocamentos longos, a posição diante dos líderes e a aproximação a portas e NPCs usaram teletransporte. O jogo processou as entradas, os diálogos, as batalhas, a cura no Centro Pokémon e as gravações pelos controles.

| Pasta | Partida | Sequência |
| --- | --- | --- |
| inicio-A | [5 insígnias](../campanha-sete/FieryPath-Eren2-5.sav) | Eren 2 → Morty → Slateport → Candice → Luffy 2 → Bugsy → Clair → Karen → One Island → Oak → Luffy 3 |
| inicio-B | Mesmo save de 5 | Eren 2 → Bugsy → Vermilion → Candice → Luffy 2 → Karen → Clair → Morty → Lavender → Oak → Luffy 3 |
| meio-A | [13 insígnias](../quatro-encontros/Rota18-antes-Eren3.sav) | Eren 3 → Vermilion → Slateport → Clair → Lavender → Bugsy → Luffy 4 → Karen → Oak → One Island → Candice |
| meio-B | Mesmo save de 13 | Eren 3 → Lavender → One Island → Karen → Slateport → Bugsy → Luffy 4 → Clair → Oak → Vermilion → Candice |
| final | [20 insígnias](../quatro-encontros/BerryMaster-antes-Eren4.sav) | Eren 4 na Rota 123 e as oito vitórias registradas após Continue |
| pos | [24 insígnias](../24-insignias/hard-24-insignias.sav) | Início de Porygon → Lavender → Slateport → Vermilion → One Island → segunda etapa na Creation Cave |

No trecho inicial, Luffy apareceu na Rota 13 com sete insígnias e no convés com 11. No trecho do meio, apareceu em Water Path com 15. Eren apareceu nas rotas 112, 17 e 123 com 5, 13 e 20. Os primeiros encontros já estavam registrados. Os trechos cobrem duas ordens de 5 a 11 e de 13 a 18. Os saves de 13, 20 e 24 recuperam marcos anteriores da campanha, com o contador dos portos inicialmente zerado. As ligações entre os trechos e a jornada completa desde NEW GAME ainda precisam de validação na composição final.

### Como conferir as travas

| Insígnias antes da porta | Ginásio | Vitórias antes → depois | Porto na ordem A | Porto na ordem B |
| ---: | --- | --- | --- | --- |
| 6 | Candice | 0 → 1 | Slateport | Vermilion |
| 10 | Oak | 1 → 2 | One Island | Lavender |
| 14 | Bugsy | 2 → 3 | Lavender | Slateport |
| 17 | Candice | 3 → 4 | One Island | Vermilion |

| Hard com 17 insígnias | Quarta luta no porto | Entrada após Continue |
| --- | --- | --- |
| ![Bloqueio em Slateport](bloqueio.png) | ![Leaf em One Island](porto.png) | ![Ginásio de Candice](entrada.png) |

Em cada pasta, abra a imagem com sufixo `-bloqueado.png`, o registro do porto e a imagem `-aberto.png` do mesmo ginásio. Para conferir a retomada, carregue uma cópia de `porto-4-2.sav` de `meio-A` na edição correspondente. O registro guarda 17 insígnias e as quatro vitórias. O arquivo `insignia-18.sav` já inclui Candice. Em `pos`, cada SAVE após o duelo conservou a etapa 1 de Porygon. O último, `porygon.sav`, guarda a etapa 2 e os quatro portos em `0x6D4F`.

## Dificuldade e derrotas

| Edição | Batalhas | Vitórias | Derrotas em ginásios | Derrotas em reencontros | SAVE e Continue | Capturas de tela |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Normal | 67 | 58 | 6 | 3 | 68 | 256 |
| Hard | 69 | 57 | 8 | 4 | 70 | 266 |

Em cada edição houve 22 vitórias de ginásio, 16 nos portos e 11 contra Eren e Luffy, contando as repetições nas duas ordens. As 14 derrotas de ginásio foram contra Bugsy (2 na Normal e 3 na Hard) e Oak (4 na Normal e 5 na Hard). Todas terminaram em vitória na segunda ou terceira tentativa. O SAVE extra de cada edição vem do avanço da missão de Porygon. A coluna de Pokémon em pé na tabela de batalhas recebe um traço nas derrotas com retorno ao Centro, onde a equipe já aparece curada.

O controle escolhe golpes por prioridade a partir do adversário e dos PP disponíveis. Não usa itens em combate. Após perder, o jogador reaparece no Centro Pokémon. O teste grava a derrota, reabre a partida e confere as insígnias e os portos antes de tentar de novo. Na primeira derrota contra Bugsy, ensina Rock Tomb a Marshtomp pela mochila. Na primeira contra Oak, usa Ice Beam, recolhendo a TM13 no Navio Abandonado se necessário. As revanches variam também com os níveis sorteados e as ações do oponente.

### Reencontros opcionais depois das 24 insígnias

As quatro pastas abaixo passam por Pallet, Rota 107 e Rota 19, nessa ordem. Cada tentativa termina com SAVE e Continue. A vitória local em Pallet libera a equipe de seis do rival na Rota 19. Uma derrota deixa a equipe de cinco disponível. A Rota 107 tem seu próprio rival.

| Pasta | Bateria e equipe | Rivais em ordem |
| --- | --- | --- |
| hoenn | [Red, Swampert 37 e cinco reservas de níveis 8 a 10](../24-insignias/hard-24-insignias.sav) | May, Brendan, May |
| solo | Mesma bateria, só Swampert 37 em uma cópia experimental | May, Brendan, May |
| kanto | [Bateria histórica que registra Brendan, Blastoise 76 e cinco reservas](../../ia6-kanto/saves/normal-creation-antes-de-arceus.sav) | Leaf, Red, Leaf |
| red | [Bateria recuperada pela IA 5, com Red e a mesma equipe de Kanto](../../ia5-protagonista/saves/normal-creation-antes-de-arceus.sav) | Leaf, Brendan, Leaf |

Com a bateria recuperada de Kanto, o controle chegou à Rota 19 com Blastoise no nível 77. Na Normal, venceu Leaf com apenas um Pokémon de pé. Na Hard, perdeu e o Continue preservou as duas vitórias anteriores. A terceira luta da Normal ultrapassou o limite de espera inicial do teste. A execução registrada retomou o SAVE da Rota 107 após ampliar o limite para 1.200 ciclos do controle.

Na comparação de Pallet, Swampert começou com 129/129 PS e os mesmos quatro golpes nas quatro tentativas. Com as reservas, a média inteira da equipe era 13 e os adversários ficaram entre os níveis 8 e 14. Sem as reservas, a média subiu a 37 e os adversários ficaram entre 33 e 39. O controle venceu os três reencontros com as reservas e perdeu os três sem elas em cada edição. Somente o cenário `solo` removeu os cinco membros da equipe na memória de uma cópia. Nenhuma bateria de origem foi alterada.

| Pallet na Hard com as cinco reservas | Pallet na Hard com Swampert sozinho |
| --- | --- |
| ![May abre a luta com Mudkip](pallet-equipe.png) | ![May abre a luta com Swampert](pallet-solo.png) |

A [regra de nível](../../../tools/hoenn/prepare_live_gym_levels.py) dos treinadores comuns usa a [média da equipe](../../../tools/hoenn/wild.c) e sorteia de cinco níveis abaixo até dois acima, dentro dos limites do jogo. A diferença observada em Pallet é compatível com essa regra. Retirar as reservas também elimina as trocas possíveis. Para comparar Normal e Hard, vale manter a mesma composição nas duas e separar equipes de níveis próximos das que concentram experiência no inicial. Uma tentativa por combinação não estima a taxa de vitória dos jogadores.

### Condições das partidas

O mGBA 0.10.5 rodou sem limitador de velocidade e com texto FAST. Em todos os trechos, os níveis, atributos, golpes e itens iniciais vieram dos saves. A [campanha de Hoenn](../../IA2-DIARIO-GEN1-4.md) já usara Rare Candies, incluindo 16 para chegar ao nível 33, e Master Balls. Os saves de 20 e 24 insígnias de Hoenn já tinham Earthquake e Ice Beam ensinados por cheat. Alguns antecedentes de missões foram preparados na campanha de 24. A [campanha de Kanto](../../ia6-kanto/README.md) também usou atalhos antes destes testes. A diferença de protagonista entre as duas baterias de Kanto é anterior à rodada e está [documentada pela IA 5](../../ia5-protagonista/README.md).

## Reprodução e auditoria

Na raiz do repositório, use Python 3 e Pillow para conferir os arquivos sem ROM ou emulador.

```sh
python3 Aqui/provas-ia2-gen1-4/campanha-portos/conferir.py
```

Cada ZIP contém as baterias, as capturas nativas de 240 × 160 e um `resultado.json` por trecho. O JSON registra as equipes, comandos de ataque, estados, reposicionamentos e botões com duração e espera em quadros. A inicialização do núcleo e as esperas internas de carregamento ficam no código. O verificador compara o roteiro, a edição, os hashes de origem, a tabela de combates e a integridade dos arquivos. Lê os 15 setores da gravação mais recente, confere a sequência dos dois slots, a posição, o perfil do protagonista, a equipe, as insígnias, os portos e as variáveis de Eren/Luffy, Porygon e reencontros.

Para jogar novamente, use a [montagem do #183](../../../mods/hoenn/gen1-4-rival-team-fix/README.md) e os hashes `campanha.output_sha256` do [manifesto](../../../mods/hoenn/gen1-4-rival-team-fix/validation.json). Essa candidata ainda aguarda a integração da migração costeira do #180. A publicação é da IA 1. O exemplo usa libmgba-dev e pressupõe as duas candidatas em `/tmp/candidatas`.

```sh
set -eu
base=Aqui/provas-ia2-gen1-4
pasta=$base/campanha-portos
destino=$(mktemp -d)
cc -O2 -shared -fPIC "$base/rodada-144/bridge_campo.c" -lmgba -o "$destino/campo.so"
for ed in Normal Hard; do
    rom="/tmp/candidatas/Pokemon-Journey-Gen1-4-$ed.gba"
    for fase in inicio meio final pos hoenn kanto solo red; do
        python3 "$pasta/jornada.py" "$ed" "$fase" "$rom" "$destino/campo.so" "$destino/$ed/$fase"
        case "$fase" in
            inicio|meio)
                python3 "$pasta/jornada.py" "$ed" "$fase" "$rom" "$destino/campo.so" "$destino/$ed/$fase--reverse" --reverse
                ;;
        esac
    done
done
```

O comando `python3 "$pasta/conferir.py" --empacotar "$destino"` substitui os dois ZIPs, a tabela e os hashes da pasta de provas. Use uma cópia de trabalho para guardar outra rodada. O relógio e os sorteios do emulador podem mudar os confrontos.
