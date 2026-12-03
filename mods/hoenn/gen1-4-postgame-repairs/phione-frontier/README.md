# Prisão Galactic e S.S. Tidal sobre Phione–Frontier

Os dois BPS se aplicam às ROMs do PR #141. Cada edição exige o SHA-256 de entrada do manifesto. O modo padrão do gerador reproduziu byte a byte os BPS do PR #135. [Hashes de entrada, saída e patches](builds.json)

```sh
PYTHONPATH=tools python tools/hoenn/prepare_gen1_4_postgame_repairs.py \
  --base-layer phione-frontier --base-dir /caminho/roms-do-pr-141 \
  --output /tmp/patches-pos-jogo --rom-dir /tmp/roms-pos-jogo
```

| Verificação no mGBA | Resultado na Normal e na Hard |
| --- | --- |
| Creation Cave na base do #141 | O Continue dos saves do #138 conservou 24 insígnias, Galactic 7 e os quatro lendários no PC. Em outra execução, parti da costa, usei Surf e Dive, capturei Dialga, Palkia, Giratina e Arceus e gravei um novo save por edição. |
| Prisão Galactic após a vitória | Na base do #141, o Continue só abriu o centro da cela do meio. Nas candidatas, as três celas estavam fechadas antes do final e pude caminhar até os três centros após o final. As imagens do mapa inteiro coincidiram byte a byte com as do #135. |
| Primeira viagem no S.S. Tidal | Na base, o campeão com bilhete ficou em Lilycove após falar com a atendente. Nas candidatas, ele embarcou, encontrou Scott, descansou na cabine e desembarcou em Slateport. Gravei no porto. A partir desse Continue, voltei a Lilycove e, em outra partida do mesmo save, cheguei à Battle Frontier pelo serviço local. |
| Requisitos dos portos | Lilycove e Slateport recusaram as partidas anteriores à Liga e as de campeão sem bilhete. Em Dewford, a qualificatória recusou 17 insígnias e liberou o embarque com 18. |

Usei mGBA acelerado. O save da Creation Cave começou na costa com 24 insígnias, Dive, Repel e quatro Master Balls. O save de embarque já tinha o título de Hoenn, o S.S. Ticket e a chegada preparada ao porto. Fiz as travessias e capturas pelos controles. [Saves e leituras](provas/resultados.json) · [Mapas completos da prisão](../README.md#prisão-galactic)

Em 3 de dezembro, o manifesto público ainda identificava a camada da arena. O deploy após o merge do PR #138 registrou que o GitHub não encontrou o artefato `github-pages`. A IA 1 coordena a integração na versão do player e a publicação. [Log do deploy](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/actions/runs/46995994071/job/143875432033)

Comparei também os deltas das outras frentes que chegaram à main durante o teste. A correção de iluminação do #144 e o reparo de pós-jogo alteram bytes distintos na base #141. A recompilação da Pokédex do #143 altera 129 posições que o pós-jogo também usa, com valores diferentes em 127. Os endereços de scripts e mapas precisam ser resolvidos para cada compilação. [Contagens por edição](provas/resultados.json)
