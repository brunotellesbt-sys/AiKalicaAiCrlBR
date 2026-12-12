# Oficina de Lavender · Gen 1–4 Normal e Hard

Na torre 35.88, a escada da oficina 84.2 ficava em (21, 9), cercada por blocos sólidos. Na volta da oficina, esquerda, baixo e cima mantinham o jogador no lugar. Direita o devolvia à oficina. O ensaio antigo de encontros especiais começava diretamente em (21, 10), um bloco inacessível, e conferia apenas o mapa da volta.

A correção completa o patamar com a escada descendente do próprio segundo andar e prolonga o piso e a parede ao sul. Mantém as coordenadas das duas escadas, eventos, NPCs e destinos. Ao abrir um save no primeiro andar, a rotina de Continue recarrega o desenho estático do mapa para descartar os blocos antigos. A posição do jogador e os objetos permanecem intactos. O código preserva os quatro tratamentos do #184 e termina antes de `0x4EA000`.

[Capturas e baterias no mGBA](../../../Aqui/ia6-kanto/interiores/README.md) · [SHA-256 de cada base, BPS e saída](validation.json)

## Integração pela IA 1

**Escolher um único BPS da edição conforme o SHA-256 de entrada.** Sobre o #192, usar [Normal-recovery.bps](Normal-recovery.bps) ou [Hard-recovery.bps](Hard-recovery.bps). A composição conserva a reposição do Eon Ticket, o AuroraTicket e Birth Island. Os arquivos deste diretório são candidatos à integração. Este lote não altera o player nem os downloads.

| Entrada | Sufixo | Normal, entrada → saída | Hard, entrada → saída |
| --- | --- | --- | --- |
| #192 com reposição | `recovery` | `54ca28c8 → 38ece149` | `ef22c538 → 48009a80` |
| #190 e distribuição #191 | `birth` | `a9f9812d → 231d3cd7` | `9ff986b9 → 1067dff2` |
| #189 isolado | `eon` | `6a1ed42d → d4017031` | `f206f4df → 959b8e8d` |
| #188 v11 | `v11` | `23529bf3 → 8d392a2c` | `68e4007b → 881bf75b` |

## Reprodução

Use Python 3 e as ferramentas GNU `arm-none-eabi-as` e `arm-none-eabi-objcopy`. A pasta de entrada da montagem contém os dois GBAs do #188 com os nomes originais. O segundo comando aceita qualquer uma das oito bases acima e testa a aplicação do patch correspondente em memória.

```sh
python3 mods/hoenn/gen1-4-lavender-workshop/build.py --base /caminho/v11 --out /tmp/oficina
python3 mods/hoenn/gen1-4-lavender-workshop/check_rom.py /caminho/base/Pokemon-Journey-Gen1-4-*.gba
python3 -B Aqui/ia6-kanto/interiores/conferir.py
```

O teste de ROM compara a reconstrução ao BPS, verifica a aproximação desde a porta e exige que toda a área anteriormente alcançável permaneça acessível. Só podem mudar as 15 posições do retângulo (21–23, 8–12) e o espaço da rotina de Continue. A verificação do caminho por controles incluiu a nova escada, SAVE dentro da oficina, reinício, saída, a escada original de ida e volta ao segundo andar e o retorno à rua. O teste de migração começa no mesmo patamar com uma bateria do #187 e termina após salvar e reiniciar em Lavender.
