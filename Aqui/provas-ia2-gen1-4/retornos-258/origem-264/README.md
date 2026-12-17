# Caso 14 · Quais saltos mudaram na Gen 1–4?

**Nenhum dos 571 blocos de salto dos 22 mapas sinalizados mudou de posição ou de direção.** Em Normal e Hard do [#264](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/commit/88d713d1f884bda6ce850868e77e6f515f1c82fa), os 42 pares da [triagem do #257](../../recuo/triagem/) já tinham o mesmo sentido único local na grade original. Os números são por edição. A comparação foi feita nos arquivos, sem visitar os mapas nem modificar as ROMs.

**O caso 14 permanece aberto.** Um caminho de mão única dentro de uma sala pode ter volta pela sala ao lado. Também pode haver uma barreira real herdada do jogo original. O resultado evita atribuir o bloqueio a um salto alterado sem prova. Não autoriza apagar os saltos em conjunto nem pressupõe que todos tenham retorno.

## Onde houve mudança

O [resultado por mapa](resultado.tsv) separa o valor da célula, o comportamento lido dos bancos de terreno e a possibilidade de caminhar pela grade. Os conjuntos se sobrepõem.

| Verificação | Resultado por edição |
| --- | --- |
| Grade de terreno | 278 casas diferentes em 7 mapas. Os 15 restantes mantêm os mesmos valores. |
| Comportamento | 138 casas diferentes em 6 mapas. Inclui alterações sem efeito no percurso a pé. |
| Acesso local a pé pelo critério da triagem | 7 casas na Rota 104 e 2 em Battle Frontier Outside East. |
| Bloco de salto, ponto de saída ou de pouso alterado | Só (16,9) em Granite Cave 1F, no pouso teórico do salto a leste em (15,9). |
| Mudança de sentido entre os pontos de referência | 0 dos 42 pares. A partir de cada extremo, as casas alcançáveis fora das nove alterações também permaneceram iguais. |

- **Rota 104, 0.19.** A diferença está em x=15–19 na linha 47 e x=16–17 na linha 50, junto ao porto. A análise considera os pontos de referência 1712 e 1530 da triagem.
- **Battle Frontier Outside East, 26.14.** Mudou a colisão em (33,23) e (45,23). O par 532 e 360 manteve o sentido.
- **Granite Cave 1F, 24.7.** Em (16,9), o comportamento de caverna (8) virou escada (97). A origem teórica em (14,9) já era um salto para o sul. A grade isolada não comprova que se possa iniciar o salto de (15,9). A [tabela do #258](../../../provas-gen1-4/ia4/desniveis/resultados.tsv) registra os dois pontos sem ensaio e seis outros com retorno por andares diferentes. Preservar a escada.

## Alcance e próximos passos

Os pontos dos pares são as células de referência das regiões da triagem, identificadas por `y × largura + x`. Usamos as mesmas coordenadas na grade anterior e na atual. Os testes comparam ambos os sentidos e as casas alcançáveis. O modelo segue [ledges.py](../../recuo/ledges.py) para altura, colisão, água e saltos de direção 56 a 59. Ele não executa scripts, portas, trocas de piso, movimentos especiais ou NPCs. Os 571 blocos incluem peças sem posição utilizável para sair ou pousar.

Usar as [provas de retorno anteriores](../README.md) e manter as pendências de percurso. Se uma alteração futura atingir uma entrada, saída ou patamar, conferir o trecho editado nas duas edições, com a mesma etapa de campanha e as mesmas habilidades. A remoção pontual depende de demonstrar que o salto impede a volta do trajeto inteiro. Não revisitar um lugar pronto apenas porque a tabela está incompleta.

## Reprodução

A [base de comparação](base.json) identifica o [commit de origem](https://github.com/eonlynx/pokecrossroads/tree/e05c82865d38a6638173fd30b2c830d1250aa50d), os 22 arquivos de terreno e os 17 bancos de atributos usados. Os SHA-256 foram conferidos contra a relação da aquisição correspondente e as duas ROMs da entrega. A leitura inclui mapas sem edição de terreno apenas como controles nos registros já sinalizados.

Na raiz, use Python 3.11 ou posterior. O modo sem fonte aplica à grade publicada as nove diferenças de acesso guardadas no registro. Ele refaz a busca de caminhos e compara os dois jogos com a tabela. Para recontar também as diferenças de terreno, comportamento e posição de cada salto, aponte `--fonte` para uma cópia original do commit fixado que contenha a pasta `data`. Nenhum comando baixa arquivos ou escreve nas ROMs.

```sh
p=Aqui/provas-ia2-gen1-4/retornos-258/origem-264
(cd "$p" && sha256sum -c SHA256SUMS)
python3 -m unittest discover -s "$p" -p test_origem.py -v
python3 "$p/conferir.py"
python3 "$p/conferir.py" --fonte "$FONTE"
```

A referência é sempre o par do #264 (`88d713d1`). O verificador desfaz em memória as etapas posteriores à foz com o leitor `rom_at_layer` do #266. Se a revisão tiver apenas a correção de câmera do #265, usa `before_camera`. Confere o SHA-256 de cada ROM recuperada antes de iniciar a análise. Para conferir uma pasta externa, passe `--roms PASTA` com os dois arquivos exatos do #264. Nesse modo não há conversão nem substituição pelo par local.
