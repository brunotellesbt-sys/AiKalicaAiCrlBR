# Montagem da foz da Rota 114 · Gen 1–4

Aplique esta etapa sobre o [recuo de Cinnabar](../gen1-4-recuo/README.md) do #257. Os pilotos dos PRs #259 e #262 ficaram arquivados. Os [dois arquivos em roms/](../../../roms/README.md) já incluem a foz. Para jogar, guarde uma cópia da bateria e escolha Continue. Um estado instantâneo do emulador contém o terreno antigo.

| Edição | Base | SHA-256 do arquivo desta etapa | Retorno à base |
| --- | --- | --- | --- |
| [Normal](Normal.bps) | `29009035` | `239e18a34c749081dfe246a8247e70996bc34e95999a6aafa95d83fc350675ac` | [BPS inverso](Normal-volta.bps) |
| [Hard](Hard.bps) | `10b0f95a` | `b39606147d7cc74e4f0eba5b5d4d528715ae1eeb86bc422edf2c61f48fdcc975` | [BPS inverso](Hard-volta.bps) |

[Manifesto de hashes e intervalos escritos](manifest.json) · [Percursos, imagens e limites](../../../Aqui/provas-ia2-gen1-4/foz/README.md) · [Testes](../../../tools/hoenn/test_gen1_4_foz.py)

## Geografia

A margem da Rota 114 em x=0, y=17–18 dá acesso à nova foz. A saída ao sul do canal liga x=2–5 da fileira 0 de 92.69. As duas salas novas usam os mesmos bancos gráficos da margem. Os retângulos abaixo se encaixam no espaço entre os vizinhos e não sobrepõem os 533 retângulos marítimos. As salas locais herdam o nome e a tabela de encontros da Rota 114. Os traçados e índices marítimos existentes permanecem intactos.

| Mapa | Layout | Origem em casas | Dimensões | Conexões |
| --- | ---: | --- | --- | --- |
| 96.7 | 1834 | (112,553) | 63 × 32 | Leste com 0.29, sul com 96.8 |
| 96.8 | 1835 | (128,585) | 7 × 31 | Norte com 96.7, sul com 92.69 |

O [marcador](gps.s) segue a curva do rio na faixa aprovada do Atlas. Trata-se da projeção local dos dois mapas. Uma casa física não corresponde a um pixel individual. O marcador atravessa três pixels azuis entre o rio e o recife. O ponto de transição na margem usa (16,76). A arte em ambos os níveis de zoom foi preservada. A Rota 115 e Sea211 mantêm suas grades, tabelas e saídas originais.

## Dados e saves

- A praia lunar transferiu os registros de pontos para `0x4E24C8`. O montador confere os seis ponteiros ativos e a igualdade da tabela desativada com a cópia antes de reutilizar parte dela. A nova grade ocupa `[0x9E6FE8,0x9E815A)`. Os cabeçalhos, grupo, encontros e conexões estão em `[0x9E8700,0x9E8866)`. Os cinco consumidores passam a apontar para a tabela de layouts em `[0x9E8B00,0x9EA7AC)`, com os 1.833 registros anteriores e os dois novos. O montador recusa sobreposição entre escritas. A antiga tabela de layouts em `0x1505010` ficou intacta.
- [Continue](continuar.c) usa `[0x4F3900,0x4F3A28)` e encadeia a entrada de Cinnabar em `0x4F3700`. Na janela de 15 × 14, troca apenas as seis pedras antigas e preenche os espaços antes indefinidos que agora pertencem às duas salas. A versão permanece v13. A chamada do Atlas em `0x17AF96` usa `[0x4F3B00,0x4F3B4C)`.
- A montagem do player aplica o BPS sobre o #257 e exige igualdade com a ROM da pasta. A verificação inversa recupera o #257 byte a byte para os testes históricos. Esta etapa não altera Gen 1–9 ou TESTE.

## Reproduzir os arquivos

Na raiz do clone, usar Python 3, ARM GCC 14.2.1 e Binutils 2.40. A base é o par da main após o #262, idêntico ao #257.

```bash
set -eu
h=mods/hoenn/gen1-4-foz
tmp=$(mktemp -d)
mkdir "$tmp/base"
rev=f039cca64e493d93d37dc230c6dbcdccc4d2751f
git cat-file -e "$rev^{commit}" || git fetch --depth=1 origin "$rev"
for ed in Normal Hard; do
    n=Pokemon-Journey-Gen1-4-$ed.gba
    git show "$rev:roms/$n" > "$tmp/base/$n"
done
python3 "$h/montar.py" "$tmp/base" "$tmp/resultado"
for f in "$tmp/resultado/"*; do
    case "$f" in
        *.gba) cmp "$f" "roms/$(basename "$f")" ;;
        *) cmp "$f" "$h/$(basename "$f")" ;;
    esac
done
python3 tools/hoenn/gen1_4_downloads.py
```
