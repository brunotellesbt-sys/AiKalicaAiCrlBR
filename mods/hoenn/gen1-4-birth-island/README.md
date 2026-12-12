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

O gerador valida a origem por SHA-256, confere o espaço reservado e reaplica cada BPS para comparar todos os bytes. O player aplica o BPS sobre o #188 durante a montagem do Pages. As outras edições mantêm seus arquivos.

## Integração e compatibilidade de saves

O #190 já incorpora o #189. A distribuição autentica o #188, aplica um único patch por edição e verifica os [hashes das provas](provas.json) antes de substituir os dois arquivos. Os resultados do mGBA estão separados por edição. [Normal](Normal-integracao.json) · [Hard](Hard-integracao.json) · [Jogar e Baixar](../versions-validation/browser-gen1-4-atlas-campaign/browser-versions.json)

Em Oldale, uma distribuição pendente do Eon Ticket deixou de se perder quando o bolso está cheio. No teste, o jogador salvou ainda sem espaço, reabriu o jogo e tentou de novo. Ao liberar uma vaga, recebeu exatamente um bilhete. Uma bateria que já tinha o item manteve uma unidade. **Se a entrega já foi consumida na versão anterior sem o item, a correção não faz reposição automática.**

No navio da Galactic, as etapas 4, 5 e 6 ainda têm recompensas pendentes. A prova iniciou uma cópia da partida dos 19 recrutas na etapa 4 e preencheu o bolso de itens. A cada vaga liberada, Cyrus entregou a recompensa seguinte. Depois de cada SAVE e Continue, o teste visitou o cientista em uma cópia. Com seis insígnias de Hoenn, oito de Kanto e oito extras, nenhuma etapa deu o AuroraTicket. Com oito de Hoenn, oito de Kanto e zero extras, somente a etapa 7 deu o bilhete. A mesma regra valeu na partida histórica com a Galactic concluída.

O teste prepara a distribuição de Oldale, a capacidade dos bolsos, o início das recompensas, as posições e as insígnias em cópias temporárias. As conversas, as entregas e o salvamento ocorrem no jogo. Para repetir, use o bridge do mGBA da [prova de Deoxys](../../../Aqui/provas-gen1-4/ia4/deoxys/README.md) e as ROMs do #188.

```sh
for e in Normal Hard; do
    python Aqui/integracao-ia1-pos-166/entrega_bilhetes.py "$e" \
        "/tmp/campanha-v11/Pokemon-Journey-Gen1-4-$e.gba" \
        /tmp/bridge.so "/tmp/$e-integracao.json"
done
```
