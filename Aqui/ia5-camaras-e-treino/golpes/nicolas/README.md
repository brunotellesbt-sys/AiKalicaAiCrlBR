# IA 5 · Quando o Victreebel de Nicolas pode usar Slam

No registro **3358**, o segundo integrante usa **Knock Off até o nível 46** quando já é Victreebel. No 47, volta a usar **Slam**. O nível que decide a troca é o do adversário. As duas edições preservam Razor Leaf, Acid e Sleep Powder. O treinador 3160, também chamado Nicolas, continua com sua equipe original.

[Normal e Hard](../../../../roms/README.md) · [Montagem após o #252](../../../../mods/hoenn/gen1-4-nicolas/README.md) · [Histórico da linhagem](../manuais/linhagem-248.tsv)

## Por que o limite é 47

O seletor do #230 buscava golpes que a própria espécie ganharia em níveis posteriores. Slam não consta como aprendizado direto de Victreebel na [referência de Scarlet e Violet do projeto](https://github.com/smogon/pokemon-showdown/blob/942cda71d14bf0618bd57991708a2e2734b6daba/data/learnsets.ts). Bellsprout pode aprendê-lo no 47 e Weepinbell no 54. O 47 é o primeiro nível compatível se o treinador conservou o golpe ao evoluir.

Escolhi Knock Off porque Victreebel tem acesso por máquina (`9M`). Bellsprout e Weepinbell também têm acesso nos níveis 27 e 29. Tanto Knock Off quanto Slam são físicos e têm 20 PP. O tipo e o efeito mudam. O teste confirma a seleção do golpe e os PP, sem medir a dificuldade do combate.

## Resultado por edição no mGBA

| Nível do jogador no primeiro sorteio | Nível do segundo Victreebel | #252 | Com a correção |
| ---: | ---: | --- | --- |
| 33 | 30 | Slam | Knock Off |
| 40 | 37 | Slam | Knock Off |
| 49 | 46 | Slam | Knock Off |
| 50 | 47 | Slam | Slam |
| 57 | 54 | Slam | Slam |
| 100 | 95 | Slam | Slam |

- A varredura percorreu 100 níveis do jogador com nove sementes por nível. Em **153 de 900** equipes do 3358, mudou somente o quarto golpe do segundo integrante. Cada semente cobriu os 17 níveis de 30 a 46. As outras 747 equipes e as 100 do homônimo ficaram iguais.
- A amostra ampla cobre **1.740 treinadores em três cenários**, com o jogador nos níveis 6, 40 e 100. Uma das 5.220 equipes mudou, a de Nicolas com Victreebel no nível 37. A consulta por Slam nesse nível deixou de aparecer. Os limites de Dianne, Owen, Lucas, dos rivais e de Metapod e os 61 registros do PWT coincidem com as provas anteriores.
- Em cada ROM, o ensaio abriu uma cópia do save de 24 insígnias, salvou pelo menu e reiniciou. Após Continue no mapa 14.0 em (23,9), a equipe do jogador coincidiu entre a edição de controle e a corrigida. O verificador confere os checksums dos setores usados, as espécies, os indicadores da campanha e a primeira seção de armazenamento. Os cinco sorteios após Continue repetiram os resultados esperados.
- Cinco controles negativos por edição rejeitam Slam no 46, Knock Off no 47, PP incorreto, alteração do primeiro integrante e alteração do homônimo.

**Saldo da triagem por edição** — 382 das 766 ocorrências originais resolvidas (49,9%). Restam 384 em 73 registros, com 74, 153 e 157 ocorrências nos três cenários. São 286 golpes históricos, 57 casos de Sketch, 24 sem fonte na linhagem na geração 9 e 17 com nível compatível. A [classificação anterior](../manuais/README.md#o-que-falta-após-o-248) continua disponível. A próxima verificação é a retenção de golpes ao evoluir. As sinalizações sozinhas não demonstram defeitos.

## Provas e reprodução

| Edição | Antes e depois | Save do #252 | Save corrigido |
| --- | --- | --- | --- |
| Normal | [Ensaio](Normal/ensaio.json.gz) | [Controle](Normal/controle.sav) | [Retomada](Normal/retomada.sav) |
| Hard | [Ensaio](Hard/ensaio.json.gz) | [Controle](Hard/controle.sav) | [Retomada](Hard/retomada.sav) |

O mGBA rodou sem limitador de velocidade e com texto FAST. O teste prepara níveis, contexto e sorteios em memória, chama o gerador nativo e lê espécie, nível, golpes e PP da equipe adversária. O SAVE ocorre antes dessas preparações. Essa prova não percorre a campanha até Nicolas nem simula uma luta inteira contra ele.

Para verificar as provas guardadas, execute na raiz do repositório.

```bash
n=Aqui/ia5-camaras-e-treino/golpes/nicolas
python3 -BS "$n/conferir_nicolas.py"
```

Para gerar provas independentes, mantenha `out` da [montagem](../../../../mods/hoenn/gen1-4-nicolas/README.md#reproduzir-as-duas-roms). Use Pillow, compilador C e libmgba-dev. O relógio do emulador pode alterar o conteúdo da bateria entre execuções.

```bash
set -eu
n=Aqui/ia5-camaras-e-treino/golpes/nicolas
cc -O2 -shared -fPIC "$n/../estado.c" -o "$out/estado.so" -lmgba
for ed in Normal Hard; do
  python3 -B "$n/ensaiar_nicolas.py" "$out/estado.so" "$ed" "$out/base" "$out/par" "$out/provas"
done
python3 -BS "$n/conferir_nicolas.py" --provas "$out/provas"
```
