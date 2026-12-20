# Gen 1–4 · Encostas da Rota 97

[Antes e depois](../../../docs/design/encostas-mata/README.md) · [mGBA](../../../Aqui/provas-ia2-gen1-4/encostas-mata/README.md) · [Hashes e diferenças do projeto](manifest.json)

A base é o #310, commit `607ee34`. A [montagem](montar.py) aplica às ROMs a composição de copas que estava apenas na prévia. No Porymap 6.3.1, abre `JourneyCyclingChannel` (96.12, J1837) e relê as 84 células alteradas. Há 83 casas bloqueadas e uma de Surf em (27,73). Essa última recebe um canto de pedra junto à ponta da copa e mantém os quatro bytes de atributos de água. Todas preservam altura e colisão. A conexão, J509, os eventos e os encontros permanecem iguais.

- A mata maior mantém as árvores da referência. Na mata menor, as copas de (27,73) e (31,73) começam oito pixels abaixo da árvore central de (29,73). A linha 75 usa o mesmo par de blocos em cada tronco. O teste compara diretamente a copa e o tronco com a referência. A correção sobre `22ae8ed` troca dez valores da grade e usa novas composições em duas outras casas. As diferenças visuais ficam em duas faixas de 2 × 3 casas.
- O [relevo](relevo.py) usa os gráficos livres de 8 × 8 de `0x1E6` a `0x1EE` e os blocos de 16 × 16 de `0x22B` a `0x23F`. A montagem verifica as referências anteriores. A arte compactada fica na reserva `[0x153C000,0x153F000)`. Os bancos primários `0x10B81E0` e `0x10B8960` apontam para a mesma arte nas duas margens.
- O exportador representa os blocos 512–639 de FireRed no começo de cada banco secundário associado. Por isso o manifesto inclui vários arquivos de bancos. A única grade editada é `data/layouts/J1837/map.bin`.
- O Continue estende a tabela de `0x51EF00` na ordem dos patches anteriores e aceita os dez valores antigos de `22ae8ed`. Preservar a diagonal nordeste vista da Rota 18 e o adaptador do #310 em `0x51FF80`.

## Reprodução

Na raiz do projeto, em Bash com Python, Pillow, GCC e libmgba-dev, use uma cópia do #310 como entrada. O gerador valida a base e testa a ida e a volta dos BPS.

```bash
python3 tools/porymap/instalar.py
export PATH="$HOME/.local/bin:$PATH"
work=$(mktemp -d)
mkdir "$work/base" "$work/primeira"
pack=mods/hoenn/gen1-4-encostas-mata
for file in roms/Pokemon-Journey-Gen1-4-{Normal,Hard}.gba roms/SHA256SUMS Porymap/Journey-Gen1-4.zip
do
    git show "607ee34:$file" > "$work/base/${file##*/}"
done
for file in roms/Pokemon-Journey-Gen1-4-{Normal,Hard}.gba
do
    git show "22ae8ed:$file" > "$work/primeira/${file##*/}"
done
python3 "$pack/montar.py" "$work/base" "$work/nova"
gcc -shared -fPIC -O2 tools/rom_hacks/mgba_bridge.c -o "$work/mgba.so" -lmgba
python3 "$pack/provar.py" "$work/mgba.so" "$work/nova/roms" "$work/provas" "$work/primeira"
python3 "$pack/panorama.py" "$work/nova/roms/Pokemon-Journey-Gen1-4-Normal.gba" "$work/depois.png"
python3 tools/porymap/migrar.py conferir
PYTHONPATH=tools/hoenn python3 -m unittest -v test_gen1_4_encostas_mata test_gen1_4_margens_naturais test_gen1_4_saida_104 test_gen1_4_ciclismo
```
