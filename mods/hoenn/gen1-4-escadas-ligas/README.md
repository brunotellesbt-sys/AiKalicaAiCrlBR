# Gen 1–4 · Escadas das cavernas e Continue regional

O [#216](../gen1-4-vestibulos/README.md) corrige as bordas e realça a saída de 14 cavernas. O [#219](../gen1-4-regiao-continue/README.md) corrige a região após reiniciar. Na Liga de Kanto, Lorelei reconhece o título de Kanto mesmo quando a partida foi gravada dentro do salão.

## Atualizar uma cópia do #215

Guarde o arquivo `.sav` original. Confira o SHA-256 de entrada no [manifesto](manifest.json) e aplique uma vez o BPS da edição correspondente em uma cópia do #215. Abra **Continue** pelo menu do jogo. Um estado instantâneo antigo pode restaurar blocos da versão anterior.

| Patch | Início do SHA-256 do #215 | SHA-256 do resultado |
| --- | --- | --- |
| [Normal](Normal.bps) | `c12ace17` | `a889b106f6fa9e1f5292a227dd89d2dc9e3eb84a0a963f90c5bed7c13c29df80` |
| [Hard](Hard.bps) | `80b6999d` | `f2491fe4bd586fbfc3baf24e38b7d2f18191189cc75ff714d74a7621dae83064` |

O BPS isolado do #216 parte do #210 e inclui as praias. O [montador](build.py) separa as escadas conforme o [ensaio do #218](../../../Aqui/integracao-ia1-pos-210/escadas.py). A composição altera 12.642 bytes dos vestíbulos e 42 bytes da região em endereços distintos. As duas ordens produzem o mesmo resultado. O instalador confere os hashes das duas mudanças isoladas, a tabela AREA e o resultado de desfazer somente a rotina regional.

## O que foi testado

Por edição foram 117 retomadas em 111 mapas, dois duelos completos de Lorelei e 41 passagens internas com retorno. A Moon-Dream Cave permanece na ilha 92.36. Os dois sentidos das capturas de Cresselia e Darkrai e a saída de Shaymin por Cerulean passaram. A costa experimental de Lavender fica fora da montagem. [Mapa dos testes e limites](../../../docs/design/ia1-escadas-ligas.md) · [Normal](native/Normal.json) · [Hard](native/Hard.json)

O [verificador](check.py) lê os resultados e as referências sem abrir o jogo. Para repetir no mGBA, use o checkout completo com Python 3.11 ou superior sem otimização, Pillow, binutils ARM, compilador C e libmgba-dev. Aponte `BASE210` e `BASE215` para as respectivas pastas dos GBAs com os nomes originais. A reprodução usa texto FAST, avanço sem limite de quadros, posicionamento inicial e Master Balls em cópias de teste. O relógio e as batalhas podem variar os hashes dos saves, os níveis e a quantidade de turnos.

```sh
set -eu
d=$(mktemp -d)
m=mods/hoenn/gen1-4-escadas-ligas
r=mods/hoenn/gen1-4-regiao-continue
p=Aqui/provas-ia2-gen1-4/crise-sootopolis
v=Aqui/provas-gen1-4/ia4/vestibulos
python3 "$m/check.py"
python3 "$m/build.py" "$BASE210" "$BASE215" "$d/games"
cmp "$d/games/manifest.json" "$m/manifest.json"
cc -O2 -shared -fPIC "$p/../rodada-144/bridge_campo.c" -lmgba -o "$d/campo.so"
mkdir "$d/base"
for ed in Normal Hard; do
    cmp "$d/games/$ed.bps" "$m/$ed.bps"
    ln -s "$(realpath "$BASE215/Pokemon-Journey-Gen1-4-$ed.gba")" "$d/base/$ed.gba"
    python3 "$r/retomar.py" --integrada "$ed" "$d/games/$ed.gba" "$d/campo.so" > "$d/$ed.json"
    for order in A B; do
        python3 "$p/lorelei.py" --integrada "$ed" "$order" "$d/games/$ed.gba" "$d/campo.so" "$d/lorelei/$ed/$order"
    done
    for test in salas rotas campanha; do
        python3 "$v/$test.py" "$ed" "$d/base" "$d/games" "$d/campo.so" "$d/provas"
    done
done
python3 "$m/collect.py" "$d"
```

O último comando substitui os dois relatórios de `native/` pelos da nova execução. Use um checkout de teste para preservar os originais.
