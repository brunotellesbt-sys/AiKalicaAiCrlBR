# IA 5 · Todos os locais de Finneon e Lumineon na Pokédex

**Na tela AREA, use cima e baixo para trocar de página.** Aperte **A** para ampliar. Com o zoom ligado, cima e baixo percorrem os marcadores individualmente, inclusive na passagem entre duas páginas. **B** fecha a tela.

**[Campanha do #248](../habitats-234/COSTA-248.md).** Finneon e Lumineon têm 131 registros cada na Normal e na Hard. O ponto 129 é Water Path e o 131 é a praia de Moon-Dream em (99,35). Os três últimos aparecem juntos na quinta página. O censo soma 977 registros por edição. Os números abaixo preservam o ensaio anterior à praia.

Na Gen 1–4 Normal e Hard do #200, a Pokédex reconhecia 130 registros para cada uma dessas espécies, mas só desenhava os primeiros 32. O zoom voltava ao início após o último ponto dessa lista. A candidata aproveita os mesmos 32 marcadores para mostrar cinco páginas por espécie. A página final tem dois pontos.

| Quarta página de Finneon | Registro 99 de Lumineon com zoom |
| --- | --- |
| ![Finneon na página 4 de 5](campanha-456-pagina-4.png) | ![Lumineon com a região de Sea465 ampliada](campanha-457-zoom-99.png) |

## Resultado nas duas edições

| O que foi conferido | Campanha do #200 | Candidata da IA 5 |
| --- | ---: | ---: |
| Registros consultáveis de Finneon | 32 | 130 |
| Registros consultáveis de Lumineon | 32 | 130 |
| Registros consultáveis no total | 779 | 975 |
| Marcadores de Wailmer e Wailord por espécie | 29 | 29 |
| Marcadores de Phione | 0 | 0 |

São **196 registros que voltam a aparecer por edição**. Um registro associa uma espécie a um mapa e a uma posição. Os 130 registros de cada peixe correspondem a 128 posições distintas no Atlas. Mapas diferentes podem compartilhar uma coordenada. A tabela de encontros, os níveis, as chances de captura e os mapas permanecem iguais.

### Como reproduzir

1. Abra a ficha de Finneon ou Lumineon na Pokédex e selecione AREA. Na candidata, a primeira página indica 1/5. Aperte cima para ir direto à última e baixo para voltar à primeira.
2. Aperte baixo três vezes e depois A. Mais dois toques para baixo chegam ao terceiro ponto da quarta página, o registro 99 em Sea465.
3. Para conferir a sobreposição, vá ao último ponto da primeira página com zoom. Antes, a borda laranja do ponto vizinho cobria o centro da seleção em (203, 86). Agora o ponto selecionado aparece na frente dos vizinhos.

### O que o mGBA verificou

- Li a contagem da rotina nativa para as 493 espécies na base e na candidata. O resultado coincidiu com os registros elegíveis em ambas. Há 490 espécies com uma página, duas com cinco páginas e Phione com a pista de reprodução.
- Abri a tela pelo menu para 18 espécies por edição. Para Finneon e Lumineon, conferi a ordem dos marcadores, as cinco páginas nos dois sentidos, 130 passos de zoom em cada sentido e o centro amarelo de cada seleção na ida. O ensaio inclui a passagem do último ponto para o primeiro e o retorno.
- Comparei os gráficos do texto dos 16 controles com os da campanha antes da alteração. Chikorita, Bayleef, Meganium, Masquerain, Swablu e Altaria conservaram as pistas de habitat. Phione manteve a orientação para obter o ovo. Wailmer e Wailord conservaram a correção de Lavender. Os controles também incluem Jirachi, Heatran, Deoxys, Cresselia, Darkrai, Manaphy e Shaymin.

Usei cópias dos [saves de 24 insígnias da IA 2](../../provas-ia2-gen1-4/24-insignias/). O teste registra a espécie como vista em memória para abrir sua ficha. A contagem das 493 espécies é uma leitura da rotina do jogo. O ensaio de tela cobre as 18 espécies listadas, sem capturas nem mudanças nas partidas originais.

## Integração da costa

O [#194 da IA 3](../../provas-gen1-4/ia3/pilotos/README.md) resolveu a paginação na v12 privada, com outro conjunto de mapas e de pistas. A campanha do #200 continua na geometria 11. O BPS desta entrega **conserva Sea465 em (176, 99)**. Ao integrar a costa nova, o registro 99 de cada peixe deve passar para (178, 99).

Em uma simulação separada, o teste comparou as tabelas v11 e v12 da IA 3 e transferiu apenas as duas mudanças de coordenada para uma cópia temporária da candidata. Conferiu novamente as cinco páginas e o zoom dos dois peixes nas duas edições. Essa simulação testa a leitura do novo ponto. A navegação com Surf e a migração de saves precisam da integração do terreno. A troca das entradas de Moon-Dream Cave e Gratitude Grotto também continua pendente.

## Provas

[Normal](Normal.json) · [Hard](Hard.json) · [Capturas do mGBA](imagens.zip)

Cada edição tem seu próprio relatório com os hashes da ROM e da partida. As 52 capturas de cada execução coincidiram entre as duas edições. O arquivo guarda uma cópia de cada uma das 40 imagens distintas. Os relatórios identificam os quadros repetidos pelo mesmo SHA-256.

Na raiz, rode `python3 Aqui/ia5-camaras-e-treino/area/conferir.py` para conferir os arquivos sem emulador. [Teste completo](verificar.py) · [BPS, código e reprodução](../../../mods/hoenn/gen1-4-area-paginas/README.md)
