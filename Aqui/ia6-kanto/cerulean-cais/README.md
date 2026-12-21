# IA 6 · Cerulean Port no mGBA

[Galeria](../../../docs/design/cerulean-cais/README.md) · [Normal](Normal.zip) · [Hard](Hard.zip) · [Diagnóstico do Porymap](diagnostico.json) · [Montagem](../../../mods/hoenn/gen1-4-cerulean-cais/README.md)

Cada ZIP contém dez PNGs originais de 240 × 160 e `campo.json` com os hashes das duas ROMs comparadas, as posições, o estado de Surf e o sentido do navio. Cada entrada de `passos` traz direção, x, y e o indicador de Surf depois do comando. Uma tentativa bloqueada conserva a posição.

O ensaio usa uma bateria preparada a partir de Lilycove, posiciona o jogador no início de cada trecho e ativa Repel. A partir daí o mGBA recebe comandos do direcional.

- Percurso a pé da frente da casa até a ponta do cais e volta em ambas as versões.
- Em Surf, bloqueio nas pedras do oeste e no casco. Ida e volta de (66,14) até (71,11), com bloqueio nas duas pontas do vão e desembarque em (65,14).
- Continue na versão nova com saves do #330 e da versão nova no cais. O barco aponta para a direita e o jogador continua a pé. Um save do #330 em (47,17), agora uma pedra, retoma em Surf em (47,16).

Para reproduzir, use a biblioteca de campo do mGBA de `gen1-4-sea31` em `LIB` e as ROMs do #330 em `BASE330`. As capturas usam o horário diurno do jogo.

```sh
for ed in Normal Hard
do
  python3 -B Aqui/ia6-kanto/cerulean-cais/campo.py "$LIB" BASE330 roms SAIDA "$ed"
done
```
