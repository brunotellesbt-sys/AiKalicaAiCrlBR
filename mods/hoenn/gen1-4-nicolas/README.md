# Gen 1–4 · Nível de Slam na equipe de Nicolas

Aplique [Normal.bps](Normal.bps) ou [Hard.bps](Hard.bps) uma vez sobre a mesma edição do [#252](../gen1-4-rival-torre/README.md). O [manifesto](manifest.json) registra os SHA-256 de entrada, saída, BPS e código. Os [downloads](../../../roms/README.md) já trazem a correção.

No treinador 3358, só o segundo integrante combina Victreebel, Sleep Powder e Slam. Se o nível sorteado for inferior a 47, [nicolas.s](nicolas.s) grava Knock Off no quarto espaço da cópia temporária. O primeiro integrante também pode ser Victreebel. O homônimo 3160 tem outro endereço de treinador. Nenhum registro permanente da equipe ou da bateria muda.

O ponteiro em `0x873DC` passa de `0x084E7401` a `0x084E7605`. Os 56 bytes em `0x4E7604..0x4E763B` usam a parte livre da reserva do [seletor manual](../gen1-4-golpes-manuais/README.md). Todos os caminhos continuam no seletor original. A montagem verifica o código anterior, o espaço livre e os dois conjuntos de golpes. A rotina de Continue e os eventos instalados pelo #252 ficam intactos.

## Reproduzir as duas ROMs

Na raiz deste PR, use Python 3.11 ou superior e GNU Binutils para ARM. A montagem do player usa os BPS verificados e dispensa o montador ARM.

```bash
set -eu
p=mods/hoenn/gen1-4-nicolas
out=$(mktemp -d)
mkdir "$out/base"
for ed in Normal Hard; do
  f=Pokemon-Journey-Gen1-4-$ed.gba
  git show "d658983d2f20050e5fd241e0e3d3f24af0e28b01:roms/$f" > "$out/base/$f"
done
python3 -BS "$p/montar.py" "$out/base" "$out/par"
for ed in Normal Hard; do
  f=Pokemon-Journey-Gen1-4-$ed.gba
  cmp "$out/par/$f" "roms/$f"
  cmp "$out/par/$ed.bps" "$p/$ed.bps"
done
cmp "$out/par/manifest.json" "$p/manifest.json"
python3 -B tools/hoenn/gen1_4_downloads.py
(cd tools/hoenn && python3 -B -m unittest test_gen1_4_nicolas test_gen1_4_rival_torre)
```

O teste recupera a entrada exata do #252, reaplica o BPS e compara a ROM inteira. Recusa ponteiro, seletor, área reservada ou equipe adulterados e uma segunda instalação. [Ensaios de nível, campanha e saves no mGBA](../../../Aqui/ia5-camaras-e-treino/golpes/nicolas/README.md)
