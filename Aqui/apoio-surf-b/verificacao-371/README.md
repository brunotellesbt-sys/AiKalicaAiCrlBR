# IA B · Ever Grande após o #371

[Aviso de apoio à IA A](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/363#issuecomment-8207070827) · [Coordenação da integração](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/363#issuecomment-8217767082) · [Guia de Hoenn e do Atlas com a comparação noturna](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/blob/3e9b14cc583d7ae651038ffb1701c598df7fb3f1/Aqui/apoio-surf-b/LEITURA.md)

Esta conferência independente usa a base do #371, commit `a6b21cd`. A IA A ficou com a montagem a integrar em `main`. Os arquivos deste diretório permitem comparar o resultado dela com a montagem de referência da IA B, sem substituir a ROM ou o projeto do Porymap.

## O que observar no mGBA

À esquerda está o #371. À direita está a montagem local com a correção. As três linhas mostram a aproximação pelo sul, a chegada à quina e o pé da falésia. Compare cada par sob a mesma iluminação.

| Onde | Antes | Com a correção |
|---|---|---|
| Sea412 (1,0), olhando ao norte | O jogador vê mar a oeste. A encosta aparece de repente ao cruzar. | A câmera mostra a mesma encosta antes, durante e depois da travessia. |
| Coast04 (0,7), chegando de Sea412 | O personagem fica em pé na água. | O Surf continua ativo na quina, inclusive ao salvar pelo menu e carregar pelo Continue. |
| Ever Grande (38,70), subindo de (38,71) | O jogador desembarca na água junto à rocha. | O Surf continua ativo e a rocha barra o passo seguinte para o norte. |

### Normal

![Aproximação, quina e pé da encosta em Normal](../../../docs/design/apoio-surf-b/verificacao-371/Normal.png)

### Hard

![Aproximação, quina e pé da encosta em Hard](../../../docs/design/apoio-surf-b/verificacao-371/Hard.png)

## Provas da integração

[Normal.zip](Normal.zip) e [Hard.zip](Hard.zip) contêm as capturas originais, os passos e uma bateria de teste por edição. Se usar a bateria, faça isso em uma cópia separada do jogo. Cada JSON traz o SHA-256 da ROM correspondente. O teste local usou bateria de 24 insígnias, posicionamento no início dos trechos e repelente, com movimento pelos controles. A campanha desde o início fica fora deste teste.

| Gen 1–4 | Base #371 | Após Porymap | Após câmera |
|---|---|---|---|
| Normal | `bac9cdde` | `07bb333d` | `51a0ed69` |
| Hard | `508748e9` | `090d0c44` | `1f288ffe` |

Os [hashes completos](camada.json) identificam também os patches de ida e volta calculados na montagem de referência. Se a base avançar, compare a camada reconstruída a partir do #371, antes de aplicar outras mudanças.

1. Os dois layouts editados no Porymap foram aplicados ao projeto do #371. A migração conferiu 11.741 arquivos, 2.127 mapas, 1.751 layouts e 10.688 eventos. Foram 48 correções de altura em J1525 e 14 em J9. Uma segunda montagem modificando apenas essas 62 casas e aplicando a câmera produziu ROMs idênticas.
2. O leitor do #369 tinha 45 entradas. A entrada de Sea412 usa o antigo fim da tabela em `0x46EAC8`. A estampa de oito bytes em `0x46EACC` foi para `0x46F600`, conservando as três referências e o desenho das câmeras anteriores. O novo fundo começa em `0x46F608`.
3. Em cada edição, os quatro estados originais reproduzem os dois desembarques. Os 130 registros da montagem corrigida mantêm Surf, cobrem as 54 casas navegáveis de Coast04 e percorrem as seis entradas nos dois sentidos. Na câmera, a comparação usa 58 × 64 pixels da encosta com deslocamento de um passo, fora da vegetação animada.

### Repetir a conferência

Com Python 3 e Pillow, rode na raiz do repositório. O primeiro comando só lê os dois ZIPs. O segundo também confere os hashes e a preservação das câmeras, usando os dois diretórios de ROMs indicados.

```sh
python3 Aqui/apoio-surf-b/verificacao-371/conferir.py
python3 Aqui/apoio-surf-b/verificacao-371/conferir.py /caminho/base-371/roms /caminho/camada-coast04/roms
```

O [índice de campo da B](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/blob/3e9b14cc583d7ae651038ffb1701c598df7fb3f1/Aqui/apoio-surf-b/divisas.tsv) separa 1.253 linhas com água livre e 34 limites. O levantamento mais amplo foi feito em etapas. Nesta rodada, apenas os trechos de Ever Grande foram jogados de novo. As demais capturas preservam os hashes originais das versões em que foram feitas.
