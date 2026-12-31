# Downloads Ubuntu da CI

Os jobs `sea-routes` e `pages` usam Ubuntu 24.04. Antes de instalar o Chromium,
`configure_ubuntu_apt.py` troca o espelho Ubuntu da Azure e a lista de espelhos
do runner pelo arquivo oficial `https://archive.ubuntu.com/ubuntu`.
As suites, componentes, chaves de assinatura e os demais repositórios são
preservados. O APT recebe timeout de 30 segundos e duas novas tentativas por
download; verificação de assinaturas e TLS permanece habilitada.

O ajuste do APT foi introduzido após uma demora no download de
`fonts-freefont-ttf` durante a instalação do Chromium. Os limites do APT
valem para cada download. O relógio do job começa no checkout e cobre
também as provas históricas, os testes, o Chromium e o mGBA.

## Validação de Surf

A [execução do #383](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/actions/runs/52918569153/job/163832943597)
atingiu o limite de 35 minutos ainda nos testes de Hoenn. O navegador e o mGBA
ficaram sem resultado. A [main do #387](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/actions/runs/52923687739)
também terminou cancelada.

O [workflow](../../.github/workflows/sea-routes.yml) divide as suítes descobertas
por `unittest` em três grupos. O primeiro recebe os módulos 1, 4, 7 e assim
por diante. Os outros começam em 2 e 3. Cada grupo usa um checkout independente
e as mesmas oito referências históricas. Falhas de importação contam como erro.
Os demais grupos prosseguem se um deles falhar.

Cada job dispõe de 35 minutos. O job `sea-routes` exige sucesso de todos os
grupos antes de testar o player, gerar o pacote e executar o mGBA. As verificações
de integridade com `always()` continuam ativas. Para reproduzir os três grupos
na raiz de um checkout completo com as referências históricas disponíveis, use

```sh
for i in 0 1 2; do python3 -m tools.ci.hoenn_shard "$i" 3 || exit 1; done
```

## Pacote para download

`edition_bundle.py` lê os dois catálogos do site preparado, confere os nomes,
os tamanhos das ROMs e os hashes e copia somente os nove arquivos esperados.
Use uma pasta de destino nova. Confira também a
[verificação pública da Gen 1–4](../../Aqui/publicacao-385/README.md).

```sh
python3 tools/ci/edition_bundle.py /tmp/player-site /tmp/verified-editions
```

## Testes locais

Execute os testes de CI na raiz do projeto. O teste do configurador usa uma cópia temporária do APT.

```bash
python3 -m unittest discover -s tools/ci -v
```

Os testes usam uma árvore temporária com fontes APT de exemplo, conferem a
preservação dos repositórios e das chaves, rejeitam outro sistema operacional
e verificam a execução repetida. O parâmetro `--root` é destinado a essas
árvores de teste. A execução normal é feita com `sudo` somente nos runners
Ubuntu 24.04 das workflows.
