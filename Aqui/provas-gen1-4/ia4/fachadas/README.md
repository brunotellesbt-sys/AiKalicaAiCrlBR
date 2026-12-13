# Praias das 18 cavernas · Gen 1–4

O material abaixo documenta o #213. Na revisão posterior ao #228, a IA 4 [completou as curvas e repetiu os percursos](../curvas/README.md). A entrada da Moon-Dream na campanha permanece em Five Island.

[Normal](Normal.json) · [Hard](Hard.json) · [Telas, mapas inteiros e registros](provas.zip) · [BPS e hashes](../../../../mods/hoenn/gen1-4-fachadas/README.md)

## A foto da Moon-Dream Cave

Na primeira linha, a captura do protótipo descartado à esquerda e a mesma câmera no piloto atual à direita. A segunda linha mostra o jogador a noroeste e a nordeste. A praia de Lavender ainda usa uma cena temporária para o teste do #207.

![Frente e cantos no piloto de Lavender](moon-dream.png)

## O que muda na campanha do #210

À esquerda fica a edição original e à direita a candidata. A primeira linha mostra a Moon-Dream Cave em 92.36. A segunda mostra a entrada de 93.33. A montanha recua para caber dentro do terreno. A água, os recifes e as portas permanecem nas mesmas coordenadas.

![Comparação de duas formas de montanha](antes-depois.png)

Abaixo, o detalhe em 94.88. Havia espaço para caminhar, mas as quinas à direita acabavam em quadrados roxos. A correção preserva o tamanho da montanha.

![Lateral antes e depois](lateral.png)

Em 92.36, a primeira linha mostra a passagem atrás da caverna. Na segunda, o mesmo save do #210 foi aberto sem e com o reparo de Continue. À esquerda dá para ver a rocha antiga reaparecer em cima da areia. À direita o jogador volta ao mesmo lugar, com a vista correta.

![Noroeste, nordeste e controle da retomada](cantos.png)

## Verificações por edição

- **Desenho.** O mGBA percorre toda a extensão dos 18 mapas. As vistas de cada trecho usam a mesma fase da maré e duas posições de câmera para recuperar o chão sob o jogador. Os panoramas finais das duas edições coincidem pixel por pixel. Fora das 1.089 casas modificadas, cada pixel também precisa coincidir com a vista original da Normal. O arquivo guarda os mapas originais dessa edição. Os quadros individuais vêm diretamente do jogo.
- **Geometria.** A revisão compara as 24.916 casas, incluindo 19.404 de água e recife. Cada fileira de rocha precisa ter as duas pontas corretas. A verificação exige um intervalo de duas casas até o mar, inclusive nas diagonais. Há um caminho por terra entre todas as casas de areia de cada ilha. Quatro defeitos introduzidos em cópias de cada mapa precisam ser rejeitados, uma peça quadrada e uma falha de areia em cada canto superior.
- **Percurso.** A cópia de teste começa no Surf diante da ilha. O jogador desembarca, contorna a formação a pé, entra, sai e volta ao ponto inicial no mar. Ao todo são 682 passos só nas 18 voltas. É um ensaio local. A navegação entre ilhas fica fora desses trajetos.
- **Baterias.** Em cada ilha o teste salva no #210, reabre na candidata, compara toda a grade ativa, anda, salva em uma segunda posição e reabre. Outra bateria começa no mar atrás da ilha. O jogador precisa continuar em Surf, desembarcar pelo norte e voltar à água. O caso 13 também comprova o defeito ao desativar apenas a rotina nova.
- **Integridade.** O verificador reaplica os patches. Ao repor os blocos editados, a chamada de Continue e a reserva de 128 bytes, o arquivo precisa ser idêntico à entrada. Todas as alterações de terreno ficam a pelo menos oito casas das divisas. O verificador compara as dimensões, a porta completa e o hash de cada panorama com a outra edição.

## Ensaio separado de Lavender

O ensaio recompõe o #207 sobre a candidata e verifica que a ordem das duas mudanças produz o mesmo arquivo. A formação de 81 partes do piloto vem de 94.88, idêntica à antiga de 92.36. A rotina de Cerulean confere também o conteúdo da extensão de Continue antes de mudar o trecho anterior.

| Edição | SHA-256 do teste privado com a costa |
| --- | --- |
| Normal | `c2b76a2991d22e670337e3140a975aa080b7e43c672e002a9c291402ab26428d` |
| Hard | `e1c875f548f07733ca82282d280c5ae329b5f197c17ac51482f37717b3c36b21` |

O percurso parte de Lavender Port, passa pela divisa, contorna a praia, entra na caverna e volta ao porto. As duas ordens de captura de Cresselia e Darkrai partem do mesmo vestíbulo. Shaymin usa a antiga ilha. O ensaio verifica ainda três saves antigos, as saídas, os bloqueios, a Pokédex, a torre e as escadas de Cerulean. A comparação da câmera cobre 120 posições e oito fases da água na ida e na volta. As provas da costa ficam na pasta `piloto` de cada edição no ZIP.

## Reprodução

Use o repositório completo, Python 3.11 ou superior sem `-O`, Pillow, binutils ARM, um compilador C e libmgba-dev 0.10.5. Defina `BASE210` como a pasta com as duas entradas da tabela dos BPS. As posições iniciais são preparadas em cópias dos saves da campanha. O piloto fornece uma Master Ball para cada captura. Os trajetos, as batalhas e as retomadas usam os comandos do jogo no emulador sem limite de velocidade.

```sh
set -eu
dir=$(mktemp -d)
t=Aqui/provas-gen1-4/ia4/fachadas
p=mods/hoenn/gen1-4-fachadas
cc -O2 -shared -fPIC tools/rom_hacks/mgba_bridge.c -lmgba -o "$dir/bridge.so"
python3 "$p/fachadas.py" "$BASE210" "$dir/rom"
for ed in Normal Hard
do
  cmp "$dir/rom/$ed.bps" "$p/$ed.bps"
  for programa in vistas circuito retomadas mar piloto divisa
  do
    python3 "$t/$programa.py" "$ed" "$BASE210" "$dir/rom" "$dir/bridge.so" "$dir/telas"
  done
done
python3 "$t/resumo.py" "$BASE210" "$dir/rom" "$dir/telas" "$dir/relatorio"
```
