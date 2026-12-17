# Rota 114 · A água vista do canal e a volta pelo mar

**Caso 10 do #234 · IA 3 · Gen 1–4.** Ao descer pelo canal, observe o canto inferior esquerdo. No #264 ele ficava cheio de recifes até a troca de mapa. A correção mantém a fileira de pedras que delimita a passagem e mostra a água que já existe abaixo dela. As quatro saídas continuam nos mesmos lugares.

| Edição | Canal no #264 | Canal corrigido | Depois da travessia | Continue com save do #264 |
| --- | --- | --- | --- | --- |
| Normal | ![Recifes em bloco](Normal-antes.png) | ![Canal Normal](Normal-canal.png) | ![Mar Normal](Normal-mar.png) | ![Continue Normal](Normal-continue.png) |
| Hard | ![Recifes em bloco](Hard-antes.png) | ![Canal Hard](Hard-canal.png) | ![Mar Hard](Hard-mar.png) | ![Continue Hard](Hard-continue.png) |

São quadros nativos de 240 × 160 do mGBA, sem retoque. As três primeiras colunas vêm do segmento `oeste/121-00`, entrada e saída do primeiro passo. A última vem de `oeste/107-00`, após salvar e reiniciar pela segunda vez. Os arquivos completos estão em [antes.zip](antes.zip), [depois.zip](depois.zip) e [legado.zip](legado.zip). Cada `registro.json` relaciona cada anexo a `blobs/<sha256>`. Imagens idênticas ocupam um único registro de conteúdo.

## O que foi medido

A [foz em duas salas do #264](../../../../provas-ia2-gen1-4/foz/README.md) permanece no jogo. O [protótipo alternativo](../braco/README.md) continua arquivado. [A montagem da câmera](../../../../../mods/hoenn/gen1-4-camera-114/README.md) transforma Normal `cf732c4d` em `e9588068` e Hard `73610dd5` em `50f35691`. O defeito estava no alcance da leitura do canto da câmera. A faixa intermediária de uma casa deixava o terreno real no terceiro vizinho.

| Bateria de 24 insígnias | Passos por edição | SAVE e Continue por edição | Alcance |
| --- | ---: | ---: | --- |
| oeste | 252 | 22 | Entrada em y = 17, canal e volta |
| volta | 294 | 24 | Entrada em y = 18 e travessias laterais em cada abertura |

Usamos as [quatro baterias anteriores à abertura](../../../../provas-ia2-gen1-4/fallarbor-234/rota114/campo.zip) no #264 e repetimos o percurso no par corrigido. Em **cada par** foram 1.092 passos concluídos, 80 travessias, 92 salvamentos pelo menu com reinício e Continue, e 184 telas do Atlas. Em ambos, seis tentativas terminaram em encontro selvagem. Elas foram preservadas à parte. O teste retomou o último save com outro tempo de espera e contou só o trajeto concluído. Os encontros não foram desativados.

- O controle ficou em 0.29 x = 0, y = 16…18, nas salas 96.7 e 96.8 e em 92.69 x = 2…5, y = 0. Não houve entrada nos demais mapas. O [teste](../../../../../tools/hoenn/test_foz_114_cameras.py) exige duas aberturas na margem, cinco na curva e quatro no mar, nos dois sentidos em cada edição. Confere os comandos, as posições, o modo Surf, a grade visível do vizinho, o layout, os bancos, os dois níveis do GPS e os dois registros de cada save. O aumento de amizade ao caminhar é verificado separadamente.
- O controle negativo reproduz a mudança de recife em todas as 32 travessias da saída sul do #264. Na correção há oito fases da água em cada uma das duas vistas, por travessia. As imagens são comparadas com deslocamento de 16 pixels. A região central do avatar e da prancha fica fora dessa comparação. A espuma da praia tem ciclo próprio e é conferida separadamente com os tiles e as paletas lidos da ROM e do emulador. As referências da escarpa, da praia e da pedra também precisam avançar pelo menos uma vez entre as posições inicial e final. Uma gravação imóvel ou invertida falha.
- O [teste de compatibilidade](retomar.py) abriu mais oito saves do próprio #264 no canal e na primeira fileira do mar. Em cada um, salvou novamente pelo menu, reiniciou e usou Continue. A posição, a equipe, as 24 insígnias e os pixels estabilizados se mantiveram. Não usamos estados instantâneos.
- A [execução isolada do código Thumb](instrucoes.json) cobre as 990 coordenadas da grade para o canal e outras 990 com um layout diferente por edição. Só 30 passam pela consulta do terceiro vizinho. O teste de montagem também exige igualdade com o #264 fora dos dois intervalos de código.

O [teste do Pages publicado](pages-264.json) identifica os downloads do #264. O [teste local do navegador](../../../../../mods/hoenn/versions-validation/browser-gen1-4-atlas-campaign/browser-versions.json) identifica a nova montagem. A publicação depende da integração pelo responsável. Gen 1–9, TESTE, arte do Atlas e versões-base foram preservadas. A pesca, a captura e as demais áreas permanecem com as provas das respectivas versões. Estes ensaios não cobrem a campanha inteira.

## Reprodução

As capturas, o teste isolado de instruções e as retomadas desta pasta foram registrados na revisão `d9c3252c` do #265. Para conferir as provas sem abrir o jogo, execute o primeiro bloco abaixo. O teste e a verificação de instruções recuperam em memória o par anterior às páginas do cartão. A [prova integrada das páginas no canal](../../../ia4/paginas-estojo/README.md) usa o novo par.

Use a raiz do repositório atual, Python 3, Pillow e Unicorn 2 para a verificação Thumb.

```bash
set -eu
p=Aqui/provas-gen1-4/ia3/rota114/divisas
out=$(mktemp -d)
export PYTHONPATH="$PWD/tools/hoenn"
(cd "$p" && sha256sum -c SHA256SUMS)
python3 -m unittest discover -s tools/hoenn -p test_foz_114_cameras.py -v
python3 "$p/instrucoes.py" "$out/instrucoes.json"
cmp "$p/instrucoes.json" "$out/instrucoes.json"
```

Para reproduzir a coleta histórica quando o trecho voltar a ser editado, continue na mesma sessão. A variável `bridge` aponta para a ponte mGBA e `base` para o par do #264 recuperado no [procedimento de montagem](../../../../../mods/hoenn/gen1-4-camera-114/README.md). Os gravadores usam cópias temporárias do par do #265.

```bash
for ed in Normal Hard; do
    for c in oeste volta; do
        python3 "$p/cameras.py" "$bridge" "$out/antes" "$ed" "$c" "$base"
        python3 "$p/cameras.py" "$bridge" "$out/depois" "$ed" "$c"
    done
done
python3 "$p/retomar.py" "$bridge" "$out/legado"
for stage in antes depois legado; do
    python3 "$p/arquivar.py" "$out/$stage" "$out/$stage.zip"
done
```

O gravador de compatibilidade sempre parte das baterias arquivadas do #264. Novas execuções podem variar em encontros e tempo de espera. Guardar os registros originais.
