# L2 · Provas da praia e do caminho a pé

[Normal](Normal.zip) · [Hard](Hard.zip) · [Antes e depois](../../docs/design/praia-dewford/README.md) · [Montagem](../../mods/hoenn/gen1-4-praia-dewford/README.md)

O [teste no mGBA](../../mods/hoenn/gen1-4-praia-dewford/provar.py) prepara as posições de partida. Depois usa os controles do jogo, o menu de salvar e Continue. Cada ZIP contém 18 baterias de 128 KiB, imagens e `teste.json` com os hashes e os percursos. Cada linha de percurso registra a posição inicial (grupo, mapa, x, y), as direções, o uso de Surf e se o passo deve ser bloqueado. Cada edição passou por 162 passos e cinco testes de bloqueio.

| Arquivos de cada par | Ponto de partida no #329 | Depois de abrir o mesmo save |
| --- | --- | --- |
| banca e ponte | Rota 107 (3,11) e (5,15) | A pé. Espuma contínua junto ao toldo e à entrada da ponte. |
| casa e placa | Cinnabar (14,1) e (22,6) | A pé. Volta pela lateral direita da placa. |
| norte, quina e leste | Cinnabar (19,0), (23,0) e (23,4) | Surf passa para caminhada na mesma casa. |
| mar | Rota 20 (0,4) | Continua em Surf, com a margem de Cinnabar à esquerda. |

Em cada caso, o teste abre o save anterior, anda até outro ponto, salva, reinicia, volta pelo caminho inverso e confere a posição. As provas adicionais incluem o percurso de (12,1) até (22,6) pela nova margem e a volta sob o beiral, a subida e a descida da ponte e a passagem de Surf entre Cinnabar e a Rota 20. As duas faces da placa, a parede do ginásio, o poste da banca e o recife continuam sólidos. A prova cobre saves do jogo, sem testar estados instantâneos do emulador.

## Triagem do Porymap

Nenhum alerta nos cinco recortes da dupla. Coordenadas inclusivas. Os relatórios registram os hashes das ROMs e o projeto conferido.

| Mapa e recorte | Câmera | Relatório |
| --- | --- | --- |
| 0.22 (2,12)–(5,16) | Rota 107 | [Banca](0.22-2.json) |
| 37.8 (12,0)–(23,7) | Cinnabar | [Passagem](37.8-12.json) |
| 37.38 (0,0)–(0,7) | Cinnabar | [Rota 20 e Surf de y=2 a y=7](37.38-0.json) |
| 37.8 (22,0)–(23,7) | Rota 20 | [Margem leste](37.8-22.json) |
| 37.8 (14,0)–(23,1) | Rota 21 Sul | [Margem norte](37.8-14.json) |
