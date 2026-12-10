# Recifes do Atlas, barcos à vista e embarque para a Frontier

Nas Gen 1–4 Normal e Hard, 27 recortes de recifes mudavam de desenho ao passar de um banco gráfico para outro. Em Cinnabar e Five Island, o casco também desaparecia quando se chegava pelo mar antes de carregar o mapa do porto. Havia ainda uma recusa da balsa para a Battle Frontier. Um campeão de Hoenn que trazia o S.S. Ticket e já tinha encontrado Scott podia embarcar em Dewford, mas recebia a mensagem de bloqueio em Kanto e Sevii.

## Aplicar à edição em uso

Escolha a ROM de entrada pela versão que deseja jogar. O download público do #158 contém os seis cortes do Atlas e a migração v10. A candidata comum dos PRs #155 e #156 contém o capítulo de Porygon e Arceus sobre o #154. O instalador reconhece a edição e a versão pelo SHA-256, verifica o BPS e grava uma nova ROM. [Download do Atlas](../../../roms/atlas-ABE-HJK/) · [Candidata com o capítulo](../gen1-4-joint/README.md) · [Manifesto dos patches](validation.json)

```sh
python mods/hoenn/atlas-reef-seams/build.py Candidata-Normal.gba Mar-Normal.gba
python mods/hoenn/atlas-reef-seams/build.py Candidata-Hard.gba Mar-Hard.gba
```

| Entrada | Normal | Hard |
| --- | --- | --- |
| #161, campanha pública com Matt e seis cortes do Atlas | [Normal-atlas-campaign.bps](Normal-atlas-campaign.bps) | [Hard-atlas-campaign.bps](Hard-atlas-campaign.bps) |
| #158, Atlas público A/B/E + H/J/K e saves v10 | [Normal-atlas-v10.bps](Normal-atlas-v10.bps) | [Hard-atlas-v10.bps](Hard-atlas-v10.bps) |
| #155/#156, protagonista + costa + pós-jogo + Porygon e Arceus | [Normal-gen1-4-joint.bps](Normal-gen1-4-joint.bps) | [Hard-gen1-4-joint.bps](Hard-gen1-4-joint.bps) |
| #154, protagonista + costa + pós-jogo | [Normal-avatar.bps](Normal-avatar.bps) | [Hard-avatar.bps](Hard-avatar.bps) |
| #151, costa + pós-jogo | [Normal-posjogo.bps](Normal-posjogo.bps) | [Hard-posjogo.bps](Hard-posjogo.bps) |
| #147, costa sobre Frontier e Pokédex | [Normal.bps](Normal.bps) | [Hard.bps](Hard.bps) |

Cada linha é uma entrada alternativa. A opção `--rebuild` remonta a saída a partir das fontes com Python 3.11 ou posterior, GNU Arm GCC 12.2.1 e binutils 2.40. O verificador de mapas compara ainda o terreno, as conexões e as saídas fixas dos 2.047 mapas da entrada e da saída. [Auditoria dos dez binários](../../../Aqui/provas-gen1-4/ia3/fechamento/auditoria.json)

Na campanha do #161, os gráficos costeiros usam os dois intervalos livres anteriores ao capítulo de Porygon. O Atlas ampliado tem 284 tiles e usa um único banco a partir de `0x1ffda50`. Os quatro carregadores das duas telas passam a ler 9.088 bytes. A restauração usa os 128 bytes seguintes a cada antiga tabela da campanha #155. [Integração e prova no mGBA](../../../Aqui/integracao-ia1-pos-166/README.md)

## Mudanças no jogo

- **Recifes.** A faixa visível do vizinho requer uma definição de rocha de outro banco em 86 sentidos de conexão, distribuídos por 60 layouts. A receita descreve os endereços e os 13 conjuntos de bancos e cores. A rotina usa a arte 4bpp da rocha de origem para os blocos sólidos correspondentes e delega o restante ao renderizador do #147. O preparador confere se os novos tiles estavam vazios e livres das definições existentes. [Receita](faces.json) · [Renderizador](render.c)
- **Embarcações.** Quatro passagens recebem cinco referências de objeto do tipo `OBJ_KIND_CLONE`. Cada referência usa o gráfico e a identidade do objeto já registrado na cidade vizinha. O desembarque continua a usar o ator do porto. O teste lê os 16 espaços de atores antes da entrada, na cidade e no retorno, e exige uma única instância do casco nas coordenadas previstas. [Objetos e endereços](ports.py)
- **Frontier.** A balsa mundial consultava `FLAG_SYS_GAME_CLEAR` pela função que troca a região da flag conforme o porto atual. A viagem regular agora consulta o título de Hoenn também em Kanto e Sevii. O script continua a testar bilhete e Scott, e a qualificatória mantém seu ramo próprio. Conferimos os três locais de partida, três recusas isoladas e o embarque da qualificatória. [Leitura do título de Hoenn](hoenn.S) · [Provas em jogo](../../../Aqui/provas-gen1-4/ia3/fechamento/README.md)

Na entrada do #158, o instalador recompila as camadas anteriores de câmera e luz e instala a arte costeira em espaço livre após a rotina de migração. Na entrada com Porygon e Arceus, a nova arte começa depois do código do capítulo. A auditoria confere os 27 blocos do manifesto do Atlas no primeiro caso e os três intervalos do capítulo no segundo. A IA 1 acompanha a integração e a publicação no player. [Provas das duas versões](../../../Aqui/provas-gen1-4/ia3/fechamento/README.md) · [Integração](../../../Aqui/IA1-INTEGRACAO-GEN1-4.md)
