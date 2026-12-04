# Pós-jogo sobre a versão costeira da Gen 1–4

Os BPS desta pasta aplicam os reparos da prisão Galactic, do S.S. Tidal e do retorno ao PWT às ROMs do PR #147. Essa base já contém as correções da Pokédex do #143, dos recifes e da iluminação dos portos. Cada BPS modifica 322 bytes da sua edição. Conferi que todos os 46.931 bytes modificados pela camada costeira permanecem idênticos aos da ROM do #147. [SHA-256 de entrada, saída e BPS](builds.json)

```sh
PYTHONPATH=tools python3 tools/hoenn/prepare_gen1_4_postgame_repairs.py \
  --parent coastal-frontier --base-dir /caminho/roms-do-pr-147 \
  --output /tmp/patches-costa-pos-jogo --rom-dir /tmp/roms-costa-pos-jogo
```

| Percurso no mGBA | Normal e Hard |
| --- | --- |
| Prisão Galactic | Na base, o Continue da campanha concluída só abriu o centro da cela do meio. Na candidata as três estavam fechadas antes do final e os três centros puderam ser percorridos a pé depois. As imagens do mapa inteiro coincidiram com as referências do #135. |
| S.S. Tidal | Na base, o campeão com bilhete ficou em Lilycove após falar com a atendente. Na candidata, embarquei, encontrei Scott, descansei na cabine e desembarquei em Slateport. Gravei no porto. Em dois percursos a partir desse Continue, voltei a Lilycove e viajei à Frontier. |
| Chegada ao PWT | Na base, o jogador travou na praça em (25, 67) após chegar pelo cais. Na candidata, continuei da viagem de Slateport, atravessei a praça e a recepção e falei com o guia no Battle Dome. Entrei no PWT, gravei e caminhei após reiniciar o emulador. |
| Acesso aos navios | As duas atendentes locais recusaram os saves anteriores à Liga e os de campeão sem bilhete. A qualificatória em Dewford recusou 17 insígnias e liberou a viagem com 18. |
| Creation Cave | O Continue do save do #138 preservou 24 insígnias, Galactic concluída e o quarteto no PC. Também parti da costa, usei Surf e Dive, capturei Dialga, Palkia, Giratina e Arceus e gravei novamente. Conferi os quatro registros no PC do novo save de cada edição. |

Usei fast-forward e o texto FAST da campanha. Os saves de partida vieram das provas de campanha. O campeão já tinha o bilhete e a chegada preparada ao balcão de Lilycove. Para a Creation Cave, a cópia tinha chegada preparada na costa, Dive, Repel e quatro Master Balls. Os percursos a partir desses pontos foram jogados pelos controles. Os saves do torneio e da caverna pertencem a percursos distintos. A integração no player e a publicação cabem à IA 1. [Leituras por edição](provas/resultados.json) · [Arquivos de prova](provas/)
