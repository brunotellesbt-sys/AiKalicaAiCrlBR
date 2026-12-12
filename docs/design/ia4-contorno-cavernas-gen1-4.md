# Contorno das cavernas marítimas · IA 4 · 12/12/2026

O autor apontou os cantos noroeste e nordeste da Moon-Dream Cave. O teste de acesso anterior passava porque a porta funcionava e a praia diante dela era transitável. A câmera da entrada deixava o fundo da ilha fora do quadro. O primeiro reparo do [#207](ia4-moon-dream-gen1-4.md) cobriu a praia provisória ao norte de Lavender. A revisão atual cobre também as ilhas que já estão na campanha do #210.

## Praia que aparece na foto

![Protótipo, entrada nova e dois cantos no piloto](../../Aqui/provas-gen1-4/ia4/fachadas/moon-dream.png)

Em cima, a entrada do protótipo antigo à esquerda e a do teste atual à direita. Embaixo, as vistas noroeste e nordeste. A formação continua inteira, com 81 casas de rocha e porta, 161 de areia e uma volta de 46 passos. A ilha de teste é 99.1. Na campanha distribuída, a entrada continua em 92.36 até a integração da nova costa.

## Ilhas que já existem no jogo

![Comparação da campanha com as alterações em 92.36 e 93.33](../../Aqui/provas-gen1-4/ia4/fachadas/antes-depois.png)

A coluna esquerda mostra a campanha do #210. A direita mostra o [reparo para Normal e Hard](../../mods/hoenn/gen1-4-fachadas/README.md). Em 14 das 18 ilhas, o topo da rocha encostava no mar. Aumentar a praia sobre a água invalidaria posições antigas de Surf. A solução foi recuar a rocha dentro do espaço que ela já ocupava. Assim 395 casas antes bloqueadas passam a ser areia acessível.

| Ilhas em JourneyAtlasCave | Mapas na ordem dos IDs | Intervenção |
| --- | --- | --- |
| 00, 04, 05, 07, 14 | 93.33, 90.42, 91.86, 95.27, 92.76 | Formação de 65 casas, com 16 liberadas para areia em cada ilha. |
| 08 a 13, 15 a 17 | 90.95, 90.69, 90.74, 90.68, 92.35, 92.36, 93.90, 93.87, 92.60 | Formação de 46 casas, com 35 liberadas por ilha. As peças de praia acompanham a linha de água, inclusive nas diagonais. |
| 01, 02, 03, 06 | 94.88, 90.39, 95.2, 95.26 | Mantidas as 81 casas. Apenas cinco peças opacas do lado direito em cada formação recebem a face externa com fundo de areia. |

![Detalhe da lateral direita em 94.88](../../Aqui/provas-gen1-4/ia4/fachadas/lateral.png)

Na comparação ampliada, a sombra quadrada da direita era parte da rocha. Usar as faces de contorno do próprio banco corrige a transição. Os bancos compartilhados ficam intactos. A distância das edições à borda externa é de oito ou mais casas. A faixa de sete casas que os vizinhos podem carregar, as conexões e as coordenadas do Atlas são preservadas. Os três mapas com personagem, 90.69, 90.68 e 92.60, mantêm seus eventos.

## Retomada e regressão

![Passagem pelos cantos e a mesma bateria aberta sem e com a correção de Continue](../../Aqui/provas-gen1-4/ia4/fachadas/cantos.png)

Para reproduzir a falha de retomada, salve no #210 em 92.36, posição (24, 10). Ao abrir a bateria com o terreno novo e sem o ajuste de Continue, a vista salva recoloca a peça `0499` em (20, 9). A tela inferior esquerda mostra o resultado. A inferior direita mostra o mesmo save com a correção. O jogo reconstrói o terreno dessas ilhas estáticas e segue a rotina de interiores e da torre.

O [registro de testes](../../Aqui/provas-gen1-4/ia4/fachadas/README.md) separa as câmeras, os controles negativos e os trajetos realizados no mGBA. O teste local coloca o personagem na água adjacente e percorre a ilha por comandos. A travessia desde o porto, os encontros e o retorno correspondem ao ensaio privado de Lavender. Nesse ensaio a comparação da divisa cobre os dois sentidos e as oito fases da maré.

A IA 3 ainda precisa registrar a costa definitiva no Atlas. A IA 5 deve rever AREA quando a geografia for integrada. A IA 1 cuida da composição e da publicação. A alteração de terreno pode ser testada separadamente na campanha do #210.
