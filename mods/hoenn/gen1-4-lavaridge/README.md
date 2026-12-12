# Lavaridge · Gen 1–4 Normal e Hard

A plataforma de Flannery ficou vermelha sobre um piso cinza. Os poços têm um aro dourado e as divisórias ficam mais escuras no subsolo. Os dois andares mantêm o vapor, os treinadores, os saltos e as saídas. [Comparação no mGBA](../../../docs/design/ia4-lavaridge-gen1-4.md) · [Provas por edição](../../../Aqui/provas-gen1-4/ia4/ginasios/revisao/README.md)

## Escolha um único BPS

Confira os oito primeiros caracteres do SHA-256 da sua ROM. Faça uma cópia da ROM e da bateria `.sav`. Aplique o BPS correspondente e use **Continue** no jogo. Estados instantâneos do emulador podem restaurar os gráficos e scripts da versão antiga.

| Edição | Base da publicação #193 com o #192 | Base do #191 | Resultado |
| --- | --- | --- | --- |
| Normal | [54ca28c8](Normal-apos-192.bps) | [a9f9812d](Normal-apos-191.bps) | `5cf11160` |
| Hard | [ef22c538](Hard-apos-192.bps) | [9ff986b9](Hard-apos-191.bps) | `b8483ae7` |

O arquivo de 225 bytes para a publicação do #193 muda somente o ginásio. O de 372 bytes para o #191 inclui a [reposição do Eon Ticket do #192](../gen1-4-eon-ticket/README.md). Os dois produzem o mesmo arquivo final por edição. [SHA-256 completos](manifest.json)

## Reprodução a partir do #191

Coloque as duas ROMs do #191 em `/tmp/birth-island`, com os nomes `Pokemon-Journey-Gen1-4-Normal.gba` e `Pokemon-Journey-Gen1-4-Hard.gba`. Na raiz do repositório, execute o montador com Python 3.11 ou mais recente.

```sh
python mods/hoenn/gen1-4-lavaridge/lavaridge.py /tmp/birth-island /tmp/lavaridge
cmp /tmp/lavaridge/manifest.json mods/hoenn/gen1-4-lavaridge/manifest.json
```

O montador autentica a entrada e o BPS do #192. Depois de aplicar a mudança visual, verifica a reconstrução byte a byte pelos dois caminhos. A publicação no site e a combinação com outras candidatas estão a cargo da IA 1.

A comparação com a [oficina de Lavender do #195](../gen1-4-lavender-workshop/README.md) usou a mesma base do #193 em duas cópias independentes por edição. Os 91 bytes alterados em Lavaridge e os 84 bytes da oficina têm endereços distintos. Cada BPS exige a entrada indicada na tabela. A montagem conjunta ainda precisa de validação própria.
