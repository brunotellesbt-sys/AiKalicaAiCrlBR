# Lavaridge sob o vapor · Gen 1–4

A [inspeção dos 16 ginásios originais](../../Aqui/provas-gen1-4/ia4/ginasios/originais/README.md) encontrou uma borda difícil de distinguir na arena de Flannery. A textura clara do piso e o contorno da plataforma se confundiam quando passava a parte mais clara da névoa. O problema apareceu também na Normal e na Hard do #191.

## Antes e depois no mGBA

| Ponto | Publicação #191 | Candidata da IA 4 |
| --- | --- | --- |
| Térreo 4.1 | ![Térreo antigo](../../Aqui/provas-gen1-4/ia4/ginasios/revisao/Normal/lavaridge/antes-1.png) | ![Térreo atual](../../Aqui/provas-gen1-4/ia4/ginasios/revisao/Normal/lavaridge/depois-1.png) |
| Subsolo 4.2 | ![Subsolo antigo](../../Aqui/provas-gen1-4/ia4/ginasios/revisao/Normal/lavaridge/antes-2.png) | ![Subsolo atual](../../Aqui/provas-gen1-4/ia4/ginasios/revisao/Normal/lavaridge/depois-2.png) |

As imagens inteiras reúnem câmeras do emulador. Uma segunda vista fornece a parte do piso coberta pelo jogador. A animação da névoa pode variar entre recortes. [Térreo e subsolo na Hard](../../Aqui/provas-gen1-4/ia4/ginasios/revisao/Hard/lavaridge/)

O teste de contraste usa telas completas com o jogador em (13, 10). A cada 45 quadros, mede a distância euclidiana entre as cores RGB médias da borda frontal e do piso na linha seguinte. A faixa de 18 pixels, de x=87 a x=104 em y=87 e y=88, fica à esquerda dos personagens. A diferença cresceu em todas as seis amostras nas duas edições. A média passou de 33,56 para 58,26. A medida descreve a separação local das cores nessa faixa. A visibilidade do restante do piso foi avaliada pelas imagens.

[Seis telas anteriores](../../Aqui/provas-gen1-4/ia4/ginasios/revisao/Normal/lavaridge/antes-vapor.png) · [Seis telas atuais](../../Aqui/provas-gen1-4/ia4/ginasios/revisao/Normal/lavaridge/depois-vapor.png) · [Valores na Normal](../../Aqui/provas-gen1-4/ia4/ginasios/revisao/Normal/lavaridge/comparacao.json) · [Valores na Hard](../../Aqui/provas-gen1-4/ia4/ginasios/revisao/Hard/lavaridge/comparacao.json)

## Limites da edição

A diferença em relação à campanha publicada pelo #193 se restringe a **91 bytes** por ROM. O banco secundário em `0x10B8B88` tem duas referências, uma de cada andar. A checagem confirmou a exclusividade das tabelas e a presença dos dez blocos da plataforma somente no retângulo de x=11 a 15 e y=9 a 10 do térreo.

- 51 bytes de cor mudaram nas paletas 6, 7 e 8. O piso cinza deixa a arena vermelha e os aros dos poços mais visíveis. O subsolo usa um tom mais escuro nas paredes.
- 40 bytes de atributos passaram a selecionar a paleta 8 na camada superior da plataforma. A checagem compara as posições exatas desses bytes e preserva o índice e a orientação dos desenhos.
- Continuam iguais os blocos dos dois mapas, a colisão, os eventos, as equipes, o clima 6, o banco primário compartilhado e o formato do save. O percurso completo, as recompensas, os saves do #191 e a nova conferência dos ginásios extras estão nas [provas da IA 4](../../Aqui/provas-gen1-4/ia4/ginasios/revisao/README.md).

[Montador, patches e hashes](../../mods/hoenn/gen1-4-lavaridge/README.md)
