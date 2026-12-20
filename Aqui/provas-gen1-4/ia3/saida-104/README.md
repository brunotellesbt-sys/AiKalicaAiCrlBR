# Rota 104 · Passagem de Surf a oeste do barco

Ao lado do barco do Sr. Briney, siga para a esquerda. A abertura de cinco casas leva ao braço horizontal de Petalburg Coast, identificado no jogo pela placa **Route 38**. Na fileira central são 17 passos desde a posição da foto até o cruzamento com o canal norte. Dali é possível seguir a rota ou voltar ao barco.

| Antes, no #307 | Mesma posição após o Continue | Entrada no braço existente |
|---|---|---|
| ![Recife à esquerda do jogador](Normal/antes.png) | ![Água livre entre as pontas do recife](Normal/aberto.png) | ![Placa Route 38](Normal/L47-depois.png) |

| Atlas na Rota 104 | Mesmo ponto em Petalburg Coast | Cruzamento |
|---|---|---|
| ![Marcador perto do canto sudoeste de Hoenn](Normal/rota104-atlas-2x.png) | ![Marcador preservado depois da divisa](Normal/petalburg-atlas-2x.png) | ![O canal ao sul entra na rota horizontal](Normal/braco.png) |

## O que foi medido

O [percurso](campo.py) parte da bateria `barco-depois.sav` da própria edição no [#299](../../../../mods/hoenn/gen1-4-mar-aberto/provas/). No #307, primeiro o jogador tenta atravessar o recife fechado e salva pelo menu. O Continue na nova ROM mantém Surf e a posição (2,47). O teste volta a salvar na última coluna da Rota 104, na primeira de Petalburg Coast e ao voltar ao barco. Em cada retomada verifica mapa, posição, layout ativo, água, altura, controle e Surf.

A segunda partida parte desse SAVE da costa e recua até (22,20). Assim o recife em x=31 fica fora da janela salva. No #307, o trajeto chega a (30,20) e esbarra na pedra. Com a mesma bateria, a nova ROM permite atravessar para leste e voltar. As duas provas usam só o controle para deslocar e salvar. Os arquivos são baterias de teste. Preserve seu próprio save.

| Prova no mGBA | Normal | Hard |
|---|---|---|
| Rota 104 → mar | [Antes](Normal/L47-antes.png) · [Durante](Normal/L47-durante.png) · [Depois](Normal/L47-depois.png) | [Antes](Hard/L47-antes.png) · [Durante](Hard/L47-durante.png) · [Depois](Hard/L47-depois.png) |
| Mar → Rota 104 | [Antes](Normal/R47-antes.png) · [Durante](Normal/R47-durante.png) · [Depois](Normal/R47-depois.png) | [Antes](Hard/R47-antes.png) · [Durante](Hard/R47-durante.png) · [Depois](Hard/R47-depois.png) |
| Cinco fileiras, limites e retorno | [71 ações](Normal/campo.json) · [SAVE do barco](Normal/antigo.sav) | [71 ações](Hard/campo.json) · [SAVE do barco](Hard/antigo.sav) |
| Retomada pelo lado do mar | [22 ações](Normal/oeste/campo.json) · [Bloqueio](Normal/oeste/oeste.png) · [Abertura](Normal/oeste/aberto.png) | [22 ações](Hard/oeste/campo.json) · [Bloqueio](Hard/oeste/oeste.png) · [Abertura](Hard/oeste/aberto.png) |
| [Atlas pelo menu](mapa.py) | [1×](Normal/petalburg-atlas-1x.png) · [2×](Normal/petalburg-atlas-2x.png) · [Leituras](Normal/atlas.json) | [1×](Hard/petalburg-atlas-1x.png) · [2×](Hard/petalburg-atlas-2x.png) · [Leituras](Hard/atlas.json) |

Os nomes L45 a L49 indicam a ida e R45 a R49, a volta. O trecho muda o cabeçalho antes de trocar as coordenadas. O registro `crossings` guarda o quadro em que a posição passa a pertencer ao destino. A captura intermediária ocorre sete quadros depois, durante a rolagem. O teste exige três imagens distintas em cada uma das dez travessias.

As capturas e baterias correspondem ao [par Gen 1–4 desta montagem](../../../../mods/hoenn/gen1-4-saida-104/README.md). A inspeção se restringiu à saída da foto e ao trecho de conexão. A mata do caso 04 em (38,15), do lado oposto da Rota 104, continua coberta pelas provas anteriores.

## Câmera na volta à Rota 104

Na primeira montagem, a 16ª coluna da janela de desenho substituía os últimos pixels da Rota 38 antes de o jogador terminar o passo. A mata da direita aparecia no limite esquerdo da tela. A comparação abaixo usa a mesma fileira, sete quadros após a mudança de coordenadas.

| [Primeira montagem](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/commit/8bf14f1f88f87aa4c50967070bf56db7a65f86ee) | Versão corrigida |
|---|---|
| ![Mata à esquerda](https://raw.githubusercontent.com/brunotellesbt-sys/AiKalicaAiCrlBR/8bf14f1f88f87aa4c50967070bf56db7a65f86ee/Aqui/provas-gen1-4/ia3/saida-104/Normal/R47-durante.png) | ![Mar preservado durante a rolagem](Normal/R47-durante.png) |

O teste `test_return_scroll_keeps_the_departing_sea_column` compara as cores das seis colunas de pixels à esquerda abaixo da placa nas fileiras 45 a 49. Ele rejeitou os dez retornos anteriores, inclusive na Hard. Agora a faixa contém somente as cores da água e dos recifes.

## Ensaio adicional da rotina de Continue

O [ensaio em ARM](ensaio_continue.py) executa as instruções da ROM até a entrada da rotina anterior de Continue. Para testar os limites da correção, ele varia coordenadas, altura e janela de visão em cópias na memória. Os arquivos de SAVE permanecem intactos. Os números abaixo contam cenários sintéticos por edição, inclusive combinações de controle fora da água. As partidas com reinício completo estão nas tabelas do mGBA.

| Trecho | Cenários por edição | Resultado em Normal e Hard |
|---|---:|---|
| [Vermilion](../recifes-vermilion/README.md), todas as colunas de y=32 a 39, alturas 1 e 3 | 768 | 288 resgates para água livre no mesmo lado do cais. A segunda chamada manteve a posição, os objetos e a janela de visão. Os outros 480 cenários mantiveram a posição inicial. |
| Rota 104, x=0 a 10, y=36 a 59, com e sem recife antigo | 528 | 162 janelas ainda continham a barreira na posição da abertura. Só essas foram descartadas. O jogador permaneceu no mesmo lugar em todos os casos. |

Para reproduzir em um ambiente Python com Unicorn 2.1.4, a partir da raiz do projeto, execute `python3 Aqui/provas-gen1-4/ia3/saida-104/ensaio_continue.py`.
