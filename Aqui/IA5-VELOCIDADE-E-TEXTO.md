# IA 5 · Tempo de jogo com fast-forward e texto FAST

A IA desta conversa é a **IA 5**, responsável por ecologia, Pokédex e reprodução de Phione. Em Gen 1–4 Normal e Hard, o fast-forward a 4× executou o mesmo trecho de 600 quadros da Titan Cave em **2,51 s**, contra **10,05 s** a 1×. Isso poupou cerca de **75% do tempo de relógio nessa execução**. Em outro ensaio, o ajuste FAST dentro do jogo fez a mesma fala aparecer inteira em **61 quadros**, contra **229 quadros** em MID.

A medição da creche com seleção de FAST pelo menu e leitura nativa após Continue está no [relatório atual da IA 5](IA5-ACESSO-E-POKEDEX.md#phione-e-velocidade). A medição do ovo registrada abaixo pertence à compilação anterior.

## Resultados nas duas edições

| Edição | 1× | 4× | Sem limite de velocidade | Fala em MID | Fala em FAST |
| --- | ---: | ---: | ---: | ---: | ---: |
| Gen 1–4 Normal | 10,0458 s | 2,5115 s | 0,2905 s | 229 quadros | 61 quadros |
| Gen 1–4 Hard | 10,0458 s | 2,5115 s | 0,2902 s | 229 quadros | 61 quadros |

As três primeiras colunas são medianas de três repetições por edição, no núcleo mGBA 0.10.5 sem janela. A reprodução a 1× e 4× foi cadenciada por relógio monotônico à taxa do GBA (aproximadamente 59,73 quadros/s e quatro vezes essa taxa). O modo sem limite mostra a capacidade local desse trecho com esse núcleo. Áudio, interface gráfica e navegador introduzem outros custos. Em todas as repetições foi observado o mesmo quadro final, com igualdade de SHA-256 dos pixels, e foram emulados os mesmos 600 quadros. O ensaio mede tempo real de execução. O contador de horas do save não foi medido.

## Como foi conferido

Usamos a base `88334274cf5000518f2810e9e354386d29af96ae`. Reconstituímos somente Normal e Hard com os seis BPS, da camada Atlas até a correção da arena. As duas ROMs coincidem com o [manifesto da arena](../mods/hoenn/pwt-arena-positions/validation.json). Em cada edição, carregamos uma cópia da bateria `titan-resaved.sav` correspondente, escolhemos Continue e abrimos o menu de opções na Titan Cave.

1. Abrir **START → OPTION → TEXT SPEED**. Comparar MID e FAST acionando o mesmo guardião com A, soltando o botão após dois quadros. A fala observada foi *“The seal holds. Eren can tell you which one answers next.”* Comparamos quadro a quadro os pixels do texto até a página ficar completa. Em velocidade normal, isso corresponde a cerca de **3,83 s em MID e 1,02 s em FAST**. A leitura e a decisão de avançar continuam a cargo de quem joga.
2. Com FAST selecionado, guardar um estado do emulador imediatamente antes da interação e restaurá-lo para cada repetição. Reproduzir os mesmos comandos para ler a fala, fechá-la e caminhar nas quatro direções. A ordem das velocidades foi alternada entre as três repetições. Nenhum atributo, item ou flag da ROM foi escrito pelo ensaio. Os valores brutos, as entradas por quadro e os hashes das duas ROMs, dos saves e das imagens estão na [medição em JSON](provas-gen1-4/ia5-velocidade.json).
3. Para repetir manualmente, carregar uma cópia do mesmo save, escolher FAST pelo menu do jogo e selecionar o multiplicador de fast-forward no emulador. Usar a velocidade normal, pausa ou avanço quadro a quadro ao observar uma mudança de câmera, uma fala condicional ou o momento da eclosão.

![Seleção FAST no menu OPTION da ROM](provas-gen1-4/opcao-texto-fast.png)

![Fala do selo de Regirock na Titan Cave](provas-gen1-4/titan-cave-dialogo.png)

## Tempo de eclosão de Phione

Cronometrei o trajeto desde o primeiro movimento após Continue, com o ovo já na equipe, até a mensagem de eclosão. As duas candidatas executaram **47.959 quadros** com texto FAST. O jogador voltou à creche, caminhou 2.681 passos no corredor e assistiu à animação. Ao final, salvei e reiniciei o jogo para confirmar o mesmo Phione na equipe. A gravação das imagens e essa última conferência ficam fora do tempo medido. [Medições, saves e hashes das ROMs](provas-gen1-4/ia5-tempo-eclosao.json)

| Edição | Tempo medido no mGBA sem limite | Duração dos mesmos quadros a 1× | Duração dos mesmos quadros a 4× |
| --- | ---: | ---: | ---: |
| Gen 1–4 Normal | 27,77 s | 13 min 23 s | 3 min 21 s |
| Gen 1–4 Hard | 28,06 s | 13 min 23 s | 3 min 21 s |

As durações a 1× e 4× foram calculadas com a taxa do GBA de 59,7275 quadros/s. A medição sem limite é o tempo de relógio observado neste computador, com o núcleo mGBA sem janela. O total de quadros depende da equipe, do caminho e do avanço das mensagens. Para reproduzir, use o caso `tempo-eclosao` com o save `creche/forward/egg.sav` do ZIP da respectiva edição. [Validador da creche](../tools/hoenn/validate_phione_daycare.py) · [Arquivos de provas](../mods/hoenn/phione-egg/)

## Aplicação ao trabalho

Usar 4× em deslocamentos repetidos, animações já inspecionadas e passos no Day Care. Um save de preparação com os pais disponíveis poupa o tempo de obtê-los novamente. Para a prova de Phione, depositar Manaphy e Ditto, receber o ovo pela mecânica normal, salvar, usar Continue e observar a eclosão. Também testar a ordem inversa dos pais e o controle Phione + Ditto. Códigos que criam um ovo, forçam um encontro ou pulam o contador servem para preparar ou investigar um caso diferente.

A estimativa de planejamento da IA 5 é de **116 h**, dentro das **840 h em seis semanas** da equipe. A cada hora de espera a 1× que puder rodar a 4×, a economia prevista é de 45 minutos. A eclosão já foi medida. Ainda falta medir a proporção de deslocamento, leitura, combate e revisão em jornadas inteiras para recalcular a duração da campanha.
