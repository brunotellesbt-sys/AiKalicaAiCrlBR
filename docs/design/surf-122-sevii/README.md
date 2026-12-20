# Rota 122, Six Island e Mirage Island

As imagens abaixo são capturas do mGBA na Normal. Os arquivos de [Normal](../../../mods/hoenn/gen1-4-surf-122-sevii/provas/Normal.zip) e [Hard](../../../mods/hoenn/gen1-4-surf-122-sevii/provas/Hard.zip) reúnem as telas, baterias de teste e os percursos em `campo.json`. Consulte a [montagem](../../../mods/hoenn/gen1-4-surf-122-sevii/README.md) e o [Atlas usado pelo player](../../../mods/hoenn/gen1-4-surf-122-sevii/atlas.png).

## Rota 122

O Atlas já sabia o nome da rota, mas o traço azul parava nas margens da ilha. O desenho agora acompanha os dois lados do Monte Pira. O GPS marca (87,81) a oeste e (92,81) a leste durante a passagem. O teste percorreu as colunas 4 e 34 de y=6 até y=34 e voltou.

| Leste, visão geral | Oeste, zoom |
|---|---|
| ![Rota 122 na visão geral](leste-1x.png) | ![Canal oeste no zoom](oeste-2x.png) |

## Six Island

O cursor da segunda foto apontava para o lado leste de Six Island. Water Path só tinha saídas para oeste e cinco pedras bloqueavam o acesso à rota principal. O novo canal alcança a Rota 72 e permite o regresso à ilha.

| Save anterior na Rota 72 | Mesma posição com Continue | Retorno a Water Path |
|---|---|---|
| ![Barreira anterior](recife.png) | ![Abertura para oeste](abertura.png) | ![Chegada a Water Path](retorno.png) |

| Extremidade leste do canal | GPS no meio do canal | Rota principal |
|---|---|---|
| ![Fim do braço de Water Path](canal-55.png) | ![Ligação no mapa ampliado](gps-39-2x.png) | ![Rota 72](mar-1x.png) |

A revisão cobriu as cinco faixas nos dois sentidos, a aproximação por uma bateria salva junto ao recife antigo e a volta pelo canal. Antes e depois de cada uma das 13 travessias, o teste comparou os 77 blocos de uma janela de 11 × 7 com a passagem esperada. O contador de buffers temporários voltou a zero em cada travessia.

## Mirage Island

A ilha deixou de depender do sorteio diário e da equipe. O ponto (117,96) fica ao norte da linha de Surf da Rota 130. O nome aparece nas duas escalas.

| Visão geral | Zoom |
|---|---|
| ![Nome da Mirage Island](mirage-1x.png) | ![Localização ampliada](mirage-2x.png) |

| Mar na edição anterior | Continue na praia | Continue na grama | Volta ao mar |
|---|---|---|---|
| ![Antigo mar](mar-antigo.png) | ![Praia ao sul](praia.png) | ![Grama da ilha](grama.png) | ![Surf novamente](reembarque.png) |

O save antigo em (42,5) retoma em Surf em (41,31). O percurso passa pela praia, pela escada e pela grama até (39,7). Após salvar pelo menu e reiniciar o emulador, o jogador permanece a pé no mesmo lugar. A volta usa o comando normal de Surf.

Na revisão das bordas, o primeiro recorte da ilha deixava pedaços de rocha a oeste e ao sul. A versão final inclui as duas metades de cada pedra. A conferência combinou os mapas completos dos três layouts editados e os percursos no mGBA. Foram 277 passos verificados por edição. O teste de compatibilidade cobre baterias do jogo, sem garantia para estados instantâneos do emulador.
