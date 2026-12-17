# Guia das 24 insígnias · Gen 1–4

Abra **Start → seu nome**. Use **← ou →** para consultar cada posição. O número entre as setas identifica o quadro na página. O cartão mostra o líder, o local e **FALTA** ou **OK**. A ordem dos quadros não impõe uma ordem para os ginásios. **L** volta uma página. **R** e **Select** avançam. Trocar a página retorna à dica de navegação.

[ROMs prontas](../../../roms/README.md) · [Provas e saves](../../../Aqui/provas-gen1-4/ia4/guia-insignias/README.md) · [Hashes](manifest.json)

| Edição | Entrada do #266 | Saída | Atualização sobre o #266 |
| --- | --- | --- | --- |
| Normal | `b0607e50` | `78a573e4` | [Normal.bps](Normal.bps) |
| Hard | `148f29e7` | `0e728a35` | [Hard.bps](Hard.bps) |

## Integração

A [rotina Thumb](guia.s) reaproveita o byte 14 do cartão local. Os dois bits baixos guardam a página. Os demais guardam a posição de 1 a 8 ou zero para a dica. O leitor da página usa só os dois bits baixos. Para o estado, a rotina consulta o mesmo vetor temporário usado pelo contador. A seleção não é gravada na bateria.

O [montador](montar.py) insere três chamadas em `0x22FF8E` (entrada após o teste do cartão local), `0x22E8DC` (página) e `0x22E960` (faixa de consulta). O código e os textos ficam em `[0x4F3B90,0x4F3F03)`, logo depois da câmera do #265. Os primeiros 224 bytes são de código e constantes. Seguem 25 registros de 26 bytes e os dois estados. A montagem exige a área zerada e a base exata. Mudam 676 bytes em cada ROM. O [teste](../../../tools/hoenn/test_gen1_4_guia_insignias.py) delimita as alterações e testa a inversão do patch.

## Reproduzir a partir da raiz

O player usa o binário incluído. Os três comandos com `arm-none-eabi` e `cmp` conferem a compilação local com GNU Binutils.

```bash
set -eu
p=mods/hoenn/gen1-4-guia-insignias
tmp=$(mktemp -d)
arm-none-eabi-as -o "$tmp/guia.o" "$p/guia.s"
arm-none-eabi-objcopy -O binary -j .text "$tmp/guia.o" "$tmp/guia.bin"
cmp "$tmp/guia.bin" "$p/guia.bin"
(cd "$p" && sha256sum -c SHA256SUMS)
mkdir "$tmp/base"
rev=5d54a16ce79dee90d11c9dc1c850ad5559ba6f56
git cat-file -e "$rev^{commit}" || git fetch --depth=1 origin "$rev"
for ed in Normal Hard; do
    n=Pokemon-Journey-Gen1-4-$ed.gba
    git show "$rev:roms/$n" > "$tmp/base/$n"
done
python3 "$p/montar.py" "$tmp/base" "$tmp/par"
for file in manifest.json Normal.bps Hard.bps; do cmp "$p/$file" "$tmp/par/$file"; done
python3 -m unittest discover -s tools/hoenn -p test_gen1_4_guia_insignias.py -v
python3 tools/hoenn/gen1_4_downloads.py
```

A [sequência de montagem](../../../tools/hoenn/gen1_4_downloads.py) preserva as etapas anteriores para os testes históricos. Para publicar, siga o [procedimento do par](../../../roms/README.md#entrega-de-cada-pr).
