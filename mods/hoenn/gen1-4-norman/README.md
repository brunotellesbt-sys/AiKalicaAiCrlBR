# Petalburg e Mossdeep · Gen 1–4 Normal e Hard

No retorno a Petalburg após derrotar Matt, Norman repetia a demonstração de Wally. Na casa de Steven, o texto da conversa aparecia com a sala vazia. As duas correções juntas alteram 30 bytes em cada edição. Os cenários, as tabelas de espécies e o formato do SAVE permanecem iguais.

[Antes e depois, comandos e baterias no mGBA](../../../Aqui/provas-ia2-gen1-4/campanha-v11/README.md)

## Montagem para a IA 1

Escolha uma linha conforme a ROM de entrada. Confira o SHA-256 completo no manifesto correspondente e aplique **um único BPS**. As saídas da tabela são candidatas de teste. A v12 dos pilotos de Surf do #194 ainda requer conciliação na fonte da campanha antes da publicação.

| Entrada | Normal | Hard | Saídas Normal e Hard | Manifesto |
| --- | --- | --- | --- | --- |
| #192, publicado pelo #193 | [54ca28c8](completa/Normal-apos-192.bps) | [ef22c538](completa/Hard-apos-192.bps) | `20f52f30` e `31bab679` | [completa](completa/validation.json) |
| #195 aplicado ao #192 | [38ece149](completa/Normal-apos-195.bps) | [48009a80](completa/Hard-apos-195.bps) | `1e20b778` e `bc621e74` | [oficina](completa/oficina.json) |
| #188, incluir bilhetes, Birth Island e correções dos dois personagens | [23529bf3](completa/Normal.bps) | [68e4007b](completa/Hard.bps) | `20f52f30` e `31bab679` | [completa](completa/validation.json) |
| #188, somente Norman para reproduzir as partidas intermediárias | [23529bf3](Normal.bps) | [68e4007b](Hard.bps) | `2456186a` e `88a881d0` | [isolada](validation.json) |

O programa [integrar.py](integrar.py) recebe uma pasta com `Normal.gba` e `Hard.gba` da [v11 do #188](../gen1-4-campaign-v11/validation.json). Recria os BPS em pasta temporária, reaplica cada um, confere os hashes e exige exatamente as mesmas 30 diferenças nas bases com e sem a oficina. Use Python 3.11 ou superior a partir da raiz do repositório. A pasta de saída deve existir e os arquivos de destino precisam estar livres.

```sh
mod=mods/hoenn/gen1-4-norman
mkdir -p /tmp/oficina /tmp/com-flannery
python3 "$mod/integrar.py" /tmp/v11 --saida /tmp/oficina
python3 "$mod/integrar.py" /tmp/v11 --saida /tmp/com-flannery --lavaridge
```

A segunda execução também confere a [paleta de Lavaridge do #196](../gen1-4-lavaridge/README.md). A oficina e o ginásio têm o #192 como entrada comum. O montador rejeita qualquer posição que ambos os lotes ou a correção desta pasta alterem. Os [hashes da composição](completa/lavaridge.json) começam por `ed2b7202` na Normal e `ea7caf1e` na Hard. A publicação fica com a IA 1.

## Por que Wally voltava

O tutorial termina com `VAR_PETALBURG_GYM_STATE` (`0x4085`) em 6. As antigas vitórias de Roxanne, Brawly, Wattson e Flannery ainda somavam uma unidade cada. O SAVE de cinco insígnias já tinha 8. Brawly e Flannery elevaram o estado para 9 e 10, sem a Balance Badge. No estado 10, Norman reiniciava a cena de Ralts.

[norman.py](norman.py) neutraliza o incremento nas quatro instruções `addvar`. Ao carregar o ginásio, `Journey_NormanReady` preserva os estados 0 e 1 do tutorial. Com a insígnia `0xB61`, usa o retorno nativo de Petalburg para o estado 7. Sem ela e com a etapa inicial concluída, volta a 6, inclusive nos saves afetados. O código nativo que consulta a disponibilidade de revanche continua no evento de transição. A bateria de 24 insígnias testou a revisita sem revanche. Falta observar uma revanche efetivamente agendada após a Liga.

No mGBA, `repeticao` e `norman` partem do mesmo `submarino/matt.sav` e mostram a diferença. `primeira` cobre a demonstração original e a Good Rod. `antiga` abre diretamente o interior de um SAVE com 7 indevido, pois a missão da rua ainda barra a entrada. `vencido` confirma a conservação do estado 7 com a insígnia. `brawly` e `flannery` repetem as respectivas vitórias desde o SAVE anterior e exigem que o estado de Norman fique intacto.

## Por que Steven sumia

O filtro adicional de presença exigia que o Centro Espacial ainda estivesse abaixo do estado 3. A visita em casa só começa depois de chegar a 3. O ajuste de um byte em `JourneyStoryObjectVisible` faz o script específico da casa seguir a visibilidade nativa pela flag `0x3C7`. Antes de aplicar o ajuste, o programa valida a comparação, o ponteiro do script e a rotina de retorno. Os scripts dos demais locais continuam com as condições anteriores.

Os controles `casa-antes`, `invisivel`, `casa` e `casa-depois` registram a entrada pela porta, o ID local 1, o gráfico 134, a posição e o estado de presença. A cena com o personagem visível também foi reaberta em `visita` com a oficina e em `steven` com o ginásio de Flannery. Os saves usados já continham Dive. A cena confirmou a manutenção de uma unidade.
