# Gen 1–4 · Foz da Rota 114

Camada posterior ao [estojo do #263](../gen1-4-estojo/README.md). A entrada da Rota 114 fica em (0,18). O recife de (0,17) e a pedra à frente permanecem inteiros. A curva de 22 × 31 liga o rio a três casas na face norte de 92.74. Veja os [percursos e capturas](../../../Aqui/provas-gen1-4/ia3/rota114/braco/README.md).

| Edição | Entrada do #263 | Saída | Reversão |
| --- | --- | --- | --- |
| Normal | e7c3529b | 78333025 | Normal-263.bps |
| Hard | 44e00b19 | a537fb50 | Hard-263.bps |

## Reprodução

Na raiz, com Python 3.12, arm-none-eabi-gcc 14.2.1 e binutils ARM no PATH, use uma pasta de saída nova. O montador exige as imagens exatas do #263. A montagem do player usa os BPS, refaz a receita e verifica o código Thumb com os hashes do [manifesto](manifest.json).

```sh
set -eu
tmp=$(mktemp -d)
for ed in Normal Hard
do
  name="Pokemon-Journey-Gen1-4-$ed.gba"
  git show "6f0f42ef:roms/$name" > "$tmp/$name"
done
pack=mods/hoenn/gen1-4-foz
python3 "$pack/montar.py" "$tmp" "$tmp/build"
for item in Normal.bps Hard.bps Normal-263.bps Hard-263.bps manifest.json
do
  cmp "$pack/$item" "$tmp/build/$item"
done
for ed in Normal Hard
do
  name="Pokemon-Journey-Gen1-4-$ed.gba"
  cmp "roms/$name" "$tmp/build/$name"
done
(cd "$pack" && sha256sum -c SHA256SUMS)
python3 -m unittest discover -s tools/hoenn -p 'test_foz_114.py' -v
```

## Limites e compatibilidade

- O grupo 96 mantém os sete cabeçalhos e recebe 96.7, layout 1834. A tabela nova começa em 0x4E6420. O índice 1834 em 0x4DF3F0 coincidia com um destino de porta de 96.6. O montador exige uma referência única e transfere os oito bytes intactos antes de usar o índice. Preserva os demais endereços de cabeçalhos.
- Dados novos em [0x4E5E50, 0x4E6BBC) da reserva já liberada. Os 533 retângulos do mar e os quatro blocos gráficos do Atlas permanecem iguais. A tabela local passou de 149 para 150 entradas. O novo mapa usa pontos a partir de 0x9E9D00 na cópia aposentada. A tabela ativa continua em 0x4E24C8. O montador confere as referências e rejeita ponteiros para a faixa reaproveitada.
- O mapa local herda o dono de encontros da Rota 114. A ligação sul usa deslocamento −17 e a volta +17. Não aumentar a largura de Sea211 nem combinar as tentativas dos PRs #259 e #262.
- O Continue chama 0x4F3900 e encadeia 0x4F3700. A rotina de 268 bytes só trata a janela antiga no oeste de 0.29 e ao norte de 92.74. Preserva versão 13, coordenadas, modo e demais campos. Não há rotina de canto em 0x4F3B00 nesta montagem. O ELF temporário pertence somente à rotina Thumb. As ROMs são deltas BPS sobre os binários da campanha.
- Para recuperar imagens históricas, use `parent(rom, ed)` desta camada até o #263 e depois o `parent` do estojo até o #257. Os relatórios anteriores permanecem vinculados às suas imagens originais.
