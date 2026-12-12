# Moon-Dream Cave e Gratitude Grotto · Gen 1–4

O crescente no chão do vestíbulo identifica os dois caminhos. O lado claro sobe para a sala azul de Cresselia. O lado escuro leva à descida de Darkrai. Na Gratitude Grotto, os primeiros canteiros aparecem junto à entrada. O jardim segue a encosta até a lagoa onde fica Shaymin.

| Interior | Mapa inteiro na Normal | Mapa inteiro na Hard |
| --- | --- | --- |
| Vestíbulo | [Normal](Normal/JourneySanctuaryEclipse-mapa.png) | [Hard](Hard/JourneySanctuaryEclipse-mapa.png) |
| Cresselia | [Normal](Normal/JourneyLegendRoom0488-mapa.png) | [Hard](Hard/JourneyLegendRoom0488-mapa.png) |
| Darkrai | [Normal](Normal/JourneyLegendRoom0491-mapa.png) | [Hard](Hard/JourneyLegendRoom0491-mapa.png) |
| Shaymin | [Normal](Normal/JourneyLegendRoom0492-mapa.png) | [Hard](Hard/JourneyLegendRoom0492-mapa.png) |

Os panoramas combinam imagens do mGBA. Cada trecho usa uma segunda posição da câmera para mostrar o chão sob o personagem. As imagens de encontro e de AREA são quadros individuais. O teste de terreno comparou a altura, a colisão e os atributos de cada um dos 2.352 blocos com a campanha do #183 nas duas edições. Também comparou todas as portas desses quatro mapas. [Panoramas](../panoramas.py) · [Verificador](../interiores_teste.py)

## Acesso e captura

O teste de bloqueio usou o save de sete insígnias de Hoenn e oito de Kanto diante de cada espécie. Os três encontros exibiram a mensagem de bloqueio. No save de 24 insígnias o personagem partiu de uma casa em frente à porta externa, entrou pelos controles e caminhou até a espécie. Cada batalha recebeu uma Master Ball na cópia de teste. Cada captura foi seguida de SAVE, reinício, Continue, conferência da flag, ausência da espécie e saída.

- Cresselia e Darkrai foram capturados nas duas ordens. O jogador voltou ao vestíbulo depois da primeira captura e seguiu a pé para a segunda sala. As duas partidas terminaram na saída exterior em (20, 18). O marcador dos dois encontros na AREA ficou em (182, 72). [Cresselia](Normal/488-area.png) · [Darkrai](Hard/491-area.png)
- Shaymin voltou para Cerulean Cave 1F em (5, 6). A AREA indicou (68, 14). [Encontro](Hard/492-encontro.png) · [Pokédex](Normal/492-area.png)

As três baterias por edição com capturas anteriores do #161 abriram na posição original. O teste conferiu o mapa carregado, salvou outra vez, reiniciou, comparou o mapa pela segunda vez e saiu pelas portas. [Baterias originais](../antes-de-lavender/README.md) · [Normal](Normal/resultado.json) · [Hard](Hard/resultado.json)

## Correção do Continue

Um save dentro de uma sala guarda uma cópia dos blocos visíveis. A troca de banco mudou a numeração dos blocos. Na campanha do #183, abrir saves do #161 deixava trechos pretos na sala de Jirachi e partes da parede ausentes na de Heatran. O teste do #177 confirmava a saída, mas não comparava a grade ativa após Continue. Na primeira montagem do jardim o mesmo problema impedia andar para cima a partir de (11, 27). A antiga névoa também reaparecia.

| Save do #161 aberto no mGBA | Blocos diferentes na campanha #183 por edição | Após a correção por edição |
| --- | ---: | ---: |
| Jirachi | [157 de 728](Normal/JourneyLegendRoom0385-183.png) | [0 de 728](Normal/JourneyLegendRoom0385-atual.png) |
| Heatran | [156 de 567](Hard/JourneyLegendRoom0485-183.png) | [0 de 567](Hard/JourneyLegendRoom0485-atual.png) |
| Vestíbulo | [0 de 484 na planta anterior](Normal/JourneySanctuaryEclipse-183.png) | [0 de 484 na nova planta](Normal/JourneySanctuaryEclipse-atual.png) |

O carregamento agora reconstrói a visão local nas quatro salas com blocos renumerados. O jardim também descarta a névoa antiga. A comparação lê a grade ativa do mGBA em cada coordenada após dois Continues. A sala de Shaymin passou nas 810 casas nas duas edições. As saídas das duas câmaras do #177 levaram a Victory Road e Fiery Path com a captura registrada. [Teste de regressão](../cache_teste.py) · [Normal](Normal/cache.json) · [Hard](Hard/cache.json)

## Integração

O lote cobre os interiores nas portas atuais. A curva e o desembarque ao norte de Lavender Port seguem com a IA 3. Com a coordenada de chegada, a IA 4 pode ligar o vestíbulo à praia, levar a Gratitude Grotto à antiga entrada da Moon-Dream Cave e encerrar a passagem de Cerulean Cave. A revisão dos marcadores de destino é conjunta com a IA 5. A integração da migração costeira do #180 e a publicação no player ficam com a IA 1. [Plano](../../../../PLANO-SEIS-IAS-GEN1-4.md) · [Patches e reprodução](../../../../../mods/hoenn/gen1-4-fiery-victory/interiores.md)
