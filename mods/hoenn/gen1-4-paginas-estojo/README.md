# Páginas do estojo de insígnias · Gen 1–4

O cartão mostra **L ← 1/3 → R** ao lado de BADGES, seguido pela região, as insígnias da página e o total. R ou Select avança e L volta. As três páginas dão a volta nos dois sentidos.

[ROMs prontas](../../../roms/README.md) · [Capturas e saves](../../../Aqui/provas-gen1-4/ia4/paginas-estojo/README.md) · [Hashes completos](manifest.json)

| Edição | Entrada do #264 | Saída | BPS sobre o #264 |
| --- | --- | --- | --- |
| Normal | `cf732c4d` | `6ecfe90b` | [Normal.bps](Normal.bps) |
| Hard | `73610dd5` | `6b11897f` | [Hard.bps](Hard.bps) |

## O que mudou

A [montagem](montar.py) altera 106 bytes por edição no cartão local. Depois de expandir as contagens, Kanto e Extras seguem para o mesmo trecho de desenho de Hoenn. O desvio Thumb em `0x22EA3A` aponta para `0x22E934`. Os 32 bytes seguintes da cópia que deixou de ser executada guardam a legenda de Hoenn. As outras duas legendas ocupam 64 bytes do bloco anterior em `0x452352`. Os três ponteiros do cartão são os únicos consumidores dos textos de origem.

A faixa branca ocupa x=70–219 e y=111–119. Os quadros das insígnias permanecem em y=120–135. O [teste](../../../tools/hoenn/test_gen1_4_paginas_estojo.py) verifica o destino do desvio, os ponteiros, a faixa desenhada, a recuperação do par anterior e a igualdade de todos os bytes fora dos intervalos do cartão.

## Reproduzir na raiz do repositório

A base é a [foz da Rota 114](../gen1-4-foz/README.md) integrada à main em `88d713d1`. O player aplica as etapas em [ordem de montagem](../../../tools/hoenn/gen1_4_downloads.py). Os testes de versões anteriores desfazem as etapas posteriores em memória.

```bash
set -eu
p=mods/hoenn/gen1-4-paginas-estojo
tmp=$(mktemp -d)
mkdir "$tmp/base"
rev=88d713d1f884bda6ce850868e77e6f515f1c82fa
git cat-file -e "$rev^{commit}" || git fetch --depth=1 origin "$rev"
for ed in Normal Hard; do
    n=Pokemon-Journey-Gen1-4-$ed.gba
    git show "$rev:roms/$n" > "$tmp/base/$n"
done
python3 "$p/montar.py" "$tmp/base" "$tmp/out"
for ed in Normal Hard; do
    n=Pokemon-Journey-Gen1-4-$ed.gba
    cmp "$tmp/out/$n" "roms/$n"
    cmp "$tmp/out/$ed.bps" "$p/$ed.bps"
done
cmp "$tmp/out/manifest.json" "$p/manifest.json"
(cd "$p" && sha256sum -c SHA256SUMS)
python3 tools/hoenn/gen1_4_downloads.py
```
