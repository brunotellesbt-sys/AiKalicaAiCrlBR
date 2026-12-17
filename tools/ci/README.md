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

## Prazo do job de Surf

O [job de Surf](../../.github/workflows/sea-routes.yml) dispõe de 20 minutos
para completar todas as etapas. O prazo anterior de 10 minutos interrompeu
a [execução do #265](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/actions/runs/50033591578/attempts/1)
durante a validação no navegador e a
[execução do #266](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/actions/runs/50034639001/attempts/1)
nas travessias de Surf, após a instalação do mGBA. A alteração mantém os controles de rede,
os testes, o envio das provas e o fluxo de publicação do Pages.
Uma execução interrompida continua sem comprovar a aprovação.

Execute o teste do configurador na raiz do projeto. Ele usa uma cópia temporária do APT.

```bash
python3 -m unittest discover -s tools/ci -v
```

Os testes usam uma árvore temporária com fontes APT de exemplo, conferem a
preservação dos repositórios e das chaves, rejeitam outro sistema operacional
e verificam a execução repetida. O parâmetro `--root` é destinado a essas
árvores de teste. A execução normal é feita com `sudo` somente nos runners
Ubuntu 24.04 das workflows.

## Publicação do Pages em uma nova tentativa

Na [execução 50040332660](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/actions/runs/50040332660)
do #268, o GitHub manteve os artefatos 17107614303 e 17136186410 com o nome
`github-pages`. A etapa Deploy recebeu dois resultados e parou antes dos
testes do site público.

O [workflow](../../.github/workflows/pages.yml) usa o identificador da execução
e o número da tentativa no nome do pacote. O envio recebe esse valor em
`name` e a publicação em `artifact_name`. O ambiente de implantação continua
se chamando `github-pages`. A nova tentativa pode publicar o próprio arquivo
sem apagar o anterior.

[O teste de CI](test_pages_artifact.py) verifica esse vínculo. Na execução
real, conferir um único artefato com o nome da tentativa, Deploy concluído e
a validação das cinco edições publicadas. A abertura do site por fora do
workflow, por si só, não confirma que o deploy da tentativa terminou.
