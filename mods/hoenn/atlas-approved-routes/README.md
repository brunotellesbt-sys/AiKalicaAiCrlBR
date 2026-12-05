# Atlas e rotas de Surf

| Corte | Caminho retirado | Caminho preservado |
| --- | --- | --- |
| A | Faixa superior da rota dupla no oceano central | Faixa inferior e desembarque pelo sul da ilha |
| B | Cotovelo a sudoeste da junção oriental | Passagem pelo norte e pelo leste |
| E | Barra inferior entre duas bifurcações | Desvio pelo norte e ligação oeste com a ilha ao sul |
| H e J | Paralelas abaixo de Mossdeep, incluindo a vertical de J até a bifurcação superior | Contorno entre os dois lados |
| K | Faixa inferior entre Kanto e Sevii | Faixa superior e saída sul |

As cinco ROMs contêm os seis cortes no terreno e nos dois níveis de zoom do menu. [Baixar os arquivos GBA](../../../roms/atlas-ABE-HJK/) · [Atlas completo](mapa-ABE-HJK.png) · [Comparar os seis cortes](comparacao-ABE-HJK.png)

As marcações originais registram a escolha. [Seleção A–D](selecao-A-D.png) · [Seleção E–F](selecao-E-F.png)

## Provas de jogo

A, B e E retiram 708 posições de Surf em seis mapas. No mGBA, o jogador testa nove barreiras, percorre os três desvios nos dois sentidos e desembarca na ilha de A. Ao atravessar quatro divisas na ida e na volta, o teste lê os mesmos metatiles na faixa visível do vizinho e depois da entrada. As capturas abaixo vêm da Gen 1–4 Normal. [Menu em 1×](atlas-1x.png) · [Menu em 2×](atlas-2x.png) · [Ilha de A](ilha-A.png)

Os saves `v9-A.sav`, `v9-B.sav` e `v9.sav` (E) começam nos três caminhos encerrados. O ZIP de cada edição contém o primeiro Continue, o novo save gravado pelo menu e o segundo Continue após reiniciar. O manifesto associa os resultados à ROM e ao ELF. [Manifesto por edição](validation.json)

Gen 1–4 parte da distribuição de Phione e Battle Frontier. Gen 1–9 e TESTE partem da arena do PWT. Cada patch BPS se aplica à ROM correspondente dessa etapa. O verificador recompõe os arquivos, compara cada byte com o GBA de download e lê o Atlas, o terreno, os locais da Pokédex e os destinos dos saves diretamente no binário.

Para repetir a verificação de distribuição, execute `python3 tools/hoenn/run_versions_browser.py` com Playwright e Chromium e, em seguida, `python3 tools/hoenn/stage_pages.py --output /tmp/journey-pages`. As ROMs ficam em `games/` e o mapa em `atlas-atual.png`.
