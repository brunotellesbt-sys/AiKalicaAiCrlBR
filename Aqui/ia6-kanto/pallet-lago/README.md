# Porto de Pallet · revisão do cais, da margem e da mata

**Como chegar.** Entre em Pallet pelo canal da Rota 21 Norte. Na margem direita do canal, suba no gramado ou na ponta de madeira. Caminhe até a porta central. A tábua curta em frente à entrada agora é piso. Dá para seguir a pé pelos dois lados do prédio.

A revisão usa o [projeto completo do Porymap](../../../Porymap/Journey-Gen1-4.zip), a [montagem](../../../mods/hoenn/gen1-4-pallet-lago/README.md) e a [dupla de distribuição](../../../roms/README.md). Base do #288, com a revisão das margens do #284 incorporada. Casos 05 e 12 do alerta #234.

## Comparação no mGBA

Capturas nativas de 240 × 160. As imagens de origem foram obtidas na Normal do #288. Os dois resultados usam o Continue com uma bateria salva na edição anterior.

| Ponto de Pallet | Antes | Normal | Hard |
|---|---|---|---|
| 22,27 · copas ao sul | ![](Normal/sul-antes.png) | ![](Normal/sul.png) | ![](Hard/sul.png) |
| 13,26 · boné e margem | ![](Normal/lago-antes.png) | ![](Normal/lago.png) | ![](Hard/lago.png) |
| 24,26 · caminho até a mata | ![](Normal/leste-antes.png) | ![](Normal/leste.png) | ![](Hard/leste.png) |
| 18,25 · antiga passagem sob o cais | ![](Normal/tablado-antes.png) | ![](Normal/tablado.png) | ![](Hard/tablado.png) |
| 17,25 · lado esquerdo | ![](Normal/esquerda-antes.png) | ![](Normal/esquerda.png) | ![](Hard/esquerda.png) |
| 19,25 · lado direito | ![](Normal/direita-antes.png) | ![](Normal/direita.png) | ![](Hard/direita.png) |
| 22,21 · lateral leste | ![](Normal/fundo-antes.png) | ![](Normal/fundo.png) | ![](Hard/fundo.png) |
| 11,24 · quina da madeira | ![](Normal/ponta-antes.png) | ![](Normal/ponta.png) | ![](Hard/ponta.png) |

A sobreposição relatada no celular não apareceu no recorte central de 40 pixels do boné parado no mGBA. Na versão antiga a borda encostava no contorno. A correção retirou toda a faixa sob o cais, inclusive a água com ondas invertidas. A linha 25 ficou seca a partir de x=11. A margem oeste usa a peça vertical do próprio canal. O teste confirma que o boné coincide com o de uma posição livre mais ao sul.

## Movimento e persistência

| Percurso | Normal | Hard |
|---|---|---|
| Água → madeira | ![](Normal/madeira-surf.png) ![](Normal/madeira.png) | ![](Hard/madeira-surf.png) ![](Hard/madeira.png) |
| Canal → grama | ![](Normal/desembarque-surf.png) ![](Normal/desembarque.png) | ![](Hard/desembarque-surf.png) ![](Hard/desembarque.png) |
| Entrada e interior | ![](Normal/acesso.png) ![](Normal/dentro.png) | ![](Hard/acesso.png) ![](Hard/dentro.png) |
| Cerca dos dois lados da divisa | ![](Normal/cerca.png) ![](Normal/cerca-norte.png) | ![](Hard/cerca.png) ![](Hard/cerca-norte.png) |
| Encontro e retorno após captura e Continue | ![](Normal/pelipper/encontro.png) ![](Normal/pelipper/volta.png) | ![](Hard/pelipper/encontro.png) ![](Hard/pelipper/volta.png) |

- Foram usadas nove baterias antigas por edição. As cinco posições em Surf que viraram piso ou grama retomaram a pé nas mesmas coordenadas. O jogador na Rota 21 retomou em Surf e voltou ao canal. Todos os casos passaram por novo SAVE e reinício.
- O teste exige ida e volta em (13,26) ↔ (13,27), passagem pelas linhas 25 e 26, volta pela lateral leste, limite nas árvores e acesso a 76.41 pela porta em (18,23). O NPC do porto permaneceu sobre a madeira.
- A prova antiga de encontros procurava água em x=11–17 na linha 25. A amostra de sete casas passou para x=10, y=23–29. Em ambas as edições houve captura de Pelipper em (10,27), seguida de SAVE, Continue e retorno à Rota 21 Norte. As tabelas de encontros são as mesmas.

| Edição | SHA-256 da ROM | Execuções |
|---|---|---|
| Normal | `43549e600774cecd1c127b2b373631709055962ad07cf04cf569ec75b16ef5b6` | [Campo](Normal/prova.json) · [Captura](Normal/pelipper/viagem.json) |
| Hard | `bd1c6f7a62e6bf68f54221834c928ac47650c93f7636916e978dafb6dd3afdba` | [Campo](Hard/prova.json) · [Captura](Hard/pelipper/viagem.json) |

## Repetição

Após o bloco da [montagem](../../../mods/hoenn/gen1-4-pallet-lago/README.md), use a mesma pasta temporária, Pillow e libmgba-dev. O ensaio usa o núcleo mGBA 0.10.5 sem limitador, texto rápido e cópias de saves de teste. A preparação posiciona o personagem no começo de cada trecho. Na prova de captura, fornece uma Master Ball e controla o Repel. O percurso, o desembarque, a captura e o SAVE usam os comandos do jogo.

```bash
q=Aqui/ia6-kanto/pallet-lago
cc -O2 -shared -fPIC Aqui/provas-ia2-gen1-4/rodada-144/bridge_campo.c -o "$d/ponte.so" -lmgba
cc -O2 -shared -fPIC Aqui/ia5-camaras-e-treino/golpes/estado.c -o "$d/estado.so" -lmgba
for ed in Normal Hard; do
    python3 -B "$q/campo.py" "$d/ponte.so" "$d/$ed" "$ed" "$d/base" roms
    python3 -B "$q/captura.py" "$d/estado.so" "$ed" "$d/$ed/pelipper"
done
```
