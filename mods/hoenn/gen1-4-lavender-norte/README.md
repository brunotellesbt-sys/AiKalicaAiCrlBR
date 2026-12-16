# Lavender Port · braço norte

**Etapa intermediária #256.** Aplicar em seguida o [recuo de Cinnabar](../gen1-4-recuo/README.md). A nova entrada do Continue em `0x4F3700` preserva e chama a rotina desta etapa.

[Normal e Hard](../../../roms/README.md) · [Provas do mGBA](../../../Aqui/provas-gen1-4/ia4/lavender-norte/README.md) · [Hashes completos](manifest.json) · [Teste](../../../tools/hoenn/test_gen1_4_lavender_norte.py)

Aplicar [Normal.bps](Normal.bps) ou [Hard.bps](Hard.bps) **uma vez**, somente na [saída de Fallarbor](../gen1-4-fallarbor/README.md) da mesma edição, igual nos PRs #254 e #255. Os downloads desta revisão já incluem a mudança.

| Gen 1–4 | Após Fallarbor | Após Lavender |
| --- | --- | --- |
| Normal | `710ca620` | `a8fa108f` |
| Hard | `7078c669` | `5ce7c5d7` |

## Terreno e Continue

O mapa 76.17 mantém 64 × 60. Em x=4–6, y=0–13, as 42 tábuas `0x32F3` passaram a usar a água de Surf lateral `0x112B`. A madeira começa em y=14, segue até y=27 e encontra a travessa original em y=28. Não se moveu a balsa, o edifício, as conexões, os NPCs nem os pontos do Atlas.

O BL em `0x151292` chama [continue.s](continue.s) em `0x4F3600`. Os 212 bytes terminam antes de `0x4F36D4`. Reservar até `0x4F3700` exclusivo. A rotina volta à entrada anterior em `0x4E7800`, preservando a cadeia de ginásios, fachadas, costa e Fallarbor.

Antes de restaurar a janela de terreno salva de 15 × 14, a rotina confere o mapa, as coordenadas e o bloco central. Só o personagem sobre madeira antiga no corte muda para y=14, na mesma coluna. Nesse caso ajusta a posição e o objeto do jogador e descarta a janela antiga. Nos demais casos troca apenas as tábuas retiradas que ainda estavam na janela, inclusive na faixa visível a partir do mapa 90.2. Uma bateria nova com Surf nesse retângulo permanece na água. A versão de geometria continua em 13.

## Reproduzir a partir da raiz

Usar Python 3 e GNU Arm Embedded Binutils. A montagem recompila a rotina, recusa uma base diferente e verifica o BPS. A etapa do player usa o BPS e compara o resultado com a mesma transformação no mapa.

```bash
set -eu
tmp=$(mktemp -d)
mkdir "$tmp/base"
pack=mods/hoenn/gen1-4-lavender-norte
for ed in Normal Hard; do
  n=Pokemon-Journey-Gen1-4-$ed.gba
  git show "d8a8a4c50a13652d905e42125a899d210ca0907e:roms/$n" > "$tmp/base/$n"
done
PYTHONPATH=tools/hoenn python3 "$pack/montar.py" "$tmp/base" "$tmp/novo"
for ed in Normal Hard; do
  n=Pokemon-Journey-Gen1-4-$ed.gba
  cmp "$tmp/novo/$n" "roms/$n"
  cmp "$tmp/novo/$ed.bps" "$pack/$ed.bps"
done
cmp "$tmp/novo/manifest.json" "$pack/manifest.json"
python3 tools/hoenn/gen1_4_downloads.py
PYTHONPATH=tools/hoenn python3 -m unittest -v test_gen1_4_lavender_norte
```
