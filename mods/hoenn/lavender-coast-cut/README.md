# Costa de Kanto ao sul de Lavender

O recorte fecha as duas descidas e a faixa costeira que se juntava à rota de Lavender pelo oeste. A linha de Surf do porto continua aberta ao norte e ao sul. A rota principal mais ao sul continua ligando os dois lados. [Antes e depois](comparacao.png) · [Atlas completo da candidata](mapa.png)

A partir da fonte do PR #158, o preparador retira 35 pixels nos dois níveis de zoom e 1.836 posições navegáveis de 19 mapas físicos. Nos limites ficam os recifes. Depois deles o jogador vê o mar. Os três nadadores que usavam esses braços passam para a rota que continua aberta, com a mesma equipe, script e direção.

Para reproduzir em uma cópia privada da fonte que já tenha a camada `atlas-approved-routes`, execute `python tools/hoenn/prepare_lavender_coast_cut.py CAMINHO_DA_FONTE` e recompile com `make`. O teste de campo usa `python tools/hoenn/validate_lavender_coast_cut.py CAMINHO_DA_FONTE BIBLIOTECA_MGBA PASTA_DAS_CAPTURAS`.

A distribuição pública ainda é a do PR #158. Antes de distribuir o novo corte nas cinco edições, faltam a recuperação de saves nas rotas encerradas, a conferência das indicações AREA da Pokédex e a homologação das cinco ROMs no emulador e no navegador.
