# Gráfico 0x117 · Caso 13 do alerta #234

A etapa seguinte, [chamada do rival](../gen1-4-chamada-portos/README.md), preserva os 2.560 bytes corrigidos no #240. As somas desta página identificam a entrada dessa etapa.

A Normal e a Hard da [pasta de downloads](../../../roms/README.md) já incluem a correção. Guarde uma cópia do `.sav`, atualize o GBA e carregue pelo **Continue**. Para atualizar uma ROM do #230 por BPS, escolha a edição da mesma linha.

| Edição | SHA-256 da entrada, início | SHA-256 da saída |
| --- | --- | --- |
| [Normal](Normal.bps) | `9b53fa78` | `303155631404731b2275df0308654c7da0e5627c9d758987b3dd1e551b89816e` |
| [Hard](Hard.bps) | `968917b6` | `1e27b76eb2eb0bb5c3d7551f62c512a9c86fb144d8a9becc9c2c4c07353ebfe2` |

[Manifesto](manifest.json) · [Comparação no mGBA](../../../Aqui/alerta-visual-234/ia1/README.md) · [Etapa anterior](../gen1-4-golpes-manuais/README.md)

## Origem do recorte

O gráfico `0x117` aponta para a ficha em `0x5663F4` e para dez entradas em `0x56C158`. Cada entrada espera uma pose de 16 × 32 pixels com 256 bytes. O jogo recebia uma faixa horizontal de 160 × 32 armazenada por linhas de blocos. Os dois primeiros quadros eram transparentes. O perfil mostrava partes de várias cabeças. A alteração de [quadros.py](quadros.py) reúne as quatro faixas de 16 × 8 de cada pose. O endereço da primeira faixa de cada linha é `0x632354 + 640 * linha + 64 * pose`.

A transformação só permuta os 40 blocos de 64 bytes entre `0x632354` e `0x632D54` (fim exclusivo). O teste inverte a ordem e exige a ROM completa do #230. Mudar um ponteiro ou repetir a aplicação causa erro. A montagem do player aplica este BPS após os golpes, confere a transformação direta e compara com a raiz de `roms/`. Se a folha for recompilada, conferir o agrupamento por pose no gerador antes de aplicar qualquer patch. O corretor exige a folha defeituosa exata.

## Repetir a montagem com Python 3.11 ou superior

Na raiz do repositório, com o histórico disponível, use uma pasta temporária. Conserve `base230` para os ensaios no emulador.

```bash
set -eu
m=mods/hoenn/gen1-4-npc-117
d=$(mktemp -d)
base230=$d/base230
mkdir "$base230"
for ed in Normal Hard
do
    nome=Pokemon-Journey-Gen1-4-$ed.gba
    git show "be0aa393fb14dea6fbededd3822d65de3f6f2b91:roms/$nome" > "$base230/$nome"
done
python3 -B "$m/quadros.py" "$base230" "$d/resultado"
cmp "$m/manifest.json" "$d/resultado/manifest.json"
for ed in Normal Hard
do
    nome=Pokemon-Journey-Gen1-4-$ed.gba
    cmp "roms/$nome" "$d/resultado/$nome"
    cmp "$m/$ed.bps" "$d/resultado/$ed.bps"
done
python3 -B tools/hoenn/test_gen1_4_npc_117.py
python3 -B tools/hoenn/gen1_4_downloads.py
```
