# IA 6 · Cerulean Port no mGBA

[Galeria](../../../docs/design/cerulean-cais/README.md) · [Normal](Normal.zip) · [Hard](Hard.zip) · [Diagnóstico do Porymap](diagnostico.json) · [Montagem](../../../mods/hoenn/gen1-4-cerulean-cais/README.md)

Cada ZIP contém 24 PNGs originais de 240 × 160 e `campo.json` com os hashes da base, das duas versões anteriores do PR e da atual, as posições, o estado de Surf e o sentido do navio. Cada entrada de `passos` traz direção, x, y e o indicador de Surf depois do comando. Uma tentativa bloqueada conserva a posição.

O ensaio usa uma bateria preparada a partir de Lilycove, posiciona o jogador no início de cada trecho e ativa Repel. A partir daí o mGBA recebe comandos do direcional.

- As capturas `anterior` e `atual` usam a mesma bateria e os mesmos quadros de animação atrás da casa, junto à montanha, na quina do gramado e a oeste da cerca.
- Percurso a pé da frente da casa até a ponta do cais e volta em ambas as versões.
- Em Surf, as pedras bloqueiam a aproximação pela encosta a oeste e pelos dois lados do navio. O percurso parte de (66,14), chega até (70,15) e volta para desembarcar em (65,14).
- Continue na versão nova com saves do #330 e da versão nova no cais. O barco aponta para a direita e o jogador continua a pé. Um save do #330 em (47,17), agora uma pedra, retoma em Surf em (47,16). O save da primeira versão do PR em (71,12) retoma em (70,15) e consegue sair pela esquerda.

Para reproduzir, use a biblioteca de campo do mGBA de `gen1-4-sea31` em `LIB`, as ROMs do #330 em `BASE330` e os pares de `762f108` e `902aa67` em `INICIAL` e `ANTERIOR`, respectivamente. As capturas usam o horário diurno do jogo.

```sh
for ed in Normal Hard
do
  python3 -B Aqui/ia6-kanto/cerulean-cais/campo.py "$LIB" BASE330 roms SAIDA "$ed" INICIAL ANTERIOR
done
```
