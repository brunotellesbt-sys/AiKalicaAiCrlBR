# Deoxys · Testes em Birth Island

Na [campanha v11](../../../../mods/hoenn/gen1-4-campaign-v11/README.md), foi possível capturar Deoxys em Rusturf e de novo na versão de Kanto de Birth Island. O teste repete a sequência antes de abrir os mesmos saves com a [correção](../../../../mods/hoenn/gen1-4-birth-island/README.md). A primeira captura antiga passa a bloquear as duas versões do evento.

| Edição | Dados | Saves de teste | Centro Espacial | Ilha | Captura antiga |
| --- | --- | --- | --- | --- | --- |
| Normal | [Resultado](Normal/resultado.json) | [8 baterias](Normal/partidas.zip) | [Sinal](Normal/sinal.png) | [Desembarque](Normal/desembarque.png) | [Recusa](Normal/recusa.png) |
| Hard | [Resultado](Hard/resultado.json) | [8 baterias](Hard/partidas.zip) | [Sinal](Hard/sinal.png) | [Batalha](Hard/batalha.png) | [Recusa](Hard/recusa.png) |

## O que o teste confere

- Cada ZIP traz cinco saves do #188 e três da candidata. Os antigos cobrem a escada, a câmara antes e depois da captura, o triângulo com a captura de Rusturf e a duplicação. Os novos cobrem o bilhete e as capturas de Hoenn e Kanto em partidas separadas.
- A saída da câmara passa por Rusturf e chega a Verdanturf. A passagem por (31, 15) fica livre, inclusive com o piso antigo armazenado no save. O teste compara posição, acesso ao enigma, identidade e soma de verificação de cada Deoxys na equipe ou no PC.
- A mãe entrega o S.S. Ticket. O jogador entra no Centro Espacial, recusa o sinal, volta a falar com o cientista e recebe o AuroraTicket. O teste confere a entrega única, falta de espaço, recuperação da autorização, bloqueio por insígnias e os diálogos originais antes do fim da Galactic e durante a ação da Magma.
- O embarque em Lilycove usa os dois bilhetes obtidos por diálogo. A viagem cobre cais, triângulo, captura, SAVE, reinício, Continue, retorno de barco e saída do porto. A [AREA de Deoxys](Normal/386-area.png) marca (198, 107).
- Cada versão da ilha permite tentar de novo após fugir. Em Hoenn, o nocaute bloqueia a nova tentativa até a rotina pós-Liga. O teste da IA 5 em Oldale também confere que o Eon Ticket continua pendente quando a bolsa está cheia e que o AuroraTicket permanece após a nova tentativa.

## Como repetir

Gere as duas candidatas com o [montador](../../../../mods/hoenn/gen1-4-birth-island/README.md). Os testes usam Python com Pillow, GCC e a biblioteca de desenvolvimento do mGBA 0.10.5.

```sh
gcc -O2 -shared -fPIC tools/rom_hacks/mgba_bridge.c -lmgba -o /tmp/bridge.so
for e in Normal Hard; do
    nome=Pokemon-Journey-Gen1-4-$e.gba
    python Aqui/provas-gen1-4/ia4/deoxys/verificar.py "$e" \
        "/tmp/campanha-v11/$nome" "/tmp/birth-island/$nome" \
        /tmp/bridge.so "/tmp/provas-deoxys/$e"
done
```

As provas usam cópias dos saves da IA 2 com 23 e 24 insígnias. O teste posiciona o jogador no início dos trajetos locais e simula a viagem entre cidades. Em Kanto começa na ilha, sem testar um porto de origem. Prepara uma Master Ball para cada captura. Os controles isolados preparam o bolso cheio, a falta da autorização, os estados da história e a distribuição pendente de Oldale. No ensaio de fuga e nocaute, ajustam atributos temporários e executam a rotina pós-Liga diretamente. As conversas, os passos, a viagem de Lilycove, o enigma, a captura e o salvamento usam os comandos do jogo. As baterias e os identificadores individuais variam entre execuções.

[Mapas, imagens e mudanças de compatibilidade](../../../../docs/design/ia4-birth-island-gen1-4.md)
