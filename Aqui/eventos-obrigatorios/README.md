# B2 · Verificação do bloqueio dos ginásios

[Normal](Normal.zip) · [Hard](Hard.zip) · [Galeria](../../docs/design/eventos-obrigatorios/README.md) · [Montagem e regras](../../mods/hoenn/gen1-4-eventos-obrigatorios/README.md)

O [ensaio dirigido](../../mods/hoenn/gen1-4-eventos-obrigatorios/provar.py) usou o núcleo mGBA acelerado, texto rápido e cópias da bateria de Lilycove. O ensaio prepara posição, insígnias, missões e vitórias anteriores na memória de teste. A conversa, a passagem pela porta, SAVE, Continue e a primeira batalha do rival usam os controles. Os ZIPs contêm os originais, duas baterias de teste e controle.json com os dois hashes e os estados observados.

- **Uma insígnia extra.** A partida salva diante de Lavender no #348 abriu com o guia visível. Ele indicou Eren na Rota 4. Com a vitória preparada e o mesmo total, a porta abriu para 87.0.
- **Seis insígnias extras.** A porta de Dewford e a escada do Oak indicaram Circuit Town. Mesmo após SAVE e Continue, o rival estava ao lado da casa do Bill. A vitória contra o treinador 1304 mudou o registro de 0x6D40 para 0x6D41 nas duas edições. O rival saiu de cena. O guia de Dewford passou a indicar Mauville e, com a primeira vitória da loja preparada, Cerulean. A porta ficou livre quando as duas vitórias constavam na bateria.
- **10, 14 e 17.** Presença do rival confirmada em Fallarbor, Rune Isle e Lavender Town, respectivamente.
- **22.** Na mesma porta já vencida de Dewford, os estados preparados mostraram a patrulha da Diglett’s Cave, o navio e Porygon. O guia desapareceu ao registrar o fim da oração.

A [checagem estrutural](../../tools/hoenn/test_gen1_4_eventos_obrigatorios.py) confere as 24 portas e seus guias, os oito locais antigos e novos do circuito, a ida e volta dos BPS e a ligação das provas aos hashes. Cada edição tem 2.127 mapas, 1.751 layouts e 10.672 eventos. O Porymap conferiu 11.741 arquivos.

O ensaio cobre pontos específicos. Não foi jogada uma campanha inteira em cada ordem de regiões. Os outros três duelos do circuito, os reencontros e o encerramento tiveram verificação parcial por posição, script ou estado preparado. Para repetir, passar ao script a biblioteca da ponte do mGBA, a pasta base do #348, a pasta das ROMs novas, uma pasta de saída e Normal ou Hard.
