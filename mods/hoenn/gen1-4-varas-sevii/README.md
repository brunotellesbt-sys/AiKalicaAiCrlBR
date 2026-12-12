# Gen 1–4 · Pesca e casas de Sevii sobre o Surf v12

A campanha reúne as [varas do #204](../gen1-4-varas/README.md) e as [casas do #206](../gen1-4-sevii-homes/README.md) na [v12 do #205](../gen1-4-surf-v12/README.md). Quem usa a distribuição atualizada do [player](https://brunotellesbt-sys.github.io/AiKalicaAiCrlBR/) já recebe as duas correções. Para atualizar uma cópia local do #205, confira a entrada no [manifesto](manifest.json) e use somente o BPS da sua edição.

| BPS | Entrada do #205 | SHA-256 do resultado |
| --- | --- | --- |
| [Normal](Normal.bps) | `49eeadd5…` | `03ff6b09761377b9cabb92402a733b8ec349f25430c85e170d7f44bf722ab29e` |
| [Hard](Hard.bps) | `86ac1d6a…` | `c2326a1d85ec7b32cb9f8753e23f46405cbe4e9fed4ae0f19ee88228f30381d9` |

## Como retomar

Faça uma cópia do arquivo `.sav`. Abra **Continue** no jogo e salve pelo menu. Evite recuperar um estado instantâneo de outra versão do emulador.

- **Old Rod e Super Rod.** Se a vara já estiver na bolsa ou no PC, o pescador da outra região segue o diálogo de quem já a entregou. As duplicatas de partidas antigas permanecem. A Good Rod já tinha entrega única.
- **Sevii.** Ao voltar à casa da família em qualquer uma das sete ilhas, desça para sair. Se o save antigo estiver na ponta direita do tapete, dê um passo à esquerda e desça. A próxima entrada pela rua já usa o centro.

## Provas

O [montador](build.py) reproduz os 212 bytes alterados pelo #204 e rejeita qualquer endereço em comum com os recortes do #205. Em seguida aplica as 14 coordenadas do #206 e compara o resultado com a montagem independente da IA 6. O BPS final altera 226 bytes do #205 em cada edição. O Atlas e as tabelas da Pokédex permanecem iguais.

| Ensaio por edição | Resultado | Dados |
| --- | --- | --- |
| Entrega de varas | Seis pares de visitas, alternando a região inicial. Uma unidade após o segundo pescador. Conferidos o PC, a bolsa cheia, a duplicata antiga e o registro de entrega. | [Normal](native/Normal.json) · [Hard](native/Hard.json) |
| Pesca após a entrega | Azurill em Dewford, Cloyster na Rota 118 e Wailord na Rota 12. As três capturas persistiram após Continue. | [18 saves de entrega e pesca](native/saves.zip) |
| Entrada e saída das casas | Sete ilhas e Viridian como controle. Retomada na posição antiga e bloqueio anterior à escolha do inicial em One Island. | [Provas da IA 6 na mesma ROM](../../../Aqui/ia6-kanto/quatro-aberturas/README.md) |
| Migração de Surf desde o #200 | Três percursos, 280 passos, 12 travessias e sete barreiras. Os 872 bytes de progresso conferidos foram preservados. | [Trajetos](native/percursos.json) · [12 saves de Surf](native/surf.zip) |

## Reprodução

Na raiz, use Python 3.11, Pillow e a ponte do mGBA. Defina `BASE200` e `BASE205` com as pastas dos dois pares de GBAs originais. As partidas de pesca usam cópias com posições, atalhos e itens de teste preparados. As ações usam os comandos do jogo, texto FAST e avanço sem espera entre quadros. O relógio do emulador e o sorteio podem alterar os saves e o número de lançamentos.

```sh
set -eu
tmp=$(mktemp -d)
mod=mods/hoenn/gen1-4-varas-sevii
testes=Aqui/ia5-camaras-e-treino/varas
python3 "$mod/build.py" "$BASE200" "$tmp/roms"
cmp "$mod/manifest.json" "$tmp/roms/manifest.json"
cc -O2 -fPIC -shared tools/rom_hacks/mgba_bridge.c -o "$tmp/mgba.so" -lmgba
for ed in Normal Hard; do
    cmp "$mod/$ed.bps" "$tmp/roms/$ed.bps"
    python3 "$testes/testar_varas.py" "$tmp/mgba.so" "$ed" \
        "$BASE205/Pokemon-Journey-Gen1-4-$ed.gba" "$tmp/pesca" --v12
done
python3 mods/hoenn/gen1-4-surf-v12/surf.py "$BASE200" "$tmp/roms" "$tmp/mgba.so" "$tmp/surf" --varas-sevii
python3 "$testes/conferir.py"
python3 Aqui/ia6-kanto/quatro-aberturas/conferir.py
```
