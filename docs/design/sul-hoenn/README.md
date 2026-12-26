# Surf no sul de Hoenn

[Mapa atualizado](../../../mods/hoenn/gen1-4-sul-hoenn/atlas.png) · [Montagem e reprodução](../../../mods/hoenn/gen1-4-sul-hoenn/README.md) · [Originais Normal](../../../mods/hoenn/gen1-4-sul-hoenn/provas/Normal.zip) · [Originais Hard](../../../mods/hoenn/gen1-4-sul-hoenn/provas/Hard.zip)

## As duas marcas brancas

À esquerda está a [versão anterior do PR #356](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/blob/d1b4f2617cc5ab50857b3fd4bb625eb5da97bde3/mods/hoenn/gen1-4-sul-hoenn/provas/Normal.zip?raw=true). À direita está a Normal `3b04876d`. Em cima, a linha agora chega à costa de Sootopolis. Embaixo, passa logo abaixo de Mirage Island e encontra a Rota 91. A diferença no Atlas se limita a cinco pontos em 1× e aos mesmos pontos ampliados em 2×.

![Antes e depois das duas ligações de Surf](marcas.png)

A leste de Sootopolis, siga para o sul pela Rota 126. A passagem fica entre os recifes.

![Saída da 126 para a 89](126.png)

Vista da Rota 89 em direção à 126.

![Retorno da 89 para a 126](89.png)

Sob Mirage Island, desça pela 130 e vire à direita. Os recifes fecham a passagem para oeste.

![Trecho curto reaproveitado na curva da 91](curva.png)

A partir da 91, o caminho de volta fica à esquerda. Nesta imagem e na da 130, o lado esquerdo usa a versão anterior do PR.

![Reabertura da passagem oeste da 91](91.png)

![Passagem na margem sul da 130](130.png)

A troca dos gráficos de Hoenn e Kanto deixava memória ocupada. À esquerda, o jogo parou na sétima travessia do #355. À direita, a ROM atual após 30 travessias consecutivas com o mesmo save. A câmera também mantém os sete recifes no alto à esquerda.

![Erro de memória anterior e retorno estável à 91](travessias.png)

## Visão geral do PR

As demais comparações usam o #355 à esquerda e a versão atual à direita. A Hard é `c92da857`. Os arquivos de provas contêm as imagens sem ampliação, os comandos registrados, os hashes e os saves das duas edições.

O cursor fica na 131 para deixar visível a área entre a 128 e Ever Grande.

![Mapa do sul de Hoenn antes e depois](mapa.png)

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

Os dois nadadores do antigo trecho estão no caminho superior. Cada um mantém o próprio script de batalha.

![Nadador transferido para a 131](nadador131.png)

![Nadadora transferida para a 130](nadador130.png)

## Verificação

- O Porymap 6.3.1 salvou as grades e a conferência comparou 11.741 arquivos com as duas ROMs. A triagem das passagens em J42, J1503, J263, J1580 e J1570 terminou sem alertas.
- O mGBA registrou 194 movimentos ou tentativas por edição. O roteiro verifica a ida e a volta nas seis posições de cada divisa nova, percorre a curva inteira da 130 à 91 e volta, testa as seis faixas da 90 e confere o acesso sul a Ever Grande.
- Os 11 saves do menu do #355 por edição voltaram com Surf e permitiram movimento. O roteiro usa posicionamento inicial por memória, texto rápido e repelente. Para os destinos distantes, a verificação usa as conexões e colisões. A campanha e as batalhas dos nadadores ficaram fora do teste.
