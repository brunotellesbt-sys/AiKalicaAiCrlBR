# Páginas do estojo de insígnias · Gen 1–4

O cartão mostra **L ← 1/3 → R** ao lado de BADGES, seguido pela região, as insígnias da página e o total. R ou Select avança e L volta. As três páginas dão a volta nos dois sentidos.

[ROMs prontas](../../../roms/README.md) · [Capturas e saves](../../../Aqui/provas-gen1-4/ia4/paginas-estojo/README.md) · [Hashes completos](manifest.json)

| Edição | Entrada do #265 | Saída | BPS sobre o #265 |
| --- | --- | --- | --- |
| Normal | `e9588068` | `b0607e50` | [Normal.bps](Normal.bps) |
| Hard | `50f35691` | `148f29e7` | [Hard.bps](Hard.bps) |

## O que mudou

A [montagem](montar.py) altera 106 bytes por edição no cartão local. Depois de expandir as contagens, Kanto e Extras seguem para o mesmo trecho de desenho de Hoenn. O desvio Thumb em `0x22EA3A` aponta para `0x22E934`. Os 32 bytes seguintes da cópia que deixou de ser executada guardam a legenda de Hoenn. As outras duas legendas ocupam 64 bytes do bloco anterior em `0x452352`. Os três ponteiros do cartão são os únicos consumidores dos textos de origem.

A faixa branca ocupa x=70–219 e y=111–119. Os quadros das insígnias permanecem em y=120–135. O [teste](../../../tools/hoenn/test_gen1_4_paginas_estojo.py) verifica o destino do desvio, os ponteiros, a faixa desenhada, a recuperação do par anterior e a igualdade de todos os bytes fora dos intervalos do cartão.

## Reproduzir na raiz do repositório

A base é a [correção da câmera da Rota 114](../gen1-4-camera-114/README.md) do #265 sobre a foz do #264. O player aplica as etapas em [ordem de montagem](../../../tools/hoenn/gen1_4_downloads.py). Os testes de versões anteriores desfazem as etapas posteriores em memória.

```bash
set -eu
p=mods/hoenn/gen1-4-paginas-estojo
tmp=$(mktemp -d)
mkdir "$tmp/base"
rev=d9c3252cadeacb1fbe8b6661bacd7fde567e4767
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
