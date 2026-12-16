# A foz da Rota 114 · ensaio local da IA 3

> **Atualização após o #262.** A [foz integrada](../../../../provas-ia2-gen1-4/foz/README.md) usa os mapas 96.7 e 96.8 e o recife de 92.69. Os ensaios anteriores da Rota 114 abaixo ficam como histórico, com as respectivas bases originais.

**Caso 10 aberto.** A saída oeste continua fechada nos downloads. O teste liga a água inferior do rio à primeira casa da Rota 115 por uma curva de 40 × 40. A nova área só existe em duas cópias temporárias. A arte aprovada do Atlas ficou intacta.

[Partidas locais](local.zip) · [Divisa e controle negativo](divisa.zip) · [Medição das duas propostas](auditoria.json) · [Testes](../../../../../tools/hoenn/test_route114_estuary.py) · [Pedidos e provas do #234](../../../../alerta-visual-234/README.md)

## Até onde ir

O limite pedido pelo autor é testar somente a área editada. O [roteiro local](local.py) parte da bateria em (0,16) da Rota 114, entra no mapa novo 96.7 e atravessa também as duas casas alteradas da margem, (0,17) e (0,18). Na Rota 115, salva em (0,0) e volta imediatamente. [A lista de coordenadas permitidas](foz.py) é conferida antes de cada passo e na leitura do campo. A câmera mostra o entorno sem precisar entrar nele.

| Edição | Waterfall | Passos confirmados | SAVE e Continue | Tentativas interrompidas ao iniciar um encontro |
| --- | --- | ---: | ---: | ---: |
| Normal | Sem | 156 | 6 | 2 |
| Normal | Com | 156 | 6 | 2 |
| Hard | Sem | 156 | 6 | 1 |
| Hard | Com | 156 | 6 | 1 |

As quatro partidas começaram em cópias dos [saves de teste do #253](../provas.zip) com Squirtle no nível 5, Surf e zero insígnias. A cada 26 passos, o teste salvou pelo menu, encerrou o núcleo e abriu a bateria com Continue. Cada novo arquivo preservou o slot anterior e a posição da gravação. O caminho de volta repetiu as coordenadas em ordem inversa. Os dois zooms registraram (20,76) na extremidade sul e (17,76) na volta ao rio.

As seis tentativas interrompidas estão no ZIP com seus comandos e imagens. O teste saiu no começo da batalha e reabriu o último SAVE para evitar uma eventual derrota que levasse o jogador a outro mapa. Os encontros continuaram ativos. Este teste mede caminho e persistência. A distribuição de espécies, pesca e AREA permanece por validar.

## A falha de câmera

Na grade de movimento, o canto sudoeste de 96.7 e o canto noroeste da Rota 115 contêm células indefinidas. A câmera da 115 projeta sobre elas os recifes do seu vizinho oeste 92.69. Do lado da foz, o motor repetia água. A troca de mapa fazia aparecer uma faixa de pedras de uma vez.

| Controle antes de descer | Foz antes de descer | Primeira casa da 115 | Volta à foz |
| --- | --- | --- | --- |
| ![Água onde deveriam aparecer os recifes](controle.png) | ![Recifes antecipados](foz.png) | ![Chegada](sul.png) | ![Retorno](retorno.png) |

[Canto da câmera](canto.s) atua depois da comparação com 0x03FF e só no quadrado de sete por sete fora do novo layout. Usa o padrão do vizinho real. O passo para oeste permaneceu bloqueado. O controle negativo restaura, numa cópia temporária, os quatro bytes originais da chamada. Não há escrita em VRAM ou mudança de câmera pelo teste.

A comparação local começa no SAVE canal-75 em (0,39) de 96.7. Visita somente esse ponto e (0,0) da 115. O teste segue as árvores durante os 16 pixels de rolagem e compara a posição de 126 pixels claros dos recifes em 91 quadros por sentido e edição. A posição permanece estável nos 364 quadros da foz. No controle, os pixels faltam antes da descida e depois da volta. A primeira descida demorou cerca de 40 quadros para iniciar a rolagem. Uma captura aos 39 quadros confundia a espera com uma câmera parada. As duas sessões usaram tons distintos do entardecer e a mesma máscara espacial. As imagens acima pertencem à [primeira medição](camera.zip).

## Comparação com o ensaio da IA 2

O [#259](../../../../provas-ia2-gen1-4/piloto-rio-114/README.md) e este piloto são alternativas sobre o mesmo par do #257. **Não aplicar os dois juntos.** Ambos usam 0x4F3900 para rotinas diferentes. A [auditoria](auditar.py) lê os cabeçalhos, a tabela de projeção e os pixels do Atlas. A parte do #259 reproduz a aritmética de janela.s com o hash da rotina fixado.

| Verificação | Faixa de Sea211 do #259 | Foz 96.7 |
| --- | --- | --- |
| Ocupação | As 2.016 células adicionais não sobrepõem os 533 retângulos do índice. A largura registrada ainda é 8 e o ensaio usa 71. | Cabeçalho independente. Mantém Sea211 em 8 × 32 e os 149 registros anteriores de GPS. |
| Marcador | Nas três faixas, o eixo vertical muda seis vezes ao seguir na horizontal. | 1.218 passos dirigidos possíveis na água e nas saídas. O marcador fica parado ou avança no mesmo sentido em todos eles. |
| Traçado aprovado | Só 8 de 64 amostras na primeira fileira e 11 de 64 nas demais caem no azul de rota. | Das 362 casas navegáveis, 190 apontam para o mar claro e 172 para cores terrestres. Nenhuma aponta para o azul de rota. |

A foz resolve a continuidade da câmera e o sentido dos passos testados. **A projeção ainda reprova no traçado do Atlas.** O acesso atual termina em um ponto que a própria Rota 115 projeta em (20,76). Antes de integrar, redesenhar a ligação na área nova em função dos pontos de contato válidos e conferir a posição sobre o azul aprovado. Não deslocar a arte nem alterar os lugares prontos.

![Panorama assistido da área experimental](foz-mapa.png)

As 362 casas de Surf integram um único componente. As 14 pedras de duas por duas casas têm os quatro quartos. O paredão norte é repetitivo e a junção da mata com o barranco sul precisa de acabamento. A validação de colisão e da câmera nessa passagem não certifica toda a composição.

## Versões e limites

| Gen 1–4 | SHA-256 da base distribuída | SHA-256 do piloto privado |
| --- | --- | --- |
| Normal | 290090350640c2a66e2551fe6910588e1d04ff30b66d2bf967d1bb196333a9ee | 9977a49a2f2d19e1386c0a8beff84060ded34756b69a3530e1a247e70563bbf6 |
| Hard | 10b0f95a718dbdace436ee6dd06f082d9ac45d81e592351fe2b6a3431af3fdda | 0d600f0a80f62b1499a9bcf352851fc698676944b501f649c4f7408a71c39674 |

O [montador](montar.py) exige o par exato e pasta nova fora do projeto. O experimento usa cópias antigas de duas tabelas transferidas pela praia lunar. A igualdade dos bytes por si só não garante que todo consumidor abandonou os endereços antigos. Faltam homologar a reserva e os ponteiros, testar as demais versões de save, conferir ecologia e terminar a revisão visual. O código de Continue encadeia a rotina do #257 em 0x4F3700. O [teste em C](../test_foz_local.py) cobre uma segunda aplicação, palavras já atuais e mapas alheios com dados sintéticos. A montagem usa as ROMs identificadas acima e um objeto ARM para o trecho novo. Não há ELF integral novo nem BPS de distribuição.

## Reproduzir apenas o recorte

Usar Python com Pillow, ARM GCC 14.2.1, Binutils e a biblioteca do mGBA indicada por BRIDGE. O arquivo de campanha só fornece a bateria de partida da comparação de câmera.

```bash
p=Aqui/provas-gen1-4/ia3/rota114/piloto
d=$(mktemp -d)
export PYTHONPATH="$PWD/tools/hoenn"
python3 "$p/montar.py" "$d/roms"
python3 "$p/auditar.py" "$d/roms" > "$d/auditoria.json"
cmp "$p/auditoria.json" "$d/auditoria.json"
for ed in Normal Hard; do
    for caso in sem com; do
        python3 "$p/local.py" "$BRIDGE" "$d/roms" "$d/local" "$ed" "$caso"
    done
done
unzip -q "$p/campanha.zip" '*/oeste/canal-75.sav' -d "$d/origem"
python3 "$p/camera.py" "$BRIDGE" "$d/roms" "$d/origem" "$d/divisa"
python3 "$p/arquivos.py" local "$d/local" "$d/local.zip"
python3 "$p/arquivos.py" camera "$d/divisa" "$d/divisa.zip"
python3 -m unittest discover -s tools/hoenn -p test_route114_estuary.py -v
python3 -m unittest discover -s "$p/.." -p test_foz_local.py -v
```

Os testes de regressão leem os arquivos de referência do repositório. Uma nova execução pode ter outro horário, paleta ou sequência de encontros. Guardar a sessão à parte para comparar os resultados.

## Histórico anterior à delimitação

[Base](base.zip) · [Campanha](campanha.zip) · [Panoramas assistidos](panoramas.zip) · [Inicialização pública](pages.json) · [Rodada anterior ao recuo](../../costa-norte/README.md)

Os percursos antigos servem para comparação documental. Antes da orientação de restringir o trabalho, as quatro viagens de campanha registraram 1.056 passos, 42 mudanças de mapa e seis salvamentos cada. O lote longo com Squirtle foi interrompido. Os 156 passos locais constituem uma verificação separada. Não repetir percursos por locais prontos para testar a foz.
