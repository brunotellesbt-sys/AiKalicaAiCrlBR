# Fallarbor · Encosta do museu e mata do ginásio

[Pedido no #368](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/368#issuecomment-8307411796) · [Montagem e testes](../../../mods/hoenn/gen1-4-mata-fallarbor/README.md) · [Projeto do Porymap](../../../Porymap/Journey-Gen1-4.zip)

À esquerda, a base do #410. À direita, o primeiro enquadramento após abrir a bateria anterior na atualização. Capturas do mGBA na mesma posição, ampliadas 2×.

1. **Museu, (1,26)**. A primeira árvore recua uma casa. O personagem fica visível e a encosta da 114 termina com a curva fechada.
2. **Ginásio, (19,22)**. A mata termina com copas e troncos inteiros. A faixa de terra junto à calçada continua livre.
3. **Rota 113, (0,18)**. O beiral mantém a cor do telhado e o chão entre as árvores conserva a mesma textura durante a travessia. A passagem atrás da copa nessa rota continua aberta.

## Normal

![Antes e depois do museu, ginásio e Rota 113 na Normal](Normal.png)

[Baterias de teste, mapas inteiros e capturas da Normal](Normal.zip) · SHA-256 da ROM `54a9fd36cf79910d7b5e29219d9c33ce96fd87917bb4897918598463d1fcc8dd`

## Hard

![Antes e depois do museu, ginásio e Rota 113 na Hard](Hard.png)

[Baterias de teste, mapas inteiros e capturas da Hard](Hard.zip) · SHA-256 da ROM `e328f4ffa2eef400f493def05e3fd5ce9971c61de3dbd9438dc04df67afab8fb`

## Como a revisão foi feita

- As baterias de teste partiram do save de 24 insígnias de cada edição. O preparo usou viagem por script e Repel. Depois, o teste usou os controles para andar, atravessar as duas divisas nos dois sentidos, verificar os bloqueios e salvar pelo menu. O quarto ponto fica na 114 em (39,25).
- Antes de andar, a janela restaurada da versão anterior foi comparada com uma visita nova à área. Após o retorno, o teste salvou de novo, reiniciou o mGBA e confirmou janela e posição. Os arquivos `resumo.json` registram os trajetos e hashes. As baterias são exemplos de teste. Para jogar, mantenha seu próprio save.
- Os arquivos J14, J29 e J30 representam os mapas completos com o primeiro quadro dos objetos fixos. Personagens variáveis e fases de eventos dependem da partida. As outras imagens são capturas do emulador.
- A regressão em [Game Stability](../../../tools/stability/campo_decisoes.py) compara uma faixa de 64 × 56 pixels junto às árvores em cada direção. A verificação [das ROMs finais](../../../tools/stability/decisoes.py) cobre a mata, as conexões, o beiral e o desenho de fundo das três câmeras.
