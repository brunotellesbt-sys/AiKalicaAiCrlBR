# Arquivo técnico da IA 3 · Ensaio do braço sul

O [par distribuído](../../../../../../roms/README.md) usa a outra solução. Esta pasta reproduz apenas o [experimento](../README.md) da IA 3 sobre a base #263. O instalador exige a base exata. Manter os resultados em pasta temporária separada dos downloads.

| Edição | Entrada do #263 | Saída | Reversão |
| --- | --- | --- | --- |
| Normal | e7c3529b | 78333025 | Normal-263.bps |
| Hard | 44e00b19 | a537fb50 | Hard-263.bps |

## Reprodução isolada

Na raiz do repositório, com Python 3.12, ARM GCC 14.2.1 e Binutils ARM 2.40, gerar o ensaio em uma pasta nova. Para conferir as provas sem gerar arquivos, seguir o [teste do arquivo histórico](../README.md#como-conferir-os-dois-conjuntos-de-provas).

```sh
set -eu
tmp=$(mktemp -d)
rev=6f0f42efeef7ab0c195eb469abec7c0e2ad5a392
git cat-file -e "$rev^{commit}" || git fetch --depth=1 origin "$rev"
for ed in Normal Hard
do
  name="Pokemon-Journey-Gen1-4-$ed.gba"
  git show "$rev:roms/$name" > "$tmp/$name"
done
pack=Aqui/provas-gen1-4/ia3/rota114/braco/prototipo
python3 "$pack/montar.py" "$tmp" "$tmp/build"
for item in Normal.bps Hard.bps Normal-263.bps Hard-263.bps manifest.json
do
  cmp "$pack/$item" "$tmp/build/$item"
done
(cd "$pack" && sha256sum -c SHA256SUMS)
```

## Limites e compatibilidade

- O grupo 96 mantém os sete cabeçalhos e recebe 96.7, layout 1834. A tabela nova começa em 0x4E6420. O índice 1834 em 0x4DF3F0 coincidia com um destino de porta de 96.6. O montador exige uma referência única e transfere os oito bytes intactos antes de usar o índice. Preserva os demais endereços de cabeçalhos.
- Dados novos em [0x4E5E50, 0x4E6BBC) da reserva já liberada. Os 533 retângulos do mar e os quatro blocos gráficos do Atlas permanecem iguais. A tabela local passou de 149 para 150 entradas. O novo mapa usa pontos a partir de 0x9E9D00 na cópia aposentada. A tabela ativa continua em 0x4E24C8. O montador confere as referências e rejeita ponteiros para a faixa reaproveitada.
- O mapa local herda o dono de encontros da Rota 114. A ligação sul usa deslocamento −17 e a volta +17. Não aumentar a largura de Sea211 nem combinar as tentativas dos PRs #259 e #262.
- O Continue chama 0x4F3900 e encadeia 0x4F3700. A rotina de 268 bytes só trata a janela antiga no oeste de 0.29 e ao norte de 92.74. Preserva versão 13, coordenadas, modo e demais campos. Não há rotina de canto em 0x4F3B00 nesta montagem. O ELF temporário pertence somente à rotina Thumb. As ROMs são deltas BPS sobre os binários da campanha.
- Para recuperar imagens históricas, use `parent(rom, ed)` desta camada até o #263 e depois o `parent` do estojo até o #257. Os relatórios anteriores permanecem vinculados às suas imagens originais.
