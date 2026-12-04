# Continue nas sete pousadas antigas de Sevii

As sete pousadas portuárias permitem recuperar uma partida gravada no interior. Nas edições Gen 1–4 Normal e Hard, todas as 14 partidas de teste saíram para o cais da ilha correta. Ao usar a porta pelo lado de fora, o jogador entrou no terminal atual. Depois de voltar ao cais, foi possível gravar, fechar o emulador, escolher Continue e caminhar outra vez. A planilha da IA 3 passa de 185 a 192 mapas com prova nas duas edições. [Coordenadas dos 14 percursos](rotas.tsv) · [Fila marítima](../triagem.tsv)

![Na Ilha Um e na Ilha Quatro, o jogador reabre a partida na pousada, sai para o cais, entra no terminal atual e caminha após reabrir o segundo save.](sevii.png)

## Qual partida foi testada

A base do repositório foi `67b94cf1ed3d7e7aab4c7829811d61d59553941b`. Para cada edição, partimos de uma cópia do save público da viagem regular à Frontier do PR #143. O único atalho foi preparar o destino inicial de Continue dentro de cada pousada, na casa (4, 6). A própria ROM do #143 gravou o save da pousada pelo menu SAVE. A ROM do #147 abriu esse arquivo idêntico em um novo processo. Isso testa a compatibilidade desse cenário entre as duas versões. A origem é uma partida de teste preparada para cada ilha. [Saves de origem e hashes das ROMs do #143](../../../../mods/hoenn/frontier-dex-habitats/validation.json) · [Hashes das candidatas do #147](../../../../mods/hoenn/coastal-frontier/validation.json)

| Edição | SHA-256 da ROM que gravou na pousada | SHA-256 da ROM que reabriu e saiu |
| --- | --- | --- |
| Normal | `11c5dc1fca8dffc62ead8d038b46d90b7ce592bb66750d4d1941f77f4733304a` | `049122615e2edb5a506521abcb41174f548d5952265c6525f2b07686f2bbb550` |
| Hard | `e49004dd4cb8af57025f23b6a9d21e14a1402ac5d98c61ba673f002237fc31c4` | `51638913bf492024b18b83a0c3e6195b857333f5915267da2de67eb27eb2d4cd` |

## O que acontece na saída

No RetroArch 1.20.0 com núcleo mGBA 0.10.5, conferimos **START → OPTION → TEXT SPEED → FAST** e usamos o fast-forward nativo. O jogador saiu pela casa (4, 7) de cada pousada. No exterior, caminhou pelo cais antes de entrar no terminal. A porta abriu a casa (11, 14) do terminal correspondente. Depois do retorno, o contador do save chegou a 39. O arquivo original da Frontier tinha contador 37 e o save da pousada, 38. Registramos os botões, os quadros, os hashes dos saves, os mapas ativos e as coordenadas. [Registros por edição e ilha](percursos.json.gz) · [160 capturas nativas de 240 × 160](telas.zip)

Na Ilha Quatro, Leaf abordou o jogador na chegada a (5, 34). Avançamos dez telas de diálogo com A. A cena terminou em (4, 34), de onde o jogador caminhou até (3, 34) e voltou à porta. Na segunda visita, o jogo reabriu no cais em (5, 34) e aceitou o primeiro passo até (4, 34). A mesma sequência ocorreu na Normal e na Hard. [Coordenadas antes e depois da conversa](rotas.tsv)

A leitura das portas fixas dos 2.047 mapas de cada candidata encontrou uma saída em cada pousada e zero portas com destino a elas. A porta exterior de cada ilha aponta para o terminal atual. Por isso a fila mantém as sete entradas como `somente_volta_no_grafo`. A classificação se refere às portas fixas e a prova em jogo começa dentro da pousada. A IA 1 pode repetir esses casos se a integração alterar as portas ou o layout compartilhado. [Verificador das portas compiladas](verificar.py) · [Teste histórico dos interiores de compatibilidade](../../../../tools/hoenn/validate_sevii_harbors.py)

## Quanto o fast-forward poupou

Na Ilha Um, cronometramos a saída da pousada, um passo para a esquerda e a espera final. Cada par usou o mesmo save e terminou na mesma casa (24, 6) de Treasure Beach. As velocidades foram medidas em ordem inversa na Hard. O trecho consumiu 469 quadros e cerca de 75% menos tempo de relógio a 4× nas duas ROMs. [Medições individuais](velocidade.json)

| Edição | Velocidade normal | Fast-forward 4× |
| --- | ---: | ---: |
| Normal | 7,8518 s | 1,9675 s |
| Hard | 7,8516 s | 1,9636 s |

## Como repetir

A partir da raiz do repositório, gere uma cópia de partida para a edição e a ilha escolhidas. O caminho de saída deve ser novo. Os nomes de ilha aceitos são `One`, `Two`, `Three`, `Four`, `Five`, `Six` e `Seven`.

```sh
python Aqui/provas-gen1-4/ia3/pousadas-sevii/preparar_save.py Normal Four inicio.sav
```

1. Importe a bateria na ROM do #143 da mesma edição. Escolha Continue, confira o texto FAST nas opções e grave pelo menu SAVE na pousada.
2. Feche o emulador e importe a bateria que o jogo acabou de gravar na candidata do #147. Abra por Continue, saia pela porta ao sul e avance a conversa de Leaf caso ela apareça.
3. Caminhe no cais e volte à porta. Entre no terminal atual e saia de novo. Grave no cais, feche o emulador e reabra a partida. Dê um passo à esquerda e confira a posição na tabela.

Para conferir as provas arquivadas, execute o comando abaixo com Python e Pillow. Acrescente `--rom caminho.gba` uma vez por candidata para também verificar os destinos físicos das portas nas ROMs identificadas pelo hash.

```sh
python Aqui/provas-gen1-4/ia3/pousadas-sevii/verificar.py
```
