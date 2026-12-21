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

O [job de Surf](../../.github/workflows/sea-routes.yml) dispõe de 35 minutos.
Na [execução do #331](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/actions/runs/50723498159/job/156520903717),
os 1.448 testes de Hoenn levaram 910 segundos. Quando o limite de 20 minutos
interrompeu a instalação do mGBA, o navegador e a montagem do site já tinham
passado. Ainda faltavam as travessias de Surf e a repetição dos testes marítimos.

O limite anterior de 10 minutos já havia interrompido as execuções do
[#265](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/actions/runs/50033591578/attempts/1)
e do [#266](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/actions/runs/50034639001/attempts/1).
O novo prazo vale para o job inteiro. Os limites de rede e as etapas de
validação permanecem iguais. Uma execução cancelada continua sem aprovação.

Execute o teste do configurador na raiz do projeto. Ele usa uma cópia temporária do APT.

```bash
python3 -m unittest discover -s tools/ci -v
```

Os testes usam uma árvore temporária com fontes APT de exemplo, conferem a
preservação dos repositórios e das chaves, rejeitam outro sistema operacional
e verificam a execução repetida. O parâmetro `--root` é destinado a essas
árvores de teste. A execução normal é feita com `sudo` somente nos runners
Ubuntu 24.04 das workflows.
