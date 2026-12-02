# Phione e a viagem à Battle Frontier nas duas Gen 1–4

Manaphy e Ditto podem deixar um ovo de Phione na creche da Rota 117. Em Dewford, quem tem pelo menos 18 insígnias e ainda precisa vencer a qualificatória pode usar a rede mundial para chegar à Frontier. Após a vitória, o capitão volta a consultar o S.S. Ticket, o título de Hoenn e o encontro com Scott.

## Arquivos do jogador

O player aplica um BPS da edição correspondente sobre a camada `pwt-arena-positions`. Play e Download recebem o mesmo GBA de 32 MiB. O artefato `five-verified-editions` do CI contém esses arquivos. O site recebe a atualização após o merge e o deploy. [Player](https://brunotellesbt-sys.github.io/AiKalicaAiCrlBR/) · [Manifesto da compilação](validation.json)

| Edição | SHA-256 do GBA integrado | Evidências de jogo |
| --- | --- | --- |
| Gen 1–4 Normal | `766ba3fb327bdee60172b973dbd7a36ec383470098923e206a088eddd2fa7a76` | [Capturas, saves e resultados](Normal.zip) |
| Gen 1–4 Hard | `0dd6f8bdac897b2d2a6db34ce6649ed769a96719afc419b5d62561d804d9ab8e` | [Capturas, saves e resultados](Hard.zip) |

## O que foi jogado nas duas edições

| Estado inicial | Resultado observado no mGBA 0.10.5 |
| --- | --- |
| Dewford com 17 insígnias | O capitão explicou as condições da primeira viagem regular e reabriu o menu. |
| Dewford com 18 e com 20, antes da vitória | O capitão ofereceu a qualificatória. A embarcação atravessou e o jogador desembarcou na Frontier em `(20, 71)`. SAVE e Continue a frio preservaram o destino. |
| Vitória na qualificatória, antes do título e de Scott | O capitão voltou a recusar a viagem. |
| Campeão com bilhete e Scott já encontrado | O capitão exibiu a mensagem do serviço regular. A travessia terminou na Frontier e o save reabriu na ilha. |
| Manaphy e Ditto, nas duas ordens de depósito | Quatro ovos eclodiram ao todo. Cada ovo passou por SAVE e Continue e o mesmo Phione permaneceu após reiniciar. |
| Phione e Ditto | Em cada edição, passaram mais de 4.096 passos sem ovo e a compatibilidade lida na ROM foi zero. |
| Câmara e creche em saves antigos | O jogador conseguiu sair da antiga câmara de Phione. Manaphy apareceu na sua câmara. Os pais permaneceram na creche quando um ovo pendente incompatível deixou de ser oferecido. A consulta AREA retornou zero marcadores de captura para Phione e um para Manaphy. |

Os três primeiros saves de Dewford vêm dos controles de insígnias da IA 2. Para os dois casos após a vitória, o emulador abriu baterias de campanha e posicionou o jogador inicialmente em Dewford. A conversa, o embarque e os retornos foram feitos com os controles. A creche começou com os pais preparados. A primeira viagem **local** pelo S.S. Tidal e as celas Galactic têm uma correção candidata própria no PR #135. [Baterias do porto](../frontier-qualifier-access/provas/) · [Correções de pós-jogo](../gen1-4-postgame-repairs/README.md)

## Reprodução

1. Em uma fonte privada com as camadas até `phione-egg`, compile e confira o ELF de partida `2cc73c08a44c42f866aab64a14894dd415ff3d9f353ad6a904483fbd42c3ae3f`. Este lote também reproduziu byte a byte os perfis Normal e Hard do PR #130 antes de alterar o porto.
2. Execute `python3 tools/hoenn/prepare_phione_frontier.py --source DIRETORIO` e recompile. O [registro da camada](source-marker.json) identifica o único script alterado e os hashes de entrada e saída. Confira o ELF, o GBA compilado e os perfis contra o [manifesto](validation.json). Use `python3 tools/hoenn/package_versions.py --source DIRETORIO --output PASTA_PRIVADA` para exportar as duas edições dessa fonte. Para gerar os BPS, use Floating IPS com `--create --bps-delta`, partindo das duas edições da arena.
3. Para repetir uma viagem, use `validate_phione_frontier_trip.py` com a fonte compilada, a biblioteca mGBA, a ROM, a bateria e uma saída privada. Selecione `--badges 17`, `18` ou `20` para os controles de Dewford. Use `--service after-win` com a bateria da qualificatória vencida e `--service regular` com a bateria de Slateport após Scott. Os relatórios registram o SHA-256 de cada bateria. [Validador](../../../tools/hoenn/validate_phione_frontier_trip.py)
4. Os casos `forward`, `reverse` e `negative` usam o [validador da creche](../../../tools/hoenn/validate_phione_daycare.py). Para verificar o player montado, execute `python3 tools/hoenn/run_versions_browser.py` e `python3 tools/hoenn/stage_pages.py --output DIRETORIO_VAZIO`. A montagem verifica os arquivos e as provas antes de exportar os dois GBAs.

## Atlas nas duas edições

Em ambas as ROMs, carregamos o save da chegada à Frontier com 18 insígnias, abrimos **Start → MAP**, alternamos o zoom com **R** e voltamos ao mesmo ponto. Os 13 blocos de terreno dos trechos H, J e K e os quatro conjuntos gráficos do Atlas coincidiram byte a byte com a revisão aprovada. O manifesto registra os endereços da nova compilação e os hashes das capturas. [Atlas completo](../atlas-route-pruning/mapa-HJK.png) · [Normal 1×](atlas-Normal-1x.png) · [Normal 2×](atlas-Normal-2x.png) · [Hard 1×](atlas-Hard-1x.png) · [Hard 2×](atlas-Hard-2x.png)
