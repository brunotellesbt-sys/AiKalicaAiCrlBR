# IA 6 · Acesso inicial aos duelos entre regiões

O primeiro lote do cronograma do #166 verificou os quatro destinos do terceiro rival e cruzou os 166 interiores da IA 6 com os mapas das duas ROMs públicas. A proposta de travas por insígnia do #165 usa esses resultados para escolher pontos que o jogador pode alcançar sem depender dos próprios desafios. [Cronograma da IA 6](../../PLANO-SEIS-IAS-GEN1-4.md#cronograma-revisado-após-o-pr-165) · [Roteiro do terceiro rival](../../roteiros-gen1-4/README.md#capítulo-do-terceiro-rival-entre-regiões)

## Balsa e chão acessível

No RetroArch 1.20.0 com núcleo mGBA 0.10.5, concluímos dois circuitos por edição, com texto FAST e fast-forward nativo. Os bancos de insígnias de Kanto, Hoenn e extras estavam zerados na abertura e após os deslocamentos. A partida de teste é o save antigo da Rota 1. Posicionamos o jogador uma vez no Continue, em Vermilion ou Slateport, para isolar o acesso pelos portos. A partir daí, todas as viagens, desembarques, deslocamentos e retornos usaram os controles. Os pontos de partida representam os dois lados da rede de balsas. O percurso da casa inicial até o primeiro porto em cada abertura permanece por testar. [Save-base](../saves/normal-rota1.sav) · [Posições, quadros, controles e hashes](balsas-e-acessos.json)

- **Partida em Vermilion.** Slateport, One Island, Lavender, Vermilion.
- **Partida em Slateport.** Lavender, One Island, Vermilion, Slateport.

| Destino | Mapa externo efetivo | Casa alcançada a pé |
| --- | --- | --- |
| Vermilion | `VermilionCity_Frlg` | (24, 32) |
| Slateport | `SlateportCity` | (26, 14) |
| One Island | `OneIsland_TreasureBeach_Frlg` | (26, 6) |
| Lavender | `JourneyRoute12Shipyard` | (13, 42) |

As coordenadas são locais, com origem em zero. São pontos de referência para posicionar o duelo, sujeitos à escolha da casa do ator e à verificação de passagem com o ator presente. Duas casas que a triagem estática aceitou, (26, 7) em One Island e (25, 32) em Vermilion, falharam no passo testado pelo controle. Em Lavender, o desembarque leva ao estaleiro da Rota 12. Isso permite planejar a batalha em terra antes da futura gruta. [Capturas dos quatro destinos nas duas edições](quatro-acessos.png)

A prova cobre **16 viagens e 16 visitas às casas propostas**, quatro de cada por circuito. Nenhuma trava nova estava instalada. Os marcos 7, 11, 15 e 18 seguem como proposta até verificar se uma partida de Kanto e outra de Hoenn conseguem chegar a um primeiro terminal em tempo e se as pistas direcionam a um local pendente. O ator precisa liberar o caminho depois da luta. A validação posterior deve incluir derrota, tentativa seguinte, revisão de sinais de bloqueio e Continue com a vitória preservada.

| Edição do Pages | SHA-256 |
| --- | --- |
| Normal | `bb152f6414d0deb4bf235e376fac3f9fc8fb898f62afd7869da724d011fe57da` |
| Hard | `b2b30bdf5003f66ac2a8b6cd7eb5090b600ebbfc6b479fd060c9a96fa54c9be5` |

Os dois downloads foram comparados com o [manifesto do Pages](https://brunotellesbt-sys.github.io/AiKalicaAiCrlBR/games/versions.json) e com o [manifesto da campanha](../../../mods/hoenn/gen1-4-atlas-campaign/validation.json).

## Interior e Good Rod

Os 166 IDs da fila têm grupo e número resolvidos pelo ELF da candidata comum. Nas duas ROMs dos hashes acima, as dimensões, a grade e a contagem de warps cadastrados coincidem para todos os 166. A planilha registra esses campos como base para cruzar provas antigas. Os acessos, as missões e o retorno por controles permanecem como verificações da fila. A sala de batalha do Battle Tent de Verdanturf é o único ID desse lote sem warp fixo cadastrado. Para ela, seguir o fluxo do desafio e conferir o retorno previsto pelo evento. [Matriz dos 166 interiores](interiores.tsv) · [Fila do #163](../../redistribuicao-mapas-gen1-4.tsv) · [ELF da campanha conjunta](../../../mods/hoenn/gen1-4-joint/README.md)

Os scripts compilados ainda têm dois doadores originais de Good Rod: o pescador da Rota 118 e o irmão do Fishing Guru em Fuchsia. Os dois partem de flags próprias. A entrega inicial pelo pai deve reconhecer uma vara na mochila ou no PC e os saves que já a obtiveram com um desses doadores. Os dois pescadores precisam reconhecer a entrega do pai. O papel de pai em uma abertura pode exigir um ponto de conversa específico, pois a família varia por residência. A implantação e os testes de entrega em partidas novas e antigas continuam na frente da IA 6. [Regras do pacote da família](../../../tools/hoenn/prepare_family.py) · [Itens antecipados e tentativa após bolsa cheia](../../../mods/hoenn/EARLY-STORY-TOOLS.md)

Passaram 21 testes locais dos contratos existentes de travas, itens iniciais e família no pós-jogo, nos módulos `test_badge_story_gates.py`, `test_early_story_tools.py` e `test_family_postgame.py`.
