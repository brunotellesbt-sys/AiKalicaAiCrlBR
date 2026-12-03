# IA 6 · Campanha, pendências e revisão do Atlas

Em 3 de dezembro de 2026, a campanha Gen 1–4 Normal tinha 24 insígnias, os títulos de Kanto e Hoenn e as quatro capturas da Creation Cave confirmadas após Continue. A pendência que afeta a narrativa é a troca de protagonista registrada entre dois saves da mesma campanha. A revisão adicional das rotas foi encerrada a pedido do autor. A referência deste relatório é a branch principal em `c6a963d`. [Diário e saves](README.md) · [Divisão entre as seis IAs](../PLANO-SEIS-IAS-GEN1-4.md)

## Campanha e velocidade

| Marco | Evidência disponível |
| --- | --- |
| Qualificatória da Frontier | O save registra 22 insígnias, quatro vitórias contra Eren, quatro contra Luffy e a qualificatória vencida. [Bateria](saves/normal-frontier-qualificatoria.sav) |
| Galactic e Ligas | Após os 19 recrutas, foram registrados o desfecho da Galactic e os três itens. A mesma campanha chegou a 24 insígnias e aos dois títulos. As baterias reabriram em sessões novas do mGBA. [Resultados](marco-final.json) · [PR #139](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/pull/139) |
| Creation Cave | Na Normal integrada, Dialga ficou na equipe. Palkia, Giratina e Arceus ficaram na primeira caixa do PC. O Continue preservou as quatro capturas. [Bateria final](saves/normal-creation-arceus.sav) · [PR #142](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/pull/142) |
| Avanço rápido | Nos mesmos 240 quadros da abertura, selecionar 4× reduziu o tempo de cerca de 4,00 s para 1,05 s nas duas edições. Na caminhada de Pallet, a mediana da Normal caiu de 4,00 s para 1,11 s. Na fala de Oak, selecionar FAST reduziu a espera de 213 para 54 quadros. [Medições](medicoes.json) |

Usei teletransporte, cura, ajuda nos combates e preparação de alguns eventos da história. A ida à Creation Cave também usou teletransporte e quatro Master Balls acrescentadas à bolsa. Os saves comprovam os resultados gravados. O percurso natural até alguns marcos, entre eles Norman e os eventos anteriores ao resgate de Sootopolis, continua por validar. [Atalhos registrados no diário](README.md)

## O que falta da IA 6

1. **Identificar quando Red passa a Brendan.** A IA 5 conferiu a escolha do personagem e a função usada pelos rivais. Ambas identificam Red na qualificatória, com 22 insígnias, e Brendan no próximo save publicado, no navio após os 19 recrutas, com 23. O ID do treinador e a identidade individual do Blastoise coincidem nos dois saves. O evento responsável e a influência dos atalhos seguem em aberto. Essa divergência importa para as falas e para a distribuição dos três rivais. [Diagnóstico do PR #143](../IA5-POKEDEX-E-FRONTIER.md) · [Save do navio](saves/normal-navio-19-recrutas.sav)
2. **Fechar a comparação de ritmo com a Hard da IA 2.** Eren foi observado com uma insígnia na Rota 4. Para o primeiro Luffy na Rota 106, a IA 2 usou a mesma bateria de origem Hard nas duas edições. Falta o confronto equivalente com a equipe própria da Normal, disponível depois de Misty, e a comparação por marco entre o momento de liberação dos viajantes e o momento em que cada campanha os enfrentou. [Save depois de Misty](saves/normal-insignia-de-misty.sav) · [Diário da Hard](../IA2-DIARIO-GEN1-4.md)
3. **Concluir a revisão narrativa com o autor.** A tabela que distribui os três rivais entre quatro protagonistas já está escrita. A sobreposição de duas falas de Oak e a instrução repetida no caminhão estão registradas. O capítulo de Porygon e Arceus aguarda aprovação para implementação. A bateria da Creation Cave já permite testar a condição de Arceus capturado caso o capítulo seja aprovado. [Tabela de rivais](../roteiros-gen1-4/README.md) · [Roteiro de Arceus](../roteiros-gen1-4/arceus.md)

## O que os PRs do mapa entregaram

| PR integrado | Resultado |
| --- | --- |
| [#117](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/pull/117) | Corrigiu os encontros terrestres em sete ilhas e restaurou 66 referências da Pokédex. |
| [#118](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/pull/118) | Retirou H e parte de J perto de Mossdeep e a paralela inferior K entre Kanto e Sevii. Isso corresponde a 14 casas desenhadas no Atlas e 816 células de Surf desativadas. A migração contemplou 877 posições de saves antigos. [Manifesto da edição](../../mods/hoenn/atlas-route-pruning/validation.json) |

Antes da interrupção, examinei em cópias locais da Normal e da Hard quais outras rotas ligavam as mesmas bifurcações e quais terminavam em recife sem acesso a terra. Descartei alguns cortes iniciais porque isolavam água ao lado de ilhas. O último ensaio identificou oito ligações paralelas e quatro becos sem saída, que somavam 46 casas no Atlas e 2.304 células no terreno de cada ROM. A seleção desses trechos foi minha. A conectividade foi conferida nos dados de terreno. A validação final em jogo de cada entrada e da retomada dos saves ficou incompleta quando o autor encerrou a revisão. A entrega deste PR é documental.
