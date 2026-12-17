# Rota 114 · A curva para o mar

Na edição Normal `78333025` e na Hard `a537fb50`, use Surf na parte baixa do rio, contorne a pedra e siga para oeste junto à margem sul. A passagem desce para o mar. A cachoeira fica a leste e não é requisito para sair pelo braço novo.

| Margem do rio | Entrada da foz | Saída sul |
| --- | --- | --- |
| ![Rio na Normal](rio.png) | ![Depois da divisa na Normal](foz.png) | ![Entre recifes na Hard](saida.png) |

## Por que o traçado mudou

O [piloto da IA 2](../../../../provas-ia2-gen1-4/piloto-rio-114/FAIXA.md) prolongava Sea211. Em 162 de 192 casas o GPS saía do azul. No [primeiro ensaio da IA 3](../piloto/README.md), nenhuma das 362 casas de água coincidia com a rota desenhada. As duas propostas ficam arquivadas.

A nova curva alcança a água já desenhada em (14–16,77). São **159 casas de Surf conectadas**, todas sobre o azul nas duas escalas. Os 533 retângulos antigos e a arte do Atlas estão intactos. O marcador de 96.7 usa uma coluna de Atlas a cada oito casas e fica na mesma linha. O teste compara as quatro passagens possíveis com a posição calculada pela tabela do vizinho, inclusive as três colunas da saída sul.

Na Rota 114 a boca vira para sul na linha 18. As colunas 0 e 1 marcam (16,77) e a 2 marca (17,77), no símbolo terrestre da própria rota. Essa casa anterior do rio mantém a coluna do trecho de cima para evitar que o ponto ande na diagonal. O total de 159 cobre exclusivamente a água do mapa novo.

| Atlas 1× | Atlas 2× |
| --- | --- |
| ![Posição 15,77 em escala simples](gps-11-atlas-1x.png) | ![Mesma posição ampliada](gps-11-atlas-2x.png) |

## O que foi executado

- Cada edição partiu de quatro baterias. Duas vêm do #253, com zero insígnias e Squirtle de nível 5 com e sem Waterfall. As outras duas vêm do #254, com 24 insígnias. A viagem começa e termina em 0.29 (0,16). O controle só passa pela boca editada do rio, por 96.7 e pela primeira casa da nova ligação em 92.74 (24,0).
- Foram oito viagens completas, 512 passos, 32 mudanças de mapa e 48 salvamentos pelo menu com reinício e Continue. A cada etapa a bateria anterior precisa sobreviver no outro slot. O teste valida os setores, a sequência, as coordenadas, o Surf, os comandos e os pixels do marcador. Há 416 capturas do Atlas nas viagens completas.
- Em cada divisa, a câmera acompanha a mesma textura em seis quadros. O teste exige deslocamento progressivo de 16 pixels. Em sete posições por viagem foram registradas oito amostras da água. A troca de banco e a altura são conferidas no percurso pelas leituras de layout, grade e movimento.
- A Normal teve um [encontro com Chinchou](chinchou.png) no trecho iniciado no passo 12, sem Waterfall. Essa tentativa foi interrompida na batalha e preservada. O percurso recomeçou da mesma bateria. A prova não cobre o resultado da luta nem todas as espécies, varas e indicações da Pokédex.
- O número de passos até os pontos de referência em Cinnabar (317) e na Rota 115 (51), a partir de (1,18), foi obtido só pelo grafo de Surf recíproco das ROMs. As áreas prontas ficaram fora do percurso no emulador. A entrada sul foi atravessada pelo centro. As duas casas laterais foram conferidas pelos dados da ROM.

## Panoramas da área nova

O panorama usa posicionamento assistido para reunir a área inteira. As viagens de controle e salvamento foram feitas em sessões independentes.

| [Normal](Normal.png) | [Hard](Hard.png) |
| --- | --- |
| ![Foz na Normal](Normal.png) | ![Foz na Hard](Hard.png) |

## Reprodução

A [montagem](../../../../../mods/hoenn/gen1-4-foz/README.md) explica como reconstruir o par. Para repetir no mGBA, use a biblioteca de testes do projeto em `BRIDGE`, uma pasta vazia e a raiz do repositório. Os encontros podem mudar de tentativa.

```sh
set -eu
p=Aqui/provas-gen1-4/ia3/rota114/braco
d=$(mktemp -d)
cp roms/Pokemon-Journey-Gen1-4-*.gba mods/hoenn/gen1-4-foz/manifest.json "$d/"
for ed in Normal Hard
do
  for caso in sem com oeste volta
  do
    python3 "$p/campo.py" "$BRIDGE" "$d" "$d/provas" "$ed" "$caso"
  done
done
python3 "$p/panorama_foz.py" "$BRIDGE" "$d" "$d"
python3 "$p/arquivar.py" "$d/provas" "$d/campo.zip"
```

Em [campo.zip](campo.zip), cada pasta edição/caso/tentativa contém o registro original. A chave `files` aponta cada anexo para `blobs/<sha256>` dentro do arquivo. O [teste](../../../../../tools/hoenn/test_foz_114.py) lê e valida esses bytes. A [prova do navegador](../../../../../mods/hoenn/versions-validation/browser-gen1-4-atlas-campaign/browser-versions.json) trata do site local antes da publicação.
