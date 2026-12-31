# Conferência da publicação Gen 1–4

Base [#388](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/commit/a1b9a0974a5dcb20208dda7d5149d0797c4a1e73) · [Player](https://brunotellesbt-sys.github.io/AiKalicaAiCrlBR/) · [Catálogo](https://brunotellesbt-sys.github.io/AiKalicaAiCrlBR/games/versions.json) · [Hashes completos](sha256.json)

O Porymap conferiu 11.741 arquivos do projeto, com 2.127 mapas e 1.751 layouts. Os downloads públicos Normal `a8d264d8` e Hard `df8927e0` coincidiram byte a byte com `roms/` e com as somas do catálogo e do repositório. O Atlas da Gen 1–4 `3ceed7ba` coincidiu em dimensões e pixels com o mapa extraído dos dois cartuchos. Os três arquivos do player também coincidiram com `web/`.

A [execução publicada do #388](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/actions/runs/52925964161/job/163857023306) verificou a inicialização no navegador. O [Game Stability](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/actions/runs/52925964203) passou na mesma base. Cada execução de Surf tem resultado próprio. Esta conferência não substitui os testes da campanha.

## Como reproduzir

Na raiz do checkout, com Python 3 e Pillow, execute

```sh
python3 tools/porymap/migrar.py conferir
python3 Aqui/publicacao-385/conferir.py
```

O segundo comando lê o site em produção e compara com o checkout local. Se o site avançar, use o checkout da versão publicada. Para usar os arquivos preparados localmente, acrescente `--site /tmp/player-site`.

## Pacote do GitHub Actions

Na [execução anterior](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/actions/runs/52919447603/job/163835758756), o upload de `five-verified-editions` listou oito arquivos. Faltava `atlas-gen1-4.png`, referenciado pelas duas edições. A nova montagem exige cinco ROMs, dois catálogos e os dois mapas. A ausência ou divergência do mapa interrompe a montagem. A [reprodução da CI](../../tools/ci/README.md) inclui os comandos para validar o pacote e a divisão dos testes.
