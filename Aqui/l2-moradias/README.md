# L2 · Fachadas, caminhos e revanches

[Divisão de trabalho](../../AVISO-MORADIAS-L1-L2.txt) · [L1 e endereços](../../mods/hoenn/gen1-4-moradias/README.md) · [Antes e depois](../../docs/design/passagens-l2/README.md) · [Provas Normal](Normal.zip) · [Provas Hard](Hard.zip)

## O que foi encontrado

As [25 localidades](FACHADAS.md) fora das nove grades da L1 têm 63 entradas residenciais. A grade permite chegar à frente de cada uma e o interior tem retorno à porta correspondente. Em 15 localidades com família de líder, o endereço da L1 coincide com a distância mínima entre as calçadas. Mantive as casas, os pisos e os endereços do #326.

O [inventário](inventario.json) registra a grade, a entrada, o modelo da porta, os interiores, o caminho e os alertas por cidade. O levantamento usa as cidades e vilas do ZIP do Porymap. J491 é a ligação de Saffron com os mapas vizinhos. J490, em Indigo Plateau, não tem casa. Em J637, as duas salas da casa de Seven Island ficam no mesmo andar. O abrigo de Lavender mantém sua função.

Na J488, em Fuchsia, havia dois possíveis falsos positivos. As células (39,28) e (39,29) apontam para a saída 3 da mesma casa. A frente em (38,31) fica a 30 passos do ginásio. Dentro da casa, o percurso entre (3,8) e (3,1) chega à porta dos fundos. Abrir uma rua através da parede quebraria essa planta.

O levantamento procurou portas sem evento e comparou a moldura e a fileira logo acima das portas da mesma grade. A leitura visual das plantas complementou a busca. Não encontrei outra fachada residencial omitida. A busca por modelos conhecidos pode deixar passar uma fachada de arte inédita. Os caminhos calculados consideram colisões, mudanças de elevação, água e portas. NPCs móveis, obstáculos de história e condições de acesso de uma partida específica exigem verificação em jogo. Não revisitei casas antigas no emulador para medir essas distâncias.

## Combates no mGBA

As 22 revanches individuais restantes terminaram em vitória na Normal e na Hard. Somadas às provas anteriores de Erika e de Tate e Liza na [L1](../../mods/hoenn/gen1-4-moradias/README.md), há prova de batalha para os 24 desafios. Os dois casos da L1 permanecem ligados à versão em que foram gravados.

Cada ZIP contém 132 PNGs, 22 baterias de jogo e um resultado.json. O índice do arquivo corresponde à posição em [enderecos.json](../../mods/hoenn/gen1-4-moradias/enderecos.json), contando de zero. O teste confere o convite, o ID do adversário, a batalha individual, o resultado do motor, o retorno à casa, o líder presente, as 24 insígnias sem mudança e o novo convite depois de salvar e reiniciar. Ao recusar o segundo convite, o controle volta ao jogador.

O preparo usa uma cópia da bateria da IA 3, a vitória anterior no ginásio e a posição em frente ao líder dentro da casa. O controle de combate da IA 4 reforça o time na memória do emulador. O motor do jogo resolve as lutas. Os resultados medem a execução dos eventos. A dificuldade com uma equipe normal continua fora deste teste. Os saves são evidências descartáveis e devem ficar separados do save pessoal.

## Reproduzir

Na raiz da revisão entregue, com Python, Pillow, GCC e libmgba-dev, use a sequência abaixo. Para conferir uma edição posterior, o teste de regressão recupera a versão histórica a partir dos BPS.

```bash
set -e
work=$(mktemp -d)
python3 Aqui/l2-moradias/inventario.py
gcc -shared -fPIC -O2 tools/rom_hacks/mgba_bridge.c -o "$work/mgba.so" -lmgba
for ed in Normal Hard
do
    python3 Aqui/l2-moradias/revanches.py "$work/mgba.so" roms "$work/provas" "$ed"
done
PYTHONPATH=tools/hoenn python3 -m unittest -v test_gen1_4_moradias_l2 test_gen1_4_telhados
```
