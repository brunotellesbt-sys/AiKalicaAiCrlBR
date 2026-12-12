# Deoxys em Birth Island · Gen 1–4

Esta correção é um delta sobre a [campanha v11 do #188](../gen1-4-campaign-v11/README.md). Ele já inclui a correção do [Eon Ticket do #189](../gen1-4-eon-ticket/README.md). Use apenas o BPS da mesma edição numa cópia da ROM e mantenha uma cópia da bateria `.sav`. Use **Continue** no menu do jogo. Um estado instantâneo do emulador pode carregar scripts da versão anterior.

| Edição | Entrada do #188 | Saída | BPS |
| --- | --- | --- | --- |
| Normal | `23529bf3` | `a9f9812d` | [Normal](Pokemon-Journey-Gen1-4-Normal.bps) |
| Hard | `68e4007b` | `9ff986b9` | [Hard](Pokemon-Journey-Gen1-4-Hard.bps) |

[SHA-256 completos](manifest.json) · [Provas no mGBA](../../../Aqui/provas-gen1-4/ia4/deoxys/README.md) · [Mapas e compatibilidade](../../../docs/design/ia4-birth-island-gen1-4.md)

## Como encontrar Deoxys

1. Conclua o navio da Galactic e vença os oito ginásios de Hoenn e os oito de Kanto. Os oito extras são opcionais para o evento.
2. Pegue o S.S. Ticket com a mãe após a Liga. No térreo do Centro Espacial de Mossdeep, fale com o cientista do canto superior esquerdo. Aceite enviar o sinal de volta para receber o AuroraTicket.
3. Leve os dois bilhetes ao porto de Lilycove. Em Birth Island, resolva o enigma do triângulo para enfrentar Deoxys no nível 30.

A captura vale para as duas versões de Birth Island. Uma captura antiga em Rusturf também conta. A atualização conserva os Pokémon da equipe e do PC, inclusive se a partida já tinha duas cópias. Se você salvou dentro da câmara antiga, saia pela abertura ao norte.

## Gerar os patches

Coloque `Pokemon-Journey-Gen1-4-Normal.gba` e `Pokemon-Journey-Gen1-4-Hard.gba` do #188 em um diretório de entrada. Na raiz do repositório, execute os comandos abaixo com diretórios de trabalho separados.

```sh
p=mods/hoenn/gen1-4-birth-island
python "$p/birth_island.py" /tmp/campanha-v11 /tmp/birth-island
cmp "$p/manifest.json" /tmp/birth-island/manifest.json
for e in Normal Hard; do
    name=Pokemon-Journey-Gen1-4-$e.bps
    cmp "$p/$name" "/tmp/birth-island/$name"
done
```

O gerador valida a origem por SHA-256, confere o espaço reservado e reaplica cada BPS para comparar todos os bytes. A IA 1 integra a próxima distribuição. Este delta não altera o player nem as outras edições.
