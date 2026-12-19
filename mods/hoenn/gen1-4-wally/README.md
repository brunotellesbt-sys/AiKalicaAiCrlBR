# Gen 1–4 · Fallarbor e Wally

[Imagens e testes no mGBA](../../../Aqui/ia5-camaras-e-treino/wally/README.md) · [Hashes](manifest.json) · [Células no Porymap](grade.tsv)

A base é o par de [Fire Emerald](../gen1-4-fire-emerald/README.md) do #294, commit `f557a1e0`. Com Python, Pillow, binutils-arm-none-eabi e o ambiente do Porymap, execute na raiz. Use uma saída nova.

```sh
python3 tools/porymap/instalar.py
export PATH="$HOME/.local/bin:$PATH"
python3 mods/hoenn/gen1-4-wally/montar.py /caminho/roms-294 /caminho/saida
```

O montador verifica os hashes, prepara eventos e bancos nas duas edições, aplica as seis grades pela API do Porymap e compara a reexportação. A saída inclui os dois pares de patches BPS de ida e volta, as ROMs e o ZIP editável. A ordem de distribuição está em [gen1_4_downloads.py](../../../tools/hoenn/gen1_4_downloads.py).

## Fallarbor

- J14, J29 e J30 fecham as árvores, a borda inferior das duas lagoas e o caminho. A linha superior do ginásio usava quatro blocos de encosta. O novo bloco 39C usa as metades internas dos cantos do telhado.
- Fallarbor e a Rota 114 compartilham uma cópia do banco secundário em `0x11C0374…0x11C698B`. Os blocos 380–39B usam a fachada de Cinnabar sobre o chão local. Os blocos 39D–39F invertem a borda da água e mantêm a superfície animada. Os outros mapas conservam os bancos originais.
- A porta (6,22) da cidade 0.13 leva à sala 96.11, J871. A nova tabela do grupo 96 começa em `0x38F4AC` e preserva os onze mapas anteriores. O ingresso usa uma variável temporária da visita. O evento só marca `0x1054` depois que a bolsa recebe o item 795.
- A rotina de evolução em `0x1C931C` aceita a exceção Scyther (123) com Black Augurite (795) para Kleavor (900). O restante passa pelo filtro original. A exceção não acrescenta Kleavor às tabelas de encontros.

## Costa

Em J657, o porto de Seven Island ganha a faixa de pedra que faltava entre o mar e o paredão. As duas metades usam a encosta local. A fileira 8 conserva Surf, a 9 continua bloqueada e a escada não muda. Em J31, o trecho da Rota 115 visto de J1835 tem três curvas de espuma, topo de encosta sobre areia e sete palmeiras terminadas. Os blocos usados nos dois conjuntos gráficos estão em [orlas.py](orlas.py).

## Batalhas

A rotina em `0x4EAC00` identifica os dois registros por ponteiros exclusivos de equipe. O 1768 serve ao duelo de Petalburg e o 1761 ao ginásio de Lilycove. A soma das 24 insígnias limita a equipe a seis. O gerador de golpes, os níveis, a dificuldade e a escolha de formas por nível continuam a cargo do motor de cada ROM. Para as evoluções por amizade sem nível próprio, a montagem mantém Azurill até o nível 9, Budew até o 17 e Togepi até o 19.

A vitória em Petalburg evita o estado de captura e retorna ao ginásio para a despedida. Os registros de Wally nas duas batalhas são independentes. O PWT e as edições Gen 1–9 conservam suas equipes.
