# Quando o quarto espaço recebe o golpe histórico

A [varredura do #371](../legado/README.md) mostra nove integrantes que chegam a ter três golpes, incluindo o provisório. Às vezes o jogo já tinha preenchido a vaga quando o golpe histórico ficava disponível. Nesses casos, reservamos o quarto espaço para o golpe histórico e preservamos a alternativa. As fichas que sempre geraram quatro golpes continuam iguais.

| Treinador e registro | Posição | Pokémon | Golpe mantido | Quarto golpe | Nível |
| --- | --- | --- | --- | --- | ---: |
| Aidan 2837 | 4 | Magnemite | Swift | Sonic Boom | 17 |
| Aidan 2837 | 1 e 3 | Voltorb | Round | Sonic Boom | 4 |
| Nikolas 2866 | 1 e 2 | Voltorb | Round | Sonic Boom | 4 |
| Taylor 2998 | 1 | Voltorb | Round | Sonic Boom | 4 |
| Ed 3001 | 1 | Voltorb | Round | Sonic Boom | 4 |
| Paul 3052 | 2 | Shellder | Water Pulse | Clamp | 25 |
| Vicky 2215 | 1 | Meditite | Reflect | Meditate | 4 |

O nível é o do adversário. Até o nível anterior à liberação, toda a equipe permanece como no #371. A partir daí, os golpes que cedem lugar nas fichas completas são Supersonic de Magnemite, Screech de Voltorb, Leer de Shellder e Detect de Meditite. A geração pode substituir um desses golpes em níveis baixos. Por exemplo, no nível 4 o Voltorb de Aidan tinha Thunder Shock no lugar de Screech. Os outros Magnemite, Voltorb e Meditite que já tinham quatro golpes desde o começo não entram na lista.

## Como conferir

[Normal](equipes-Normal.json.gz) · [Hard](equipes-Hard.json.gz) · [Antes e depois](../../../../docs/design/quarto-golpe/README.md)

O verificador obtém a lista de vagas das provas do #371, independentemente da tabela de montagem. Compara as mesmas 7.300 equipes em cada edição, com 73 registros e níveis do jogador de 1 a 100. As 826 mudanças por edição incluem repetições dos nove integrantes. Todas as demais posições permanecem iguais. Para cada integrante, o roteiro também confere o nível exato de liberação e o imediatamente anterior, inclusive quando o sorteio principal pula esse nível. Valida quatro golpes distintos, PP e legalidade dos três primeiros.

```bash
python3 tools/hoenn/test_gen1_4_quarto_golpe.py
```

Para repetir no mGBA com Pillow, libmgba-dev e um compilador C, execute na raiz. O roteiro usa cópias temporárias dos saves.

```bash
set -eu
d=Aqui/ia5-camaras-e-treino/golpes/quarto
out=$(mktemp -d)
cc -O2 -shared -fPIC "$d/../estado.c" -o "$out/estado.so" -lmgba
for ed in Normal Hard; do
  python3 -B "$d/ensaiar_quarto.py" "$out/estado.so" "$ed" "$out"
done
python3 -BS "$d/conferir_quarto.py" "$out"
for mon in magnemite voltorb shellder meditite; do
  python3 tools/antes_depois.py "$out/$mon.png" --par "$out/Normal/$mon-antes.png" "$out/Normal/$mon-depois.png"
done
```
