# Coast04 · Referência de campo sobre o #371

A contribuição da IA B em `b42d885` partia do #366. A IA A adaptou o leitor às 45 câmeras do #369, conferiu as três referências à estampa movida e refez o ensaio após #371. Esta pasta mantém o par de patches que identifica as provas do Atlas. Para jogar ou continuar a montagem, use a [entrega após #373](../gen1-4-curvas-surf/README.md).

[Altura de J9](J9.json) · [Altura de J1525](J1525.json) · [Hashes](manifest.json) · [Guia e provas](../../../Aqui/apoio-surf-b/LEITURA.md)

A câmera de Sea412 recebe a vista de J9 pela esquerda. O índice em `0x46E960` ganha a entrada 46 em `0x46EAC8`. A estampa seguinte vai para `0x46F600`. A edição da água é feita em `altura.js`, pelo Porymap. O script Python executa o editor, valida as leituras resultantes e guarda os valores informados pela API.

Para repetir o primeiro lote siga os passos da entrega com a revisão `a6b21cd4ae4634dee41413ed54c8c619440330bf`. Pare depois de `editar_altura.py`, migre as duas grades e rode `camera.py "$t/base" "$t/migracao" "$t/ref"` desta pasta. Com a ponte em `$t/mgba.so`, execute na raiz.

```sh
a=Aqui/apoio-surf-b
for ed in Normal Hard; do
    python3 "$a/ever.py" "$t/mgba.so" "$ed" "$t/campo" "$t/ref" gen1-4-coast04
    for suite in atlas limites praias hoenn vistas curtos quinas; do
        python3 "$a/campo.py" "$t/mgba.so" "$ed" "$t/campo" "$suite" "$t/ref"
    done
done
python3 "$a/provas.py" "$t/campo"
python3 "$a/conferir.py"
```
