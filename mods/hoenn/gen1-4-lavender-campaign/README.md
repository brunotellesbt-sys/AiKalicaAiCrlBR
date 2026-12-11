# Campanha de integração · Gen 1–4 Normal e Hard

As candidatas incluem a campanha pública do #161, os reparos de costa e Atlas do #169, a loja de EVs do #170, a Good Rod do #172, os quatro duelos do #174, a chegada a Four Island do #175 e o corte de Lavender do #162. O progresso do circuito passou para um registro próprio no save. [Provas de integração](../../../Aqui/integracao-ia1-pos-166/campanha-comum.md)

| Edição | BPS para a ROM pública do #161 | SHA-256 da candidata |
| --- | --- | --- |
| Normal | [Normal.bps](Normal.bps) | `fa9e57a995dd54e8c6c83cdf3ac0ac611888a56a1dd174afb1c409e1f2cb8084` |
| Hard | [Hard.bps](Hard.bps) | `9d73bfed91c9f3b05d19080354fbea376d331c3d30b89ebbc4837a3cb08844a7` |

Use uma cópia da ROM da mesma edição. O instalador confere os hashes da entrada, do patch e do resultado antes de gravar. Para recompilar as mudanças, acrescente `--rebuild` com GNU Arm binutils no PATH. Ambas as formas produziram os mesmos bytes nas duas edições. [Manifesto com os hashes completos](validation.json)

```sh
python Aqui/integracao-ia1-pos-166/montar.py Normal publico/Pokemon-Journey-Gen1-4-Normal.gba Lavender-Normal.gba
python Aqui/integracao-ia1-pos-166/montar.py Hard publico/Pokemon-Journey-Gen1-4-Hard.gba Lavender-Hard.gba
```

**Saves de teste.** Faça uma cópia da bateria antes de experimentar a candidata. A recuperação de quem salvou em uma das 1.836 casas removidas de Lavender e a revisão das indicações AREA nesse recorte continuam com as IAs 3 e 5. Para um save que já recebeu uma vitória na candidata do #174 enquanto Porygon estava em andamento, o Continue recupera as vitórias e reabre o capítulo. Para recuperar a etapa exata que aquela versão sobrescreveu, use a bateria anterior à vitória. A publicação no Pages aguarda o aceite da rodada.
