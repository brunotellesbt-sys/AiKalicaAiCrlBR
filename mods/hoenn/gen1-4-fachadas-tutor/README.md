# Gen 1–4 · Praias das cavernas, tutor de Two Island e Pallet

A IA 1 reuniu o [tutor do #212](../gen1-4-reaprendizado/README.md), as [18 fachadas do #213](../gen1-4-fachadas/README.md) e as [falas de Pallet do #214](../gen1-4-pallet-welcome/README.md) nas duas edições do [#210](../gen1-4-varas-sevii/README.md). A entrada da Moon-Dream Cave continua na ilha 92.36. A praia experimental ao norte de Lavender permanece fora dos patches.

| Patch sobre o #210 | Início do hash de entrada | SHA-256 do resultado |
| --- | --- | --- |
| [Normal](Normal.bps) | `03ff6b09` | `c12ace17eaf5450be306e3e3819e46dbc5ba1e6ea9e671435b654d1b683f3e77` |
| [Hard](Hard.bps) | `c2326a1d` | `80b6999de498499cd9950684e2e3262f68099e03749dd33f0265f4db1767ca21` |

Para atualizar uma cópia do #210, confira o [manifesto](manifest.json) e aplique uma vez o BPS correspondente. Os patches individuais também partem do #210. Use apenas o desta pasta para obter as três correções juntas. Guarde uma cópia do `.sav` e abra **Continue** no jogo. Um estado instantâneo antigo pode restaurar o terreno anterior.

## Resultado nas duas edições

- **Two Island.** O tutor aceita um Pokémon elegível no primeiro lugar da equipe. Selecione dois Tiny Mushrooms ou um Big Mushroom. A desistência preserva os itens. O ensaio passou pelas duas escolhas, pela falta de saldo, pela ausência de golpes disponíveis, pelo cancelamento nas duas primeiras posições e pelo tutor de Fallarbor. Swampert recuperou Earthquake e conservou Surf. Depois de usar Earthquake em Rusturf e reiniciar, ficou com 9 PP. Na Hard, o adversário tinha Levitate e não perdeu HP. [Normal](native/Normal.json) · [Hard](native/Hard.json) · [16 saves dos testes](native/saves.zip)
- **Pallet.** Oak reconhece quem chega da Rota 1 com um Pokémon. Os rivais usam o nome do professor no laboratório. Os nomes do jogador e do rival continuam dinâmicos. As cinco mensagens alteram 481 bytes. O resultado coincide com a [montagem testada pela IA 6](../gen1-4-pallet-welcome/joint.json) ao [chegar pela Rota 1 com Red](../../../Aqui/ia6-kanto/primeiros-rivais/README.md).
- **Ilhas.** São 395 novas casas de areia em 14 ilhas e correções no lado direito das outras quatro. Nas 18, o personagem desembarcou, deu a volta na montanha, entrou, saiu e voltou ao mar. Foram 682 passos só nos contornos por edição. A retomada conferiu 24.916 casas a cada passagem pelo conjunto das ilhas. A prova de controle na ilha 92.36 recuperou a rocha antiga ao desativar somente a rotina de restauração em uma cópia. [Percursos e retomadas](native/ilhas.json)

## Como conferir

O [montador](build.py) verifica os três BPS originais, recusa sobreposição de bytes e exige o mesmo resultado nas duas ordens. O [verificador](check.py) confere os relatórios da campanha conjunta e lê os saves do tutor. Na montagem do site, confere também o resultado contra a correção de Two Island e as falas de Pallet aplicadas às fachadas. A tabela AREA fica intacta.

Na raiz do projeto, use Python 3.11 ou superior sem otimização. Para a reprodução no emulador, instale Pillow, binutils ARM, um compilador C e libmgba-dev. Aponte `BASE` para uma pasta com os dois GBAs do #210 nos nomes originais. Os testes usam cópias temporárias, posições e itens preparados, avanço sem limite de quadros e texto FAST. Um novo save pode mudar de hash por causa do relógio.

```sh
set -eu
p=mods/hoenn/gen1-4-fachadas-tutor
t=Aqui/ia5-camaras-e-treino/golpes
f=Aqui/provas-gen1-4/ia4/fachadas
python3 "$p/check.py"
tmp=$(mktemp -d)
mkdir "$tmp/base"
python3 "$p/build.py" "$BASE" "$tmp/roms"
cmp "$p/manifest.json" "$tmp/roms/manifest.json"
cc -O2 -shared -fPIC "$t/estado.c" -o "$tmp/estado.so" -lmgba
for ed in Normal Hard; do
    name="Pokemon-Journey-Gen1-4-$ed.gba"
    cmp "$p/$ed.bps" "$tmp/roms/$ed.bps"
    ln -s "$(realpath "$BASE/$name")" "$tmp/base/$ed.gba"
    ln -s "$name" "$tmp/roms/$ed.gba"
    python3 "$t/menus/testar_menus.py" "$tmp/estado.so" "$ed" "$BASE/$name" \
        "$tmp/roms/$name" "$tmp/tutor" --fachadas
    for test in circuito retomadas mar; do
        python3 "$f/$test.py" "$ed" "$tmp/base" "$tmp/roms" "$tmp/estado.so" "$tmp/ilhas"
    done
done
python3 "$p/check.py" --islands "$tmp/ilhas"
```
