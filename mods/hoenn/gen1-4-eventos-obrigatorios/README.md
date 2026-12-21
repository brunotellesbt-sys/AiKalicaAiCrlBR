# Eventos obrigatórios e os 24 ginásios

[Guia completo por insígnia](../../../docs/bloqueios-ginasios-gen1-4.md) · [ROMs](../../../roms/README.md) · [Galeria](../../../docs/design/eventos-obrigatorios/README.md) · [Testes no mGBA](../../../Aqui/eventos-obrigatorios/README.md) · [Hashes e alterações do Porymap](manifest.json)

Ao atingir um marco, qualquer ginásio que o jogador escolha fica fechado. Isso inclui os oito extras, os já vencidos e o acesso pela escada do laboratório do Oak. O guia informa onde ir e o que aconteceu. Se houver mais de uma pendência, volte a falar com ele depois de resolver a primeira. Quando a última termina, a escolha volta a ser livre.

Os totais somam as três páginas do estojo. Os gatilhos locais de [Kanto e Hoenn](../../../docs/historia-e-missoes.md) continuam regionais. As consequências valem no mundo inteiro. Em uma partida antiga, as vitórias registradas continuam valendo. Guarde uma cópia do arquivo de bateria e abra pelo Continue.

| Marco | O que fazer |
| --- | --- |
| 1, 5, 13, 20 | Vencer Eren nas Rotas 4, 112, 17 e no oeste da 123. |
| 2, 7, 11, 15 | Vencer Luffy nas Rotas 106 e 13, no convés da 108 e em Water Path. |
| 6 | Enfrentar o rival a leste da casa do Bill em Circuit Town. Vencer os seis ciclistas e o vendedor em cada loja de Mauville e Cerulean. Retirar as Star Pieces pode esperar. |
| 10 | Enfrentar o rival entre a tenda e o Centro Pokémon de Fallarbor. |
| 14 | Enfrentar o rival a leste do Centro Pokémon de Rune Isle. |
| 17 | Enfrentar o rival a oeste da torre de Lavender Town. |
| 18 | Ganhar a classificatória da Battle Frontier. |
| 19, 20, 21 | Vencer os reencontros de Pallet, Rota 107 e Rota 19. Aos 20 também há o quarto duelo de Eren. |
| Após Rayquaza | Completar o resgate em Sootopolis, encontrar Eren na passagem lateral da Victory Road de Hoenn e concluir Titan Cave no mar de Kin Isle. |
| 22 | Derrotar os dois exploradores Galactic da Diglett’s Cave e concluir o navio da Rota 108, inclusive as entregas finais. |
| Após o navio | Ajudar Porygon no Centro Pokémon de Sootopolis, seguir até Creation Cave e voltar ao balcão para concluir a história de Arceus. |

As lutas da patrulha contam desde o início. Como faltava um marco próprio, a cobrança ocorre com a missão Galactic. As capturas avulsas, as revanches e as copas livres do PWT ficam fora da lista de eventos de campanha.

## Evitar um impasse entre regiões

A missão de Archie depende de Giovanni. Se Hoenn chegar a sete antes de Kanto chegar a seis, o jogador já pode cumprir as missões de Kanto necessárias à Silph. Com oito de Kanto, oito extras e seis de Hoenn, o total já é 22. Nesse caso as missões de Hoenn necessárias ao navio entram na fila também. Apenas as verificações dessas missões antecipam os requisitos. O estojo, o nível das equipes e o acesso às Ligas usam os valores reais.

## Integração

Aplicar depois de `gen1-4-circuit-acabamento` do #348. O [montador](montar.py) lê as posições e portas da dupla e usa a importação de eventos do Porymap. Há oito guias novos. O rival troca de mapa nas quatro etapas. O retorno ao campo recompõe NPCs que ainda faltavam no Continue. Saffron conserva o retorno da Silph. O terreno e os interiores permanecem iguais.

O [código de campo](eventos.c) usa o intervalo livre de `tileset_anims_space_10` entre os offsets `0x10A4380` e `0x10A8000` exclusivo. Preservar os 24 destinos e as verificações de porta, escada e líder, inclusive para saves dentro de uma sala. As máscaras de vitória continuam no SaveBlock2 + `0x9A` e em `0x407F`. A variável `0x4083` pertence a Porygon. Os primeiros 24 textos são os dos guias regionais, seguidos de 42 orientações em inglês.

| Edição | Base | Aplicar | Resultado | Desfazer |
| --- | --- | --- | --- | --- |
| Normal | a360975e | [BPS](Normal.bps) | 6884ff30 | [BPS inverso](Normal-volta.bps) |
| Hard | b99b6d21 | [BPS](Hard.bps) | 2cd9b0f8 | [BPS inverso](Hard-volta.bps) |

Com ARM GCC e Binutils, Python e as dependências de tools/porymap, executar na raiz. A pasta de entrada contém os dois GBA e SHA256SUMS do #348. Escolher uma saída nova.

```sh
python3 mods/hoenn/gen1-4-eventos-obrigatorios/montar.py BASE_348 SAIDA
python3 tools/hoenn/test_gen1_4_eventos_obrigatorios.py
python3 tools/hoenn/gen1_4_downloads.py
python3 tools/porymap/migrar.py conferir
```
