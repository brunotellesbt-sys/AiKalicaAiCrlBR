# Porto de Pallet · Gen 1–4

Base de integração 74e7f498 (#288). A [edição no Porymap](oficina.py) modifica 44 blocos de PalletTown_Frlg (37.0, J481). O [projeto](../../../Porymap/Journey-Gen1-4.zip) contém a mesma grade nas duas edições. Consulte as [provas no mGBA](../../../Aqui/ia6-kanto/pallet-lago/README.md) e o [manifesto da montagem](manifest.json).

## Terreno

| Trecho | Blocos | Resultado |
|---|---:|---|
| x=18–25, y=29 | 8 | As copas começam acima da mata da Rota 21. |
| Leste, x=24–25 | 6 | Retirada de dois arbustos e de uma árvore que fechavam o gramado. |
| Fundos e lateral, y=17 e x=22 | 15 | Grama no lugar da faixa de água isolada atrás da casa. |
| Oeste, x=11–12 na linha 24 e x=10 na linha 25 | 3 | Duas tábuas completam o cais. A margem vertical usa a mesma água do canal. |
| Frente, x=11–22, y=25 | 12 | Piso 0x32DA no lugar da ponte 0xF305 em (18,25) e gramado a pé nos dois lados. |

A água navegável chega à madeira pelo norte da ponta oeste e ao gramado pela esquerda. O Surf termina ao desembarcar. A porta continua em (18,23). Os eventos, o barco, o NPC do duelo e os atributos compartilhados com outros mapas permanecem iguais.

## Montagem

Aplique depois de `gen1-4-abertura`. Use Python 3, Porymap 6.3.1, GCC para ARM e uma pasta temporária. Na raiz do projeto, com o histórico da base disponível, execute o bloco abaixo em Bash.

```bash
set -eu
base=74e7f4983f41148d6c82ed6fad691f2757344e39
pack=mods/hoenn/gen1-4-pallet-lago
d=$(mktemp -d)
mkdir "$d/base"
for f in SHA256SUMS Pokemon-Journey-Gen1-4-{Normal,Hard}.gba; do
    git show "$base:roms/$f" > "$d/base/$f"
done
git show "$base:Porymap/Journey-Gen1-4.zip" > "$d/base.zip"
unzip -q "$d/base.zip" -d "$d/editor"
python3 "$pack/oficina.py" "$d/editor"
python3 "$pack/montar.py" "$d/base" "$d/editor" "$d/saida"
cmp "$d/saida/Porymap/Journey-Gen1-4.zip" Porymap/Journey-Gen1-4.zip
for f in "$d"/saida/roms/*.gba; do cmp "$f" "roms/$(basename "$f")"; done
python3 tools/porymap/migrar.py conferir
python3 tools/hoenn/gen1_4_downloads.py
python3 -m unittest discover -s tools/hoenn -p 'test_gen1_4_pallet_lago.py'
```

A oficina executa o JavaScript no Porymap e grava as palavras lidas de volta do editor. A montagem recusa outro par de origem, qualquer diferença além da grade e qualquer bloco divergente da lista. Ela recompila a rotina do #284 com a tabela de Pallet e valida os bytes anteriores em `[0x4EF900,0x4F0000)`. O código com a tabela ocupa 1.284 dos 1.792 bytes. A chamada e o encadeamento anterior permanecem nos mesmos endereços.

No Continue, primeiro são aplicadas as correções do #284. A nova rotina só substitui valores antigos reconhecidos na janela de Pallet ou no recorte visível da Rota 21 Norte. Se a casa central deixou de ser água ou ponte, o personagem fica a pé nas mesmas coordenadas. Para usar um save antigo, salve pelo menu do jogo e retome com Continue. Estados instantâneos do emulador podem restaurar a memória anterior.

Os BPS de ida e volta da Normal e Hard são conferidos com SHA-256. O player usa a nova etapa em [gen1_4_downloads.py](../../../tools/hoenn/gen1_4_downloads.py).
