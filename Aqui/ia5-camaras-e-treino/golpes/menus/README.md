# Swampert reaprende Earthquake em Two Island

O tutor do #210 recusou Swampert nas duas edições, embora Fallarbor oferecesse Earthquake ao mesmo Pokémon. A [correção do evento](../../../../mods/hoenn/gen1-4-reaprendizado/README.md) permite recuperar o golpe na ilha e cobra apenas quando o jogador confirma a troca. Os dois patches aguardam integração pela IA 1.

## Como reproduzir no jogo

1. Na [Normal ou Hard de 24 insígnias da IA 2](../../../provas-ia2-gen1-4/24-insignias/), use cinco Rare Candies em Swampert. Ao chegar ao nível 42, aceite Muddy Water no lugar de Earthquake. Salve e use Continue.
2. Com dois Tiny Mushrooms, fale com o tutor de Two Island e selecione Swampert. No #210 ele diz que não tem golpes a ensinar. Na candidata aparece a lista iniciada por Earthquake.
3. Desista e confira a mochila. Repita a conversa, escolha Earthquake, substitua Muddy Water e confira a cobrança. Salve, reinicie e verifique os PP.

Os arquivos `antes.sav` e `depois.sav` já contêm Muddy Water, respectivamente na distribuição do #210 e na candidata. Cada teste dos tutores partiu de `antes.sav` para verificar a compatibilidade com o save anterior. Os cogumelos e a Heart Scale foram acrescentados somente na preparação de cada visita.

## O que passou nas duas edições

| Caso | Resultado |
| --- | --- |
| Recusar Muddy Water | Mantém Earthquake com 0 PP. Restam quatro dos nove doces. |
| Aceitar Muddy Water | Substitui o primeiro golpe e recebe 10 PP. Preserva Ice Beam, Surf e Rock Smash. |
| Um Tiny Mushroom | Não abre a escolha da equipe. Mantém o item. |
| Paras sem golpes disponíveis | Volta à equipe sem cobrar. |
| Desistir na lista do tutor | Preserva os dois Tiny Mushrooms com Swampert na primeira ou na segunda posição. |
| Fallarbor | Seleção pelo PC, aba de equipe. Cobra uma Heart Scale. |
| Two Island, um tipo de cogumelo | Cobra dois Tiny Mushrooms ou um Big Mushroom, conforme o estoque. |
| Two Island, três pequenos e dois grandes | Escolher os pequenos deixa um pequeno e dois grandes. Escolher o grande deixa três pequenos e um grande. |

Nas cinco visitas pagas de cada edição, Earthquake voltou com 10 PP. A equipe e os itens persistiram após SAVE, reinício do mGBA e Continue. Depois de cada retomada o jogador usou Surf da margem em `(76,17)`, de `(4,2)` até `(3,2)`. Surf preservou os 9 PP da Normal e os 8 da Hard.

No Rusturf Tunnel, o jogador entrou em batalha com o save de Two Island pago com dois cogumelos pequenos. Na Normal, Nidorino de nível 12 caiu de 36 para 0 HP. Na Hard, Nidoking de nível 12 caiu de 41 para 0 HP. Nas duas partidas, Earthquake passou de 10 a 9 PP e manteve os 9 após nova gravação e Continue. O encontro é aleatório. O verificador considera o custo adicional de Pressure se a habilidade aparecer em uma nova execução.

## Provas e limites

- [Normal](Normal.json) e [Hard](Hard.json) registram os SHA-256, os controles, a mochila e os golpes. A ordem da mochila é Rare Candy, Heart Scale, Tiny Mushroom e Big Mushroom. Os vetores de golpes trazem quatro IDs seguidos dos quatro PP. A posição na equipe começa em zero.
- Os ícones foram lidos no sprite visível, incluindo a posição e o índice gráfico. Os códigos 0, 1 e 2 representam físico, especial e status. A troca por nível mostra Earthquake, Ice Beam, Surf, Rock Smash e Muddy Water. A lista do tutor mostra Earthquake, Hammer Arm, Tackle, Growl e Water Gun. A [prova do #208](../README.md) mede a categoria em batalha para outra amostra.
- Os [16 saves](saves.zip) incluem por edição duas gravações de nível, cinco de tutores e uma de batalha. O [verificador](verificar.py) confere o hash e os setores da gravação mais recente, decifra Swampert e a mochila e compara os dados com o resultado esperado. Os casos de recusa são observações do emulador.
- O [ensaio](testar_menus.py) usa mGBA 0.10.5 sem limitador de velocidade e texto FAST. O teste volta uma vez à oferta de nível para comparar as duas respostas. Prepara o ponto de partida de cada trecho e os itens dos tutores. Usa os controles para entrar pelas portas, escolher, ensinar, pagar, salvar, surfar e lutar. Não escreve golpes, PP, inimigos ou resultados. A prova cobre essa amostra e o acesso local a Surf. Ficam de fora a viagem completa, a obtenção dos itens e os demais repertórios.

## Reprodução automatizada

A partir da raiz, com Python 3.10 ou superior e asserções ativas, a verificação dos arquivos arquivados dispensa ROM e emulador.

```bash
p=Aqui/ia5-camaras-e-treino/golpes
python3 "$p/conferir.py"
python3 "$p/menus/verificar.py"
```

Para repetir o percurso, instale Pillow, um compilador C e libmgba-dev. Defina `base210` com o diretório das [duas entradas](../../../../mods/hoenn/gen1-4-varas-sevii/README.md). Use uma pasta temporária para as novas ROMs e baterias.

```bash
set -eu
p=Aqui/ia5-camaras-e-treino/golpes
tmp=$(mktemp -d)
m=mods/hoenn/gen1-4-reaprendizado
python3 "$m/build.py" "$base210" "$tmp/jogos"
for file in manifest.json Normal.bps Hard.bps; do cmp "$m/$file" "$tmp/jogos/$file"; done
cc -O2 -fPIC -shared "$p/estado.c" -o "$tmp/estado.so" -lmgba
for ed in Normal Hard; do
    nome="Pokemon-Journey-Gen1-4-$ed.gba"
    python3 "$p/menus/testar_menus.py" "$tmp/estado.so" "$ed" \
        "$base210/$nome" "$tmp/jogos/$nome" "$tmp/saida"
done
```

Os novos relatórios ficam em `$tmp/saida/Normal/Normal.json` e `$tmp/saida/Hard/Hard.json`. Os hashes das ROMs precisam coincidir com o manifesto. A hora de gravação e o sorteio da batalha podem alterar os saves.
