# De Lavender à praia de Moon-Dream · Gen 1–4

[Baixar Normal ou Hard](../../../roms/README.md) · [Provas do mGBA](../../../Aqui/provas-gen1-4/ia3/campanha-lunar/README.md) · [Hashes de entrada e saída](manifest.json)

Saia do porto de Lavender usando Surf, siga para o norte e contorne o recife a leste. A porta na praia leva a Cresselia e Darkrai. A antiga entrada perto de Five Island dá acesso à gruta de Shaymin. As capturas exigem 24 insígnias. Em Cerulean, a escada volta a servir apenas à passagem original.

![Atlas extraído das duas ROMs, ampliado cinco vezes](mapa.png)

## Como reproduzir as duas ROMs

Na raiz do repositório, use um checkout com o commit do #228 disponível, Python 3.12, Pillow e os binutils de arm-none-eabi no PATH. O PNG aqui foi codificado com Pillow 13.0.0. Guarde uma cópia do save antes de testar outra revisão.

```bash
set -eu
ref=6b8a9bc9878c44f1fc2a6c24ec7fcec2b3330593
pack=mods/hoenn/gen1-4-lavender-lunar
BASE=$(mktemp -d)
OUT=$(mktemp -d)
for ed in Normal Hard; do
  git show "$ref:roms/Pokemon-Journey-Gen1-4-$ed.gba" > "$BASE/$ed.gba"
done
python3 "$pack/montar_lua.py" "$BASE" "$OUT"
for ed in Normal Hard; do
  cmp "$OUT/$ed.bps" "$pack/$ed.bps"
  cmp "$OUT/$ed.gba" "roms/Pokemon-Journey-Gen1-4-$ed.gba"
done
cmp "$OUT/manifest.json" "$pack/manifest.json"
cmp "$OUT/mapa.png" "$pack/mapa.png"
python3 tools/hoenn/gen1_4_downloads.py
python3 -m unittest discover -s tools/hoenn -p test_lunar_campaign.py -v
```

Os BPS são específicos por edição e exigem o [par com Harden e rivais](../gen1-4-golpes-iniciais/rivais/manifest.json). Para reproduzir esta entrega depois de outras atualizações, use o checkout desta revisão também para a comparação com `roms/`. O [montador do player](../../../tools/hoenn/verify_gen1_4_atlas_campaign.py) percorre a cadeia acumulada desde a base anterior.

## Integração na campanha

- [Montagem](montar_lua.py) verifica o SHA-256 de cada cartucho, reconstrói o terreno do #220 e integra a margem e as portas do #224. A praia 96.6 tem 53 × 56 células, origem (761,241), layout 1833 e entrada (34,19). A saída do vestíbulo 83.5 volta à praia. A passagem 92.36 leva a 98.44. A cena 99.1 e a saída provisória do ensaio ficam fora da montagem.
- Os índices espaciais dos 533 retângulos são reconstruídos e comparados com oito hashes do ensaio compilado. A campanha mantém os nomes dos locais. O Atlas inclui os sete pontos de água da curva e a margem em (100,31) e (100,32). O jogador pode encontrar Finneon e Lumineon. A AREA inclui a curva e mostra as novas entradas dos três lendários.
- A área reservada começa em `0x4dc000` e termina antes de `0x4e7000`. Os 40.524 bytes usados acabam antes de `0x4e5e4c`. O montador rejeita espaço ocupado. Os cartuchos continuam com 32 MiB. A entrega usa patches sobre o #228, sem gerar outro ELF.
- A [migração](geometry.s) preserva a cadeia das versões até 11. Ao passar da 12 para a 13, só o mapa 90.0 precisa descartar o fundo salvo em `mapView`. Nas versões 13 e posteriores a leitura permanece intacta. O percurso de teste inclui salvar pelo menu, reiniciar e escolher Continue.

As [provas por edição](../../../Aqui/provas-gen1-4/ia3/campanha-lunar/README.md) distinguem os trechos feitos por controle das preparações de cenário. A distribuição do Pages depende de uma publicação bem-sucedida após o merge.
