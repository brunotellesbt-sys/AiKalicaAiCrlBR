# ROMs de Pokémon Journey

O player oferece as duas Gen 1–4 com a campanha de Porygon e os seis cortes de rotas. Selecione Normal ou Hard e clique em **Download .gba**. [Jogar ou baixar](https://brunotellesbt-sys.github.io/AiKalicaAiCrlBR/) · [Hashes da campanha](../mods/hoenn/gen1-4-atlas-campaign/validation.json)

Os cinco GBAs do #158 estão na pasta da distribuição daquele Atlas. [Arquivos do #158](atlas-ABE-HJK/) · [Mapa](../mods/hoenn/atlas-approved-routes/mapa-ABE-HJK.png)

## Arquivos-base do Atlas 172

Os arquivos desta pasta principal e de `rom-de-teste` são as bases usadas para reconstruir as versões seguintes.

A camada 172 restaura os encontros terrestres em sete ilhas e os locais
correspondentes na Pokédex das edições Gen 1–4 e Gen 1–9. A validação também
cobre 105 câmaras, nove exteriores de cavernas, 96 treinadores de Surf, sete
portos, as divisas da Rota 131 e a leitura de saves antigos.
[Manifesto e hashes](../mods/hoenn/versions/versions.json).

Versão anterior validada: [canal sul de One Island, portos e cavernas — camada 171](../docs/generated-area-review.md). Liga o canal vertical ao mar horizontal, corrige cantos de encosta, rochas incompletas e limites visíveis, restaura o embarque de Six Island e fecha portais inativos. As quatro edições e a TESTE recebem os ajustes; a TESTE mantém encontros aleatórios e abordagens automáticas desativados. [Registro em TXT](../errors/2026-11-07-generated-area-review.txt).

Conserva a [competição da 18ª insígnia, rivais por personagem e região inicial e Galactic na 22ª](../docs/badge-story.md). A vitória na competição libera ambas as Ligas com 18 insígnias. Eren e Luffy usam a mesma escala dos outros rivais. Mantém os [24 ginásios](../docs/ginasios-extras-e-travessias.md), os terminais integrados e as [correções costeiras](../docs/coastal-closures.md).

Inclui [casas e feira de Mega Stones em Ever Grande](../docs/ever-grande-market.md), dois presentes únicos e Sootopolis com marcador vermelho. Inclui as formas Origin do PR #93, o mercado competitivo no exterior da Battle Frontier e o Hyper Training em Dewford.

Inclui a [correção do rio de Fallarbor](../docs/fallarbor-river.md): praia caminhável, margens completas e desembarque para a cidade.
[Mercado da Battle Frontier e Hyper Training de Dewford](../docs/vendinha-dewford.md): um vendedor de itens na praça externa da Frontier e treinamento em Dewford.

Esta pasta contém sempre as quatro edições GBA da entrega atual. Comece um **save novo**; saves anteriores à ampliação da Bag não são compatíveis.

| Edição | Download | IVs dos oponentes importantes |
|---|---|---|
| Gerações 1–4 Normal | [ROM GBA](Pokemon-Journey-Gen1-4-Normal.gba) | Originais/aleatórios |
| Gerações 1–4 Difícil | [ROM GBA](Pokemon-Journey-Gen1-4-Hard.gba) | 31 |
| Gerações 1–9 Normal | [ROM GBA](Pokemon-Journey-Gen1-9-Normal.gba) | Originais/aleatórios |
| Gerações 1–9 Difícil | [ROM GBA](Pokemon-Journey-Gen1-9-Hard.gba) | 31 |

As quatro edições incluem Kanto, Hoenn e Sevii. Megas e formas regionais de espécies até #493 permanecem nas edições 1–4. Ambas as dificuldades usam os EVs, builds e IA configurados para oponentes importantes. No PWT, todas as edições usam a otimização temporária de nature, EVs e IVs para ambas as equipes; seus golpes escolhidos permanecem e os dados originais voltam ao sair. Há torneios por geração e Copa global, com 162 personagens e arena própria.

[ZIP com as quatro ROMs e documentação](../mods/hoenn/versions/Pokemon-Journey-Four-Editions.zip) · [Documentação](../docs/README.md) · [Limites da validação](../mods/hoenn/INTEGRATION-STATUS.md) · [SHA-256](SHA256SUMS)

A entrega também inclui a revisão de Surf e [105 espécies especiais em 48 grupos de cavernas](../docs/cavernas-lendarias.md) e acesso à Artisan Cave. [Mapa e imagens](../docs/revisao-surf-cavernas.md). A [ROM de teste e o save de inspeção](rom-de-teste/LEIA-ME.md) ficam em pasta separada, sem encontros aleatórios ou abordagem automática. O manifesto anterior da candidata V7 permanece disponível como [registro histórico](CANDIDATA-172.json).

## Atualizar a entrega

Para esta entrega, siga os validadores e a publicação descritos na [competição e progressão da campanha](../docs/badge-story.md). O manifesto exige as cinco ROMs atuais e conserva a validação anterior com seus hashes originais. O [guia prático](../docs/AJUSTES-GBA.txt) e a [pasta de tiles](../assets/tiles/README.md) permitem consultar exemplos nativos completos.

Para outras entregas, execute `tools/hoenn/seal_versions.py` com `--output mods/hoenn/versions` depois de compilar e produzir as evidências do novo build. Para uma atualização limitada ao PWT, use `--validation-scope pwt-update`, que exige as quatro inspeções de equipes, dois torneios completos, os sprites da arena, a desistência e a reprodução do código. O empacotamento atualiza automaticamente as quatro ROMs e os hashes nesta pasta. `tools/hoenn/verify_versions.py` e a CI recusam arquivos divergentes ou edições extras. O GitHub Pages utiliza as ROMs desta pasta após conferir seus hashes contra o manifesto validado.

Esta atualização inclui o laboratório de formas na Torre de Lavender, encontros dedicados e fósseis. [Locais e métodos](../docs/encontros-especiais-e-formas.md) · [Balanceamento do PWT](../docs/pwt-balanceamento.md).

Os oito ginásios extras possuem quatro treinadores e passagens obrigatórias pelos seus campos de visão nas edições normais. O player oferece as quatro edições e **TESTE**, com download e save próprios. A TESTE mantém os mesmos mapas, portos e ginásios, sem encontros selvagens ou abordagens automáticas.
