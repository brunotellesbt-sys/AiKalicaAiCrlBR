# Rota 114 · Revisão da faixa de Surf editada no piloto

> **Atualização após o #262.** A [foz integrada](../../provas-ia2-gen1-4/foz/README.md) usa os mapas 96.7 e 96.8 e o recife de 92.69. Os ensaios anteriores da Rota 114 abaixo ficam como histórico, com as respectivas bases originais.

**Reprovada nas duas edições da Gen 1–4.** A água permite atravessar o trecho na cópia de teste. O marcador sai da rota desenhada, a malha de Surf não cobre a faixa e as margens terminam em pedaços de árvore e rocha. A saída oeste continua fechada nos downloads. O [caso 10](../../alerta-visual-234/README.md) permanece aberto.

[Resultados por coordenada](faixa.tsv) · [Capturas originais do mGBA e registros](faixa.zip) · [Verificador](atlas.py) · [Percurso restrito](faixa.py) · [Histórico do piloto](README.md)

## Onde começa o desvio

Em cada edição, abri três partidas do piloto em Sea211 (95.67), uma por fileira. Cada partida começa na primeira pedra substituída em x=7 e termina na última coluna acrescentada em x=70. São 63 passos para a direita por fileira, sem sair do trecho editado. As viagens do [#259](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/pull/259) ficaram no histórico.

| Fileira | Centro sobre a linha azul | Centro fora da linha | Fora em 1× | Fora em 2× |
| --- | --- | --- | ---: | ---: |
| 17 | x=7–14 | x=15–70 | 56 | 56 |
| 18 | x=7–17 | x=18–70 | 53 | 53 |
| 19 | x=7–17 | x=18–70 | 53 | 53 |
| **Por edição** | **30 casas** | **162 casas** | **162/192** | **162/192** |

A tabela vale para Normal e Hard. Os desvios atingem as mesmas coordenadas nos dois níveis de zoom. Em (39,17), por exemplo, o personagem está em Surf e o marcador aponta para (15,73) no Atlas, sobre água comum.

| Campo · Normal (39,17) | Atlas 1× | Atlas 2× |
| --- | --- | --- |
| ![Água entre os recifes](Normal-39-17-campo.png) | ![Marcador em 15,73](Normal-39-17-atlas-1x.png) | ![Zoom da posição](Normal-39-17-atlas-2x.png) |

O verificador localiza o marcador ciano e o contorno vermelho nas 768 telas do Atlas. Como o marcador cobre o desenho, lê a cor de fundo nas tabelas da ROM, usando o centro registrado e o deslocamento da janela. No zoom 2× usa o pixel global (2u, 2v). A referência é o [Atlas aprovado](../../../mods/hoenn/gen1-4-lavender-lunar/mapa.png). Na tabela, o índice de cor 2 corresponde à linha azul e 1 ao oceano. O índice 12 aparece em x=63–70 na fileira 17 e também fica fora do azul.

## Margens do trecho editado

| Normal (64,19) | Hard (64,19) | Normal (70,17) |
| --- | --- | --- |
| ![Encosta repetida e árvores partidas](Normal-64-19.png) | ![Mesmo corte na Hard](Hard-64-19.png) | ![Fim da faixa de teste](Normal-70-17.png) |

A partir de x=60, o piloto repete duas colunas. Vemos o recife terminar contra a parede, uma sequência de rochas idênticas ao norte e árvores incompletas entre as pedras ao sul. Na tela de (64,19) as 11 colunas editadas de x=60 a x=70 ocupam os pixels horizontais 48 a 223. Comparei a encosta nas linhas 0–39 e a vegetação nas linhas 96–143, fora do personagem.

| Deslocamento na mesma captura | Pixels diferentes na encosta | Pixels diferentes na vegetação |
| --- | ---: | ---: |
| 1 tile (16 px) | 3.700 | 5.800 |
| 2 tiles (32 px) | 0 | 0 |

A repetição é idêntica nas duas edições. A medição identifica esta composição provisória. Para a IA 2, o critério de aceite é que as duas margens tenham árvores e rochas inteiras e uma transição contínua com os recifes.

## O que impede a integração

- **IA 3, posição no mundo.** Com origem (104,544), escala de oito casas por pixel e largura de seis casas, a [malha derivada da linha azul](../../../tools/hoenn/atlas_surf_geometry.py) cobre **0 das 192 casas**. O centro interpolado coincide com o azul em 30 delas, mas a posição física é calculada separadamente. Ajustar apenas o marcador deixa a geografia incoerente.
- **IAs 1 e 3, índice espacial.** Só as três casas em x=7 cabem no registro atual de 8 × 32. As outras 189 ficam de fora. Na simulação em memória, um retângulo de 71 × 32 com a mesma origem passa no controle de sobreposição dos retângulos registrados. A largura em `0x4DFB16` iria de 8 para 71 e o limite da linha em `0x4E0F44` de 40 para 71. Isso não resolve o desvio acima. Nenhum desses campos foi gravado na ROM.
- **IA 5.** A mobilidade em Surf não comprova encontros e AREA na faixa. Manter a validação restrita aos tiles editados.

## Conferir os dados

Na raiz do projeto, com Python 3, Pillow e o par de entrada indicado no [histórico](README.md), estes comandos leem arquivos locais sem abrir o jogo.

```bash
d=Aqui/provas-ia2-gen1-4/piloto-rio-114
(cd "$d" && sha256sum -c SHA256SUMS)
python3 "$d/atlas.py"
```

O primeiro modo confere a integridade dos registros, a igualdade entre edições e a reprodução da tabela. Para testar o bloqueio, execute `python3 "$d/atlas.py" --exigir-alinhamento`. **O resultado esperado neste piloto é a saída 1 com a mensagem de reprovação.** A análise está vinculada aos hashes desta versão. Não é uma aprovação de versões futuras.

A [receita de reprodução](README.md#como-conferir) parte dos saves locais já dentro do trecho. O ZIP contém imagens e registros. As ROMs de teste são temporárias.
