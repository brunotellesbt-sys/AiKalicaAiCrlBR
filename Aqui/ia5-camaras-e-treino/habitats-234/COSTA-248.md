# Como chegar aos encontros de Pallet, da Rota 115 e de Water Path

**18/12 · [Canal de Pallet após o #288](../../ia6-kanto/pallet-lago/README.md).** O trecho horizontal do #248 agora é gramado. Para as edições com piso no porto, use o percurso vertical em x=10, de y=29 a y=23. A nova prova registra Pelipper, captura, Continue e retorno à Rota 21 Norte. Os percursos abaixo pertencem às versões indicadas.

Em **Normal e Hard**, foi possível chegar aos seis trechos a partir do mapa vizinho, capturar, salvar, reiniciar, usar Continue e voltar pela mesma divisa. A prova usa as [duas ROMs do #248](../../../roms/README.md) com 24 insígnias. Cada linha representa uma partida por edição. As coordenadas começam em zero e indicam onde a batalha começou nessa execução.

| Origem e acesso | Normal | Hard | Pino na AREA |
| --- | --- | --- | --- |
| Rota 21 Norte · entre em Pallet pelo mar em x=8 e siga a leste na linha 25 | Pelipper (12,25) | Pelipper (17,25) | (33,48) |
| Costa 92.69 · entre na Rota 115 em (0,35) e atravesse a antiga barreira em (7,42) | Lanturn (8,43) | Lanturn (6,43) | (19,77) |
| Mesma costa · desembarque em (10,34) e suba até a grama | Pachirisu (7,6) | Pachirisu (8,6) | (19,77) |
| Green Path · entre em Water Path pela linha 8 e use Surf em (15,8) | Lumineon (16,8) | Lumineon (17,8) | (198,97) |
| Green Path · entre pela linha 12 e use Surf em (18,19) | Lumineon (19,19) | Lumineon (19,19) | (198,97) |
| Six Island · saia a leste em (23,13) e siga de (0,53) até a grama | Dunsparce (10,58) | Luxray (10,57) | (198,97) |

[Quadros do mGBA](../../../docs/design/habitats-234/README.md) · [12 saves, percursos e telas](costa-248.zip) · [Antes, depois e mapas inteiros do #248](../../provas-ia2-gen1-4/alerta-234/README.md) · [Verificação](conferir_costa.py)

## O que mudou com a costa

- **Rota 115, caso 03.** A remoção dos fragmentos liberou quatro células de encontro em Surf, de 601 para 605. As 20 células de grama continuam no mapa. Para voltar da grama, chegue a (10,34), vire para oeste e use Surf. O teste inclui os duelos da trilha. Um treinador pode interromper a virada antes do passo em (11,18).
- **Pallet, casos 05 e 12.** Permanecem 72 células de encontro em água. A ponte em (18,25) fica fora da faixa de encontros. A captura testa o canal a oeste. Os [dois níveis da ponte e a passagem a pé](../../provas-ia2-gen1-4/alerta-234/README.md) têm provas próprias.
- **Water Path, 37.56.** Nas duas entradas do mar, segurar → na grama mantém o jogador em terra. Com A, a confirmação de Surf permite atravessar. Os quatro saves feitos no mar voltaram em Surf. No caminho inverso, o jogador desembarcou na margem e voltou a Green Path. A captura em terra veio de outra entrada, a da cidade. O mapa conserva 82 células de grama e 896 de água com gatilho.

Essas contagens incluem as células sem colisão com comportamento de encontro. Os caminhos comprovados são os da tabela. Continuam em aberto a ligação norte–sul da Rota 114 e a revisão visual das cinco margens de Cinnabar, Rota 12 e 37.61 no [alerta #234](../../alerta-visual-234/README.md).

## Pokédex e fases

Por edição, a contagem nativa de **493 fichas** coincide com os **977 registros** da ROM. Só Phione, obtido por ovo, fica sem marcador. O teste abriu as 11 espécies dos três mapas e percorreu 585 posições de zoom nos dois sentidos. Para cada espécie conferiu o centro amarelo no ponto do mapa em teste. Finneon e Lumineon têm 131 registros cada, em páginas de 32, 32, 32, 32 e 3. Water Path é o registro 129 em ambas. O 131 é a praia de Moon-Dream, em (99,35).

Em cópias independentes, a rotina do jogo fez 48 sorteios por mapa, método disponível e fase, com 0, 6 e 12 insígnias simuladas. Foram **1.152 sorteios por edição**. Em Water Path, Dunsparce ficou disponível nas três fases. A família de Shinx passou de Shinx para Shinx ou Luxio, depois Luxio ou Luxray. Finneon e Lumineon seguiram a progressão esperada no mar. A pesca foi testada na seleção de espécies. As capturas em campo usam caminhada ou Surf. A amostra não mede frequência.

## Como conferir

A [publicação do #248](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/actions/runs/49361248044) em `c718491d` forneceu os mesmos bytes de `roms/` nas duas edições. O PR de provas mantém o jogo e os BPS intactos.

| Arquivo | SHA-256 |
| --- | --- |
| Normal | `1ee277ca6cbd3a06e6ef13b537a0b5d6aaaf0e50ae163a4a644e2d7c6a366303` |
| Hard | `68ce77bed6f51a23fa4944fe7277f6a12cd699fa5ac36906c95416882db8a846` |
| costa-248.zip | `59a78b9f22963ec911574f17fbd8cfb5f675c1fc0311123081329b5b943afd03` |

Use Python 3.11 ou superior na raiz. O primeiro comando verifica as provas mesmo que a distribuição avance. O segundo exige a pasta do par acima e confronta as posições com o terreno das ROMs. A regressão geral identifica quando outra versão precisa de novos percursos.

```bash
h=Aqui/ia5-camaras-e-treino/habitats-234
python3 -BS "$h/conferir_costa.py"
python3 -BS "$h/conferir_costa.py" --roms roms
python3 -B -m unittest discover -s tools/hoenn -p test_gen1_4_habitats_234.py -v
```

O verificador lê a espécie gravada no PC, os dados da Pokédex, os checksums do save e todos os passos de ida e volta. Foram 706 passos na Normal e 684 na Hard. Cinco controles negativos simulam retorno cortado, caminhada no mar, salto de coordenadas, espécie acima do limite e Shinx na fase final.

### Repetir no mGBA

Use Pillow, compilador C e libmgba-dev. A prova usou mGBA 0.10.5 sem limitador e texto FAST. Em uma cópia do [save de 24 insígnias](../../provas-ia2-gen1-4/24-insignias/), o teste prepara a posição no vizinho, uma Master Ball e Repel para o deslocamento. Retira o Repel no habitat. Nos duelos de treinadores, reforça temporariamente atributos de batalha e PP. A aproximação, a captura, o SAVE e a volta usam os controles. O teste de AREA marca a espécie como vista em outra cópia para abrir a ficha. Nenhuma preparação altera a ROM ou o save original.

```bash
set -eu
h=Aqui/ia5-camaras-e-treino/habitats-234
out=$(mktemp -d)
cc -O2 -shared -fPIC "$h/../golpes/estado.c" -o "$out/estado.so" -lmgba
for ed in Normal Hard; do
  python3 -B "$h/fases.py" "$out/estado.so" "$ed" "$out/provas" --costa
  python3 -B "$h/area_234.py" "$out/estado.so" "$ed" "$out/provas" --costa
  python3 -B "$h/divisas_248.py" "$out/estado.so" "$ed" "$out/provas"
done
python3 -BS "$h/conferir_costa.py" --roms roms --empacotar "$out/provas" --arquivo "$out/nova.zip"
```

O número de passos, a posição do encontro e os treinadores que iniciam duelo podem variar. Para repetir só uma trilha, passe o nome de [costa.py](costa.py) ao fim do comando de [divisas_248.py](divisas_248.py). Empacote os dados depois de completar as seis trilhas de cada edição.
