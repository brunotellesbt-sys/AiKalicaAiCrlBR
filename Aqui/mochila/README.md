# IA C · Mochila e entrega da Galactic

[Antes e depois](../../docs/design/mochila/README.md) · [Roteiro](provar.py) · [Conferência das baterias](../../tools/hoenn/test_gen1_4_mochila.py)

| Provas | SHA-256 da ROM após a mudança |
|---|---|
| [Normal.zip](Normal.zip) | `27543ad42e406e21d75d75f956c5e3c7fa6ab96d47ebe89f43141d96b3f3a7a9` |
| [Hard.zip](Hard.zip) | `c6976d7aa9d4cdae735b3a752aab2a09b9f9542c058d2a75ff86210fc47d862a` |

Cada arquivo contém as telas originais de 240 × 160, os controles registrados e os saves de 128 KiB. A pasta `antes` usa o #378. A pasta `depois` usa a correção da mochila.

## O que foi conferido em cada edição

- A partir de 998 unidades, tentar guardar duas falha sem alterar o saldo. Uma cabe. A tentativa seguinte falha nos cinco bolsos. A versão anterior permitia outra pilha em três bolsos. Para TMs e frutas a consulta autorizava a entrega que o jogo recusava.
- Em `premios.sav`, o caso extremo usa 620 pilhas antigas de 999 poções. O saldo de 619.380 vem da preparação. Cyrus entrega as Orbs 401, 402 e 403 uma vez e o Continue mantém as três. Na versão anterior, o mesmo save fica na etapa 4 sem as Orbs.
- Em `todos.sav`, o roteiro parte dos bolsos vazios e chama a rotina de aquisição para cada entrada do catálogo. Depois do Continue, cada uma das 871 entradas tem uma única pilha com 999 unidades.
- Em `retirada.sav`, restam 997 poções após descartar duas pelo menu. Uma Super Potion volta a ocupar a posição liberada ao esgotar o estoque. A conferência lê todos os bolsos e verifica os dois conjuntos de setores de cada bateria.
- Em Dewford, a compra de um HP Up aumenta o saldo de 998 para 999 e custa 10.000. A tentativa seguinte preserva o item e o dinheiro.

## Reproduzir

Use mGBA 0.10.5 e a ponte do projeto. Trabalhe com cópias das duas ROMs de cada etapa. A prova usa `prisao/dezoito.sav` do [lote anterior](../estabilidade-c/README.md). Os estoques iniciais, a etapa 4, a posição na loja e o dinheiro são condições preparadas. O catálogo usa as rotinas nativas chamadas pelo roteiro. A conversa, os menus, as compras, SAVE e Continue usam controles do emulador.

```sh
cc -O2 -shared -fPIC tools/rom_hacks/mgba_bridge.c -o /tmp/mochila-mgba.so -lmgba
for ed in Normal Hard
do
    python3 Aqui/mochila/provar.py "$ed" /tmp/mochila-mgba.so caminho/roms-378 roms /tmp/prova-mochila
done
python3 -BS tools/hoenn/test_gen1_4_mochila.py
```

A última linha confere as provas versionadas sem emulador. A derrota nas duplas finais e os demais eventos do #376 continuam em outra rodada.
