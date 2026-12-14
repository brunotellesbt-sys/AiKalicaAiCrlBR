# Lavaridge e revisão dos oito ginásios extras

As posições e contagens abaixo são históricas. Para os ginásios atuais da Gen 1–4, consulte [plantas e provas a partir do #245](../../plantas-235/README.md).

Provas no mGBA 0.10.5 com as candidatas Gen 1–4 [Normal `5cf11160` e Hard `b8483ae7`](../../../../../mods/hoenn/gen1-4-lavaridge/manifest.json). Cada JSON identifica a ROM. As plantas foram geradas a partir dos blocos e objetos de cada edição e dos percursos registrados. [Planta na Normal](Normal/plantas.png) · [Planta na Hard](Hard/plantas.png)

## Lavaridge

O personagem saiu da rua em (5, 16), atravessou oito poços pelos controles e abordou Flannery em (13, 10). As subidas podem deixar o personagem uma casa à direita do poço. Os registros distinguem o ponto acionado e o de chegada. Depois da vitória, o personagem saltou o desnível, saiu pela porta e concluiu a conversa com May. O teste salvou e reabriu o jogo em (3, 3) no subsolo, na frente da líder e na rua. Na última retomada, conferiu a vitória, a insígnia, o registro de entrega e uma unidade da TM na bolsa.

| Edição | Percurso | Capturas | Compatibilidade com o #191 |
| --- | --- | --- | --- |
| Normal | [Oito poços e três retomadas](Normal/lavaridge/percurso.json) | [Entrada](Normal/lavaridge/entrada.png) · [Subsolo](Normal/lavaridge/subsolo.png) · [Arena](Normal/lavaridge/flannery.png) · [May](Normal/lavaridge/saida.png) · [Rua](Normal/lavaridge/volta.png) | [Dois andares](Normal/lavaridge/comparacao.json) |
| Hard | [Oito poços e três retomadas](Hard/lavaridge/percurso.json) | [Entrada](Hard/lavaridge/entrada.png) · [Subsolo](Hard/lavaridge/subsolo.png) · [Arena](Hard/lavaridge/flannery.png) · [May](Hard/lavaridge/saida.png) · [Rua](Hard/lavaridge/volta.png) | [Dois andares](Hard/lavaridge/comparacao.json) |

As baterias da prova de compatibilidade foram gravadas no #191 em cada andar. Depois de abrir cada uma na candidata, o teste conferiu posição e objetos visíveis, caminhou uma casa em cada sentido, salvou e reabriu. [Comparação dos ambientes e das seis fases do vapor](../../../../../docs/design/ia4-lavaridge-gen1-4.md)

## Oito ginásios extras

A bateria antiga de 24 insígnias ainda precisava dos duelos do terceiro rival para permitir novas vitórias nos ginásios. O emulador venceu os treinadores 1304 a 1307, gravou a bateria e conferiu o registro `0x6D4F` após Continue. Cada ginásio usou uma cópia independente dessa partida.

| Líder | Passos até a arena | Retomada no caminho | Normal | Hard |
| --- | ---: | --- | --- | --- |
| Morty | 82 | 25, 23 | [Prova](Normal/morty.json) · [Tela](Normal/morty.png) | [Prova](Hard/morty.json) · [Tela](Hard/morty.png) |
| Whitney | 121 | 35, 12 | [Prova](Normal/whitney.json) · [Tela](Normal/whitney.png) | [Prova](Hard/whitney.json) · [Tela](Hard/whitney.png) |
| Steven | 102 | 19, 28 | [Prova](Normal/steven.json) · [Tela](Normal/steven.png) | [Prova](Hard/steven.json) · [Tela](Hard/steven.png) |
| Bugsy | 104 | 25, 30 | [Prova](Normal/bugsy.json) · [Tela](Normal/bugsy.png) | [Prova](Hard/bugsy.json) · [Tela](Hard/bugsy.png) |
| Candice | 144 | 37, 23 | [Prova](Normal/candice.json) · [Tela](Normal/candice.png) | [Prova](Hard/candice.json) · [Tela](Hard/candice.png) |
| Clair | 84 | 33, 23 | [Prova](Normal/clair.json) · [Tela](Normal/clair.png) | [Prova](Hard/clair.json) · [Tela](Hard/clair.png) |
| Karen | 180 | 43, 40 | [Prova](Normal/karen.json) · [Tela](Normal/karen.png) | [Prova](Hard/karen.json) · [Tela](Hard/karen.png) |
| Oak | 124 | 17, 20 | [Prova](Normal/oak.json) · [Tela](Normal/oak.png) | [Prova](Hard/oak.json) · [Tela](Hard/oak.png) |

Por edição, os 32 treinadores abordaram o jogador a três casas durante o percurso. Os oito líderes foram vencidos. As flags de insígnia e TM continuaram ativas após sair, salvar e reabrir o jogo. Em testes separados, os 32 treinadores deixaram o jogador parado 150 quadros ao lado do campo de visão e o desafiaram na sexta casa. As seis casas de cada linha estão livres, a sétima está bloqueada e nenhuma linha cruza outra ou a entrada. A planta usa verde para o alcance, azul para o caminho, laranja para a abordagem e violeta para o líder.

O estojo abriu as três páginas de 8/8/8 no save de 24 insígnias. R e L completaram a volta nos dois sentidos. [Normal](Normal/estojo/resultado.json) · [Hard](Hard/estojo/resultado.json)

## Bilhetes e Birth Island

O save do #191 com autorização prévia e sem Eon Ticket recuperou uma unidade em Oldale. O teste também repetiu a entrega com bolsa cheia, os saves antigos de Rusturf, a viagem de Lilycove, o enigma e a proteção contra captura dupla nas ilhas de Hoenn e Kanto. [Normal](Normal/bilhetes/resultado.json) · [Hard](Hard/bilhetes/resultado.json) · [Condições e limites dos testes de Deoxys](../../deoxys/README.md)

## Como repetir

Use Python 3.11 ou superior com Pillow, fonte DejaVu Sans, GCC e libmgba-dev. Siga o [montador](../../../../../mods/hoenn/gen1-4-lavaridge/README.md) para obter as candidatas. O teste de Deoxys também usa a campanha #188 em `/tmp/campanha-v11`.

```bash
set -e
gcc -O2 -shared -fPIC tools/rom_hacks/mgba_bridge.c -lmgba -o /tmp/bridge.so
ia4=Aqui/provas-gen1-4/ia4
for e in Normal Hard; do
    nome=Pokemon-Journey-Gen1-4-$e.gba
    rom=/tmp/lavaridge/$nome
    out=/tmp/provas-lavaridge/$e
    args=("$e" "$rom" /tmp/bridge.so "$out")
    python "$ia4/ginasios/revisao.py" "${args[@]}"
    python "$ia4/ginasios/flannery.py" "${args[@]}"
    python "$ia4/ginasios/contraste.py" "${args[@]}" "/tmp/birth-island/$nome"
    python "$ia4/ginasios/planta.py" "$rom" "$out" "$out/plantas.png" --lavaridge
    python "$ia4/estojo/validar.py" "$e" "$rom" /tmp/bridge.so "$out/estojo" --lavaridge
    python "$ia4/deoxys/verificar.py" "$e" "/tmp/campanha-v11/$nome" "$rom" /tmp/bridge.so "$out/bilhetes" --lavaridge
done
```

O emulador roda sem limite de velocidade. As cópias de teste recebem texto rápido, preparação de revanches, atributos de combate elevados e posicionamento antes de cada trecho. A prova de Lavaridge retira a TM anterior da cópia antes da visita. Dentro de cada percurso principal, o jogador usa os controles da entrada à saída. As fotos dos mapas e as provas isoladas de alcance usam posicionamento direto. Os resultados cobrem navegação, batalhas, recompensas e persistência. O equilíbrio das equipes e uma campanha contínua desde o início ficam fora deste ensaio.
