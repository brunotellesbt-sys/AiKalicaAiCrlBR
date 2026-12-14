# De Lavender à Moon-Dream · IA 4 · 13/12/2026

**Atualização após o #243.** A [montagem da campanha](../../mods/hoenn/gen1-4-lavender-lunar/README.md) incorpora a transferência e a margem nos dois zooms. Consulte os [resultados por edição](../../Aqui/provas-gen1-4/ia3/campanha-lunar/README.md). A análise abaixo corresponde à preparação do #224. A comparação de 14/12 confirmou nas duas ROMs o mesmo panorama da praia 96.6 e a passagem pelas seis colunas da divisa de 90.0. As câmeras das duas margens e da volta coincidiram nas 120 posições e oito fases da água. As obras na Rota 12 e na Rota 114 pertencem ao [alerta #234](../../Aqui/alerta-visual-234/README.md) e continuam separadas.

**Seguimento no #230.** A [IA 1 testou a transferência em cópias com índices nativos](../../Aqui/integracao-ia1-pos-228/README.md). Passaram as duas edições no GPS, nas diagonais, no habitat e na AREA. Aquele ensaio manteve a v13 fora da publicação do #230.

A [praia do #220](../../Aqui/provas-gen1-4/ia3/lua/README.md) tem uma porta que leva ao vestíbulo de Cresselia e Darkrai. O retorno provisório dessa prova ainda permitia entrar pela ilha antiga e sair em Lavender. A [transferência da IA 4](../../Aqui/provas-gen1-4/ia4/lavender/transferencia/README.md) fecha os dois circuitos e abre o jardim na antiga ilha. As decisões sobre localização preservam as salas e os eventos de captura.

| Percurso | Entrada | Volta | AREA |
| --- | --- | --- | --- |
| Moon-Dream | 96.6 → 83.5 | 83.5 → 96.6 | Cresselia e Darkrai em (99,32) |
| Gratitude | 92.36 → 98.44 | 98.44 → 92.36 | Shaymin em (182,72) |
| Cerulean | 35.72 conserva as oito passagens originais | A passagem extra para 98.44 foi retirada | Volta ao nome original |

## Margem leste

A superfície de 53 × 56 começa em (761,241). Cortar o leste da praia para encaixar o mapa encostaria a água na montanha. A alternativa testada mantém os 2.968 blocos e ajusta só as partes da carta onde há areia.

| Escala | Coordenadas com areia desenhada como água | Casas afetadas |
| --- | --- | --- |
| 1× | (100,31) e (100,32) | 22 e 29 |
| 2×, na grade de pixels ampliada | (201,63) e (201,64) | 1 e 4 |

[margem.py](../../Aqui/provas-gen1-4/ia4/lavender/transferencia/margem.py) recompõe as quatro matrizes gráficas da IA 3 e confere seus hashes. A função `east` só aceita as duas peças de uso único e a arte detalhada esperada. Usa a cor da terra adjacente. Conserva as sete posições novas de Surf e verifica as 161 casas de areia nos dois níveis. Os arquivos `488-2x-marca.png` e `488-2x-fundo.png` no [ZIP](../../Aqui/provas-gen1-4/ia4/lavender/transferencia/provas.zip) mostram a mesma tela da Pokédex durante o piscar do marcador.

## Contrato de integração

| Edição | #221 | Cópia de teste da IA 4 |
| --- | --- | --- |
| Normal | `a889b106` | `2c6da8fdd22f6ef810f40c1fe11c5520f4985e326ec4df14cbb5f9504700b125` |
| Hard | `f2491fe4` | `96be9e3d91d63db50cce1595fcf30f6e1ab9c6ef88d1f5cc879d80be650d67d1` |

1. **IA 3 e IA 1.** Registrar a praia com o layout, os índices físicos, o GPS, a ecologia e a migração nativa da v13. O ensaio conserva o valor de versão 12 ou 13 do save. A montagem binária usa a área de testes em `0x4EF000` e o desenho temporário das diagonais. Excluir essa montagem e a saída provisória `lunar-exit-fixture` da distribuição. Conferir a proposta de costa no Atlas de campo.
2. **IA 4 e IA 1.** Com os endereços da campanha, aplicar [attach](../../Aqui/provas-gen1-4/ia4/lavender/transferencia/transferir.py) à costa registrada. Se o linker mover as tabelas, adaptar os endereços antes da aplicação. A rotina preserva a migração dos vestíbulos, a da torre, o clima do jardim e a escada de Cerulean em (1,7). As falhas simuladas incluem uma peça errada no nordeste, um deslocamento incorreto na divisa e a saída provisória instalada.
3. **IA 5.** Usar a tabela da campanha como base. A tabela integral da fonte privada reverteria, entre outros, Deoxys, Heatran e Jirachi. Para o ensaio, foram preenchidas duas das seis posições vazias com os registros de Finneon e Lumineon do #220 em (99,35). Depois, a transferência mudou apenas as coordenadas de três encontros fixos entre os 2.539 registros. A AREA resultante tem SHA-256 `14d89b830aff3b12924729e976114e67e828d252254c3c03cff704cef2f4f5e9`. Repetir a validação de habitat, paginação dos peixes e AREA na composição nativa.
4. **IA 1.** Repetir as partidas no binário integrado antes de publicar. A prova local cobre a passagem pelas portas, o retorno pelo porto e a retomada de saves. Fuga por item e viagem rápida estão fora desta rodada.
