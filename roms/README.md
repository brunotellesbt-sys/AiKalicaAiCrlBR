# ROMs de Pokémon Journey

## Onde baixar a Gen 1–4 publicada

[Baixar Gen 1–4 Normal](https://brunotellesbt-sys.github.io/AiKalicaAiCrlBR/games/Pokemon-Journey-Gen1-4-Normal.gba) · [Baixar Gen 1–4 Hard](https://brunotellesbt-sys.github.io/AiKalicaAiCrlBR/games/Pokemon-Journey-Gen1-4-Hard.gba) · [SHA-256 da publicação](https://brunotellesbt-sys.github.io/AiKalicaAiCrlBR/games/versions.json)

A raiz de `roms/` guarda as bases da camada 172. Os dois arquivos Gen 1–4 nela foram gravados em [23 de novembro de 2026](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/commit/e1d79ceebd5d2c86584a926fbfcfabcf3053c129). O [montador do Pages](../tools/hoenn/stage_pages.py) aplica os patches integrados e produz os arquivos em `games/`. A [publicação](../.github/workflows/pages.yml) testa o player e os downloads. Substituir as bases pelos resultados quebraria a conferência dos hashes de entrada.

**Conferência de 13/12/2026.** Os dois downloads coincidiram byte a byte com a [campanha do #221](../mods/hoenn/gen1-4-escadas-ligas/manifest.json). A Normal começa por `a889b106` e a Hard por `f2491fe4`. A [execução após o #224](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/actions/runs/49144719817) publicou esses mesmos arquivos. Os links de download e o manifesto acima acompanham as próximas publicações.

**Em teste.** A [progressão de golpes dos rivais](../mods/hoenn/gen1-4-rivais-golpes/README.md) é um BPS para uma cópia do #221. Um PR com um patch só chega ao player quando a montagem da distribuição o incorpora. A [IA 1 registra as integrações](../Aqui/IA1-INTEGRACAO-GEN1-4.md).

## Como jogar e consultar o histórico

O player oferece as duas Gen 1–4 com a campanha de Porygon e os seis cortes de rotas. Selecione Normal ou Hard e clique em **Download .gba**. [Jogar ou baixar](https://brunotellesbt-sys.github.io/AiKalicaAiCrlBR/) · [Referência histórica da campanha de Porygon](../mods/hoenn/gen1-4-atlas-campaign/validation.json)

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

Os links da tabela abaixo apontam para as quatro bases da camada 172. Comece um **save novo**; saves anteriores à ampliação da Bag não são compatíveis.

| Edição | Base 172 | IVs dos oponentes importantes |
|---|---|---|
| Gerações 1–4 Normal | [ROM GBA](Pokemon-Journey-Gen1-4-Normal.gba) | Originais/aleatórios |
| Gerações 1–4 Difícil | [ROM GBA](Pokemon-Journey-Gen1-4-Hard.gba) | 31 |
| Gerações 1–9 Normal | [ROM GBA](Pokemon-Journey-Gen1-9-Normal.gba) | Originais/aleatórios |
| Gerações 1–9 Difícil | [ROM GBA](Pokemon-Journey-Gen1-9-Hard.gba) | 31 |

As quatro edições incluem Kanto, Hoenn e Sevii. Megas e formas regionais de espécies até #493 permanecem nas edições 1–4. Ambas as dificuldades usam os EVs, builds e IA configurados para oponentes importantes. No PWT, todas as edições usam a otimização temporária de nature, EVs e IVs para ambas as equipes; seus golpes escolhidos permanecem e os dados originais voltam ao sair. Há torneios por geração e Copa global, com 162 personagens e arena própria.

[ZIP histórico da camada 172](../mods/hoenn/versions/Pokemon-Journey-Four-Editions.zip) · [Documentação](../docs/README.md) · [Limites da validação](../mods/hoenn/INTEGRATION-STATUS.md) · [SHA-256](SHA256SUMS)

A entrega também inclui a revisão de Surf e [105 espécies especiais em 48 grupos de cavernas](../docs/cavernas-lendarias.md) e acesso à Artisan Cave. [Mapa e imagens](../docs/revisao-surf-cavernas.md). A [ROM de teste e o save de inspeção](rom-de-teste/LEIA-ME.md) ficam em pasta separada, sem encontros aleatórios ou abordagem automática. O manifesto anterior da candidata V7 permanece disponível como [registro histórico](CANDIDATA-172.json).

## Reconstruir os arquivos-base

Para esta entrega, siga os validadores e a publicação descritos na [competição e progressão da campanha](../docs/badge-story.md). O manifesto exige as cinco ROMs atuais e conserva a validação anterior com seus hashes originais. O [guia prático](../docs/AJUSTES-GBA.txt) e a [pasta de tiles](../assets/tiles/README.md) permitem consultar exemplos nativos completos.

Para outras entregas, execute `tools/hoenn/seal_versions.py` com `--output mods/hoenn/versions` depois de compilar e produzir as evidências do novo build. Para uma atualização limitada ao PWT, use `--validation-scope pwt-update`, que exige as quatro inspeções de equipes, dois torneios completos, os sprites da arena, a desistência e a reprodução do código. O empacotamento atualiza automaticamente as quatro ROMs e os hashes nesta pasta. `tools/hoenn/verify_versions.py` e a CI recusam arquivos divergentes ou edições extras. O GitHub Pages confere os hashes das bases antes de aplicar as atualizações da campanha.

Esta atualização inclui o laboratório de formas na Torre de Lavender, encontros dedicados e fósseis. [Locais e métodos](../docs/encontros-especiais-e-formas.md) · [Balanceamento do PWT](../docs/pwt-balanceamento.md).

Os oito ginásios extras possuem quatro treinadores e passagens obrigatórias pelos seus campos de visão nas edições normais. O player oferece as quatro edições e **TESTE**, com download e save próprios. A TESTE mantém os mesmos mapas, portos e ginásios, sem encontros selvagens ou abordagens automáticas.
