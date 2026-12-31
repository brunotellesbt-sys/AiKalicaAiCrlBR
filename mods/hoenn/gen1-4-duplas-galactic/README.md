# Gen 1–4 · Duplas da Galactic

Aplicar após [vistas-376](../gen1-4-vistas-376/README.md). O [manifesto](manifest.json) guarda os SHA-256 completos das bases, das saídas e dos BPS de ida e volta.

| Edição | Base | Saída | Aplicar | Reverter |
|---|---|---|---|---|
| Normal | `4fcd2d34` | `a8d264d8` | [Normal.bps](Normal.bps) | [Normal-volta.bps](Normal-volta.bps) |
| Hard | `ce377ee3` | `df8927e0` | [Hard.bps](Hard.bps) | [Hard-volta.bps](Hard-volta.bps) |

Na raiz, execute `python3 mods/hoenn/gen1-4-duplas-galactic/montar.py antes depois` com os dois arquivos `Pokemon-Journey-Gen1-4-*.gba` da base em `antes/`. O gerador recusa versões divergentes e testa a aplicação nos dois sentidos.

## Resultado e retorno

Depois de restaurar a equipe, as duas cenas comparavam `VAR_RESULT` com 1. Esse valor podia vir de uma verificação anterior. Cada cena agora chama `GetBattleOutcome`, como na batalha de Giratina. Somente a vitória segue para o `setvar` original. Na derrota, `HealPlayerParty` recupera a equipe e o próprio script de entrada em `0x3EDBF5` leva o jogador à prisão. A fase permanece 0 ou 1.

Os dois pontos de 11 bytes estão em `0x3EDDF6` e `0x3EDE65`. O script ocupa 19 bytes na reserva de 32 em `0x10D8A0`, depois da área da mochila do #380. A montagem verifica a assinatura da área anterior e o retorno desativado de `AttemptPlaceDecoration`.

## Personagens

O comando `removeobject` na transição não retirava personagens que ainda estavam fora da câmera. O filtro local de `JourneyGalacticObjectVisible` usa o ID de cada objeto da sala 83.21. A fase 0 oculta os parceiros até suas entradas. Na fase 1 saem Mars e Charon e Luffy aguarda sua cena. Da fase 2 à 6, os quatro comandantes ficam ocultos. Na fase 7 todos saem.

O [código Thumb](visibilidade.s) usa a origem `0x08175206`. Ao montar com `arm-none-eabi-as` e extrair a seção de texto em binário, somente os 24 bytes a partir de `0x40` e os 8 bytes a partir de `0x94` são copiados para `0x175246` e `0x17529A`. Os cinco intervalos estão no [registro de endereços](../../../tools/stability/addresses.json). Nenhum layout, evento de mapa, item ou estrutura de save foi realocado.

[Provas de campo](../../../Aqui/estabilidade-c/duplas/README.md) · [Regressão](../../../tools/hoenn/test_gen1_4_duplas_galactic.py)
