# Lavender e Rota 12 · Surf na Normal e na Hard

Na borda leste do estaleiro, a primeira fileira bloqueia o Surf. A câmera agora mostra mar atrás das pedras.

| Antes do ajuste | Após Continue com o mesmo save |
| --- | --- |
| ![Parede de pedras](antes.png) | ![Uma fileira entre o jogador e o mar](depois.png) |

Na Rota 12, siga para a direita em (23,60) para chegar ao estaleiro. Uma casa acima, em (23,59), a saída leva ao canal Coast 23. A pedra ao sul desse canal continua bloqueada.

| Entrada livre do estaleiro | Limite sul de Coast 23 | Desembarque no cais leste |
| --- | --- | --- |
| ![Água livre](estaleiro.png) | ![Recife do canal](saida23-ida.png) | ![Personagem a pé](madeira-31.png) |

[Capturas e coordenadas das duas edições](provas.zip) · [Montagem](../../../mods/hoenn/gen1-4-costa-lavender/README.md) · [Mapas e escopo](../../../docs/design/costa-lavender/README.md)

## Percurso no mGBA

Cada edição tem 49 capturas e um arquivo `prova.json` com o SHA-256 da ROM e os resultados. O teste usa warp para posicionar o personagem no início de cada trecho. O controle faz a travessia e a volta, as tentativas de passar pelo recife, os desembarques e o SAVE. A prova cobre 11 divisas nos dois sentidos, oito bloqueios na costa, o limite sul de Coast 23 e três desembarques.

- Praia de Lavender → Sea000 → Coast 07 → estaleiro → Coast 08 → Scene002.
- Rota 12 → Coast 22 → Scene000.
- Rota 12 → Coast 23 → Sea051 e Sea040.
- Rota 12 → estaleiro, pela saída ao lado de Coast 23.

Em (61,19) de 76.17, a gravação vem do par do #297. O teste reinicia o emulador, carrega a gravação na versão corrigida, confere o Surf e a fileira de pedras, navega, salva e reinicia de novo. Os pontos de desembarque são (5,14), (30,39) e (8,28).

## Reprodução

Use a pasta de entrada da [montagem](../../../mods/hoenn/gen1-4-costa-lavender/README.md) como primeiro argumento deste trecho de shell, na raiz do projeto. Requer libmgba e Pillow.

```sh
set -eu
base="$1"
tmp=$(mktemp -d)
cc -shared -fPIC -O2 Aqui/provas-ia2-gen1-4/rodada-144/bridge_campo.c -lmgba -o "$tmp/ponte.so"
for ed in Normal Hard; do
    python3 Aqui/ia6-kanto/costa-lavender/campo.py "$tmp/ponte.so" "$tmp/$ed" "$ed" "$base" roms
done
```
