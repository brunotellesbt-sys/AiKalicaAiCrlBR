# IA 6 · Eventos da Torre Pokémon e de Four Island

[ROMs de jogo](../../../roms/README.md) · [Provas em mGBA](../../../Aqui/ia6-kanto/torre-four/README.md) · [SHA-256 das entradas, saídas e BPS](manifest.json)

O par de entrada é o [#248](../gen1-4-pallet-rota115/README.md), mantido no #250. O player chama `install` logo após essa etapa e compara a aplicação do BPS com a reconstrução dos eventos em Python. As bases 172 e as edições Gen 1–9 permanecem iguais.

| Edição | Entrada | BPS | SHA-256 do jogo |
| --- | --- | --- | --- |
| Normal | `1ee277ca` | [Normal.bps](Normal.bps) | `3d5a09b84a65082ac0d022cbb3d375f9cc94d84f04f742b44c9bc1e554e0844b` |
| Hard | `68ce77be` | [Hard.bps](Hard.bps) | `7be677db1408031351a11189ff57da71b497e6553a5f15c6fd9310605a830754` |

## O que o instalador altera

- **Torre Pokémon, 35.89.** O ator 1 em (16,5) aparecia mesmo sem o duelo. A transição e o Continue limpam a cópia ociosa pela marca `0x182E`. Quando `0x415D` vale zero, os passos em (17,5) ou (16,6) trazem um único rival e seguem para o respectivo evento original. A variável temporária `0x400E` com valor `0x3D16` protege a saída da batalha. A vitória continua sob controle do evento nativo. Perder permite tentar de novo.
- **Four Island, 37.15.** Na primeira visita, o ator 10 em (8,25) podia estar fora da área carregada. Removê-lo naquele instante deixava a marca `0x1931` desligada. O evento agora oculta o ator, limpa a cópia ao retomar e usa a chamada nativa do PokéNav (`0xDF`) para o mesmo texto em `0x345376`. Preserva a transição da creche, a proteção da margem oeste do #175 em `0x1FFFF00` e a conclusão por `0x4186 = 1`. Quem já ouviu a fala segue sem repeti-la.
- **Limites.** Os scripts ocupam somente o trecho necessário a partir de `0x4EF800`, abaixo de `0x4F0000`. Fora dele mudam quatro ponteiros nas posições `0x150AFA8`, `0x150BB94`, `0x12B8CBC` e `0x12B8CCC`. O teste desfaz a alteração e exige o SHA-256 da entrada. Permanecem intactos terreno, equipes, contadores dos portos, insígnias, bloqueios de ginásios e a recuperação do #248 em `0x4F2000`.

## Reprodução a partir da raiz do repositório

Use um checkout que contenha o commit indicado e pastas de saída novas.

```sh
set -eu
P=mods/hoenn/gen1-4-rival-torre
mkdir -p /tmp/par248
for ed in Normal Hard
do
  f=Pokemon-Journey-Gen1-4-$ed.gba
  git show c718491d6b6028bae4c6ba9e24861d7b8a486eff:roms/"$f" > /tmp/par248/"$f"
done
python3 -B "$P/montar.py" /tmp/par248 /tmp/torre238
for ed in Normal Hard
do
  f=Pokemon-Journey-Gen1-4-$ed.gba
  cmp /tmp/torre238/"$f" roms/"$f"
  cmp /tmp/torre238/"$ed".bps "$P/$ed".bps
done
cmp /tmp/torre238/manifest.json "$P/manifest.json"
python3 -B tools/hoenn/gen1_4_downloads.py
python3 -B -m unittest discover -s tools/hoenn -p 'test_gen1_4*.py'
```

A validação da distribuição local usa `python3 -B tools/hoenn/run_versions_browser.py` e `python3 -B tools/hoenn/stage_pages.py --output /tmp/player238`. Compare os dois arquivos em `games/` com `roms/`. A confirmação do Pages público cabe à integração após o merge.
