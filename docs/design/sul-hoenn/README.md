# Surf no sul de Hoenn

[Mapa atualizado](../../../mods/hoenn/gen1-4-sul-hoenn/atlas.png) · [Montagem e reprodução](../../../mods/hoenn/gen1-4-sul-hoenn/README.md) · [Originais Normal](../../../mods/hoenn/gen1-4-sul-hoenn/provas/Normal.zip) · [Originais Hard](../../../mods/hoenn/gen1-4-sul-hoenn/provas/Hard.zip)

À esquerda, a Gen 1–4 do #355. À direita, a mesma posição na Normal `87e2652d`. Os arquivos acima contêm as imagens sem ampliação das duas edições, os controles registrados, os hashes e as baterias usadas no Continue. A Hard é `ca257193`.

No recorte do Atlas, observe a ligação curta à direita, junto a Ever Grande, e o traçado abaixo de Mirage Island. O cursor está na 131 para deixar o ramal da 128 visível.

![Comparação ampliada das duas mudanças](mapa.png)

## 1 · Rota 128

O cursor da primeira foto fica logo acima da ligação curta entre a 128 e a costa oeste de Ever Grande. Retiramos esse ramal. A linha vertical da 128 continua no Atlas.

![Mapa da Rota 128 com e sem o ramal](128atlas-2x.png)

O recife na borda leste da rota marca o limite de Surf.

![Rota 128 olhando para Ever Grande](128.png)

A costa oeste de Ever Grande também tem um limite visível. A cidade mantém os acessos marítimos pelo sul e pelo leste.

![Ever Grande olhando para a Rota 128](ever.png)

## 2 · Passagem da Rota 90

A faixa de flores da segunda foto era um recife desenhado com o conjunto gráfico errado. As seis linhas de passagem continuam livres.

![Travessia a partir de oeste, na posição da foto](oeste.png)

O retorno pelo leste mostra a mesma borda contínua.

![Entrada pela Rota 90](leste.png)

No alto da passagem, as casas sem bloco agora mostram mar.

![Limite superior ao entrar pelo leste](norte-leste.png)

## 3 · Abaixo de Mirage Island

A rota superior continua no mapa desde Pacifidlog, passando pelo Sky Pillar. O desvio inferior da Rota 42 saiu do Atlas nas duas escalas.

![Mapa da 131 antes e depois](131atlas-2x.png)

Na posição da terceira foto, o recife fecha a passagem para o sul.

![Saída da Rota 131](131.png)

O jogador ainda pode surfar de uma ponta à outra pela água acima da borda.

![Margem sul da 130](130.png)

Na extremidade leste do desvio, a curva da 91 continua levando à caverna.

![Curva na Rota 91](91.png)

Os dois nadadores do antigo trecho estão no caminho superior. Cada um mantém o próprio script de batalha.

![Nadador transferido para a 131](nadador131.png)

![Nadadora transferida para a 130](nadador130.png)

## Verificação

- Porymap 6.3.1 com salvamento real e comparação de 11.741 arquivos do projeto. A triagem dos seis recortes de J44, J9, J319, J263, J1570 e J1573 terminou sem alertas.
- mGBA em cada edição com 76 movimentos ou tentativas na ROM final. A Rota 90 foi percorrida em ambos os sentidos, nas seis faixas de cada ligação. O roteiro compara a entrada anterior com o limite novo e faz a ida e a volta no acesso sul a Ever Grande e na curva para a caverna.
- Oito saves do menu do #355 por edição foram carregados com Continue. Em todos eles foi possível se mover com Surf. Os testes usam posicionamento inicial por memória e repelente. O acesso entre destinos distantes foi conferido pelas conexões e colisões. O roteiro não repete a campanha nem as batalhas dos nadadores.
