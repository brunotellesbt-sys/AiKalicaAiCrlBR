# Portos de Kanto e Sevii

**Seven Island** · Um único bloco da escada virou encosta. O canto superior esquerdo do telhado prolonga a faixa de rocha da peça vizinha e deixa o mar aparecer pela fresta. A escada conserva as duas colunas sobre o cais.

![Seven](seven.png) ![Two Island](parede.png)

**Cinnabar** · O caminho contorna a placa e continua sob o telhado. **Pallet** · O lago continua na frente da casa. A peça central é piso e as copas ao sul estão completas.

![Cinnabar](cinnabar.png) ![Pallet](passarela.png) ![Árvores](arvores.png)

[Provas Normal e Hard](provas.zip) · [Montagem](../../../mods/hoenn/gen1-4-portos-vara/README.md) · [225 blocos em 12 mapas](../../../mods/hoenn/gen1-4-portos-vara/grade.tsv)

O diretório campo no ZIP contém as capturas e os registros de cais.py nas ROMs finais. As posições iniciais usam warp. O controle faz o desembarque pelos dois lados em Pallet, a entrada e a saída da casa, o Continue e nove desembarques nas ilhas. A chamada nativa testa os níveis 1, 50 e 100 com os três repelentes, um passo restante, contador zerado e isca.

O ZIP também preserva os registros da montagem anterior aos ajustes finais de Seven. Abertura reúne oito partidas com os quatro protagonistas. laboratorios.py prepara o evento em Pallet e Littleroot, verifica que a cena do laboratório não dá a vara e registra duas conversas em casa com a mãe, com e sem vara prévia. Lojas registra compras e renovação de cada repelente. Cada JSON identifica a ROM usada. Não reproduzi o recorte da cabeça como um defeito independente na bateria antiga.

```sh
python3 -B Aqui/ia6-kanto/portos-vara/cais.py /caminho/ponte.so /tmp/campo/Normal Normal
python3 -B Aqui/ia6-kanto/portos-vara/laboratorios.py /caminho/ponte.so roms /tmp/abertura Normal
```

Repita com Hard. O segundo comando usa a bateria 2/RED/jogo.sav criada pelo roteiro de abertura da IA 1.
