# A escada de saída dos santuários · 13/12/2026

Depois da correção das praias do #213, a IA 4 seguiu pela porta da Moon-Dream Cave. A saída do vestíbulo em (14, 19) funcionava, mas uma faixa de piso continuava para fora do mapa. A câmera permitia ver esse chão logo abaixo das pedras que impediam a passagem. Nas outras extremidades ocorria o mesmo efeito. O teste de porta recíproca passava porque o destino estava correto.

![Saídas da Moon-Dream e da Stormbird, antes e depois](../../Aqui/provas-gen1-4/ia4/vestibulos/escadas.png)

A nova borda usa a textura de rocha do próprio jogo, com a parede interna mais clara que o exterior. A escada ocupa as mesmas duas casas. A cor dos degraus acompanha a iluminação da sala, azul na Moon-Dream e dourada nas demais. O personagem sai pela direita quando está ao lado dela, em (13, 19). Uma experiência com piso de outra cor junto à escada foi descartada porque parecia um quadrado solto.

![Laterais nas posições de câmera antigas e novas](../../Aqui/provas-gen1-4/ia4/vestibulos/laterais.png)

## Limites da intervenção

| Área | Mapas do grupo 83 | Conferência |
| --- | --- | --- |
| Entradas das ilhas | 0 a 8 | Saída para a praia, reentrada e passagem para as salas internas |
| Acesso submerso | 9, 11, 13, 15, 17 | Saída para o mapa de acesso, reentrada e passagem para as salas internas |
| Salas do grupo 97 | 0 a 40 | Entrada e retorno sem alterar espécies, eventos ou portas |

Cada um dos 14 vestíbulos mede 22 × 22. O teste preserva colisão, elevação e atributos, confere as telas completas e percorre as 41 escadas internas em cada edição. O ensaio de navegação começa junto à escada do vestíbulo. As cinco aproximações desde a superfície ficam fora dele. Os 15 destinos associados a espécies posteriores à Gen 4 contam como passagens físicas. O roteiro de captura é específico de Cresselia, Darkrai e Shaymin.

Os blocos foram reunidos em dois bancos locais de 27 e 29 definições dentro de `0x4EE480–0x4EEFFF`. A arte vem dos bancos já carregados. Os mapas que compartilham o banco original permanecem intactos. A faixa de cor usada para a sombra aparecia em dois elementos transparentes das escadas internas. Os testes conferem esses caracteres na memória gráfica e os pixels das salas. O verificador recompõe a imagem inteira do #213 ao desfazer apenas a lista de retomada, os bancos locais, os dois ponteiros e a grade de cada vestíbulo.

## Continue

O teste abre em 83.0, posição (13, 19), uma bateria do #213. Com os índices antigos, 150 casas reaparecem erradas. A lista de retomada agora contém as outras 13 salas estáticas. A Moon-Dream já era atendida pela rotina anterior. As 18 ilhas do #213 e o desvio para a rotina de interiores ficam preservados. O controle abaixo usa duas vezes a mesma bateria.

![Sem a correção de Continue à esquerda e com ela à direita](../../Aqui/provas-gen1-4/ia4/vestibulos/retomada.png)

## Integração

Os [patches cumulativos](../../mods/hoenn/gen1-4-vestibulos/README.md) usam a entrada do #210. Eles mantêm a posição da Moon-Dream Cave. O [ensaio separado](../../Aqui/provas-gen1-4/ia4/vestibulos/README.md) com a proposta de Lavender produziu `5957ca9b` na Normal e `f4de97cf` na Hard. A IA 3 precisa registrar a costa e a IA 5 conferir a AREA final.

Para a IA 1, o teste de composição sobre as mudanças do tutor e de Pallet conferiu também o resultado combinado de #212, #213 e #214 no commit `8a5fcbef`. As duas ordens de aplicação pelo código produziram `7bba130e` e `301d165a` com os vestíbulos. Essa comparação cobre os bytes dos arquivos. Os percursos no mGBA usam os hashes completos da tabela de patches. A publicação permanece com a IA 1.
