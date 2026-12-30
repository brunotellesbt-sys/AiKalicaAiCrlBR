# Vistas de Surf · IA A · #376

Aplicar depois de `gen1-4-visao-surf` do #380. O par jogável fica em [roms/](../../../roms/README.md). [Manifesto](manifest.json) com os hashes de entrada, saída e patches nos dois sentidos. [Galeria](../../../docs/design/vistas-376/README.md) com controles negativos e baterias.

| Origem | Destino | Alteração |
| --- | --- | --- |
| Sea472 (22,13) | Coast28 (7,0) | J1593 usa os bancos de J1604. A coluna bloqueada em x=23 acompanha o relevo da ilha. A câmera desenha as seis colunas visíveis de J637 no canto leste. |
| Sea040 (9,9) | Coast23 (8,0) | J1171 ganhou oito casas a oeste. O extremo da Rota 12 continua em (23,57) no caminho até o porto. |
| Sea495 (1,25) | Coast01 (8,0) | J1632 ganhou oito casas a oeste. O caminho para Sea509 continua por (0,25). |
| Cave06 (25,0) | Coast01 (8,7) | A abertura sul acompanha a metade leste. A borda nova tem uma fileira de recifes. |

Os dois portos apareciam sobre áreas navegáveis na troca de câmera. A metade leste de cada costa conserva a grade anterior inteira. O caminho até os portos fica oito casas mais longo. O Atlas usa três cópias de retângulos e dois índices espaciais, além da tabela do marcador. Alterar só as conexões deixava o mapa físico antigo desenhar recifes sobre a entrada. A montagem atualiza os três pares de conexões recíprocas e os retângulos e reordena os índices por coordenada.

Ao continuar um save antigo, só as posições que caíram sobre um novo recife migram oito casas para leste. O jogador ativo e sua cópia na bateria acompanham a mudança. A rotina descarta o terreno guardado nos trechos afetados e encadeia a rotina anterior. O cadastro em [addresses.json](../../../tools/stability/addresses.json) separa os 16 bytes de padrões usados pelo #378 do espaço restante. O teste compara as 55 vistas anteriores depois da realocação.

## Reprodução a partir do par do #380

Use uma pasta de saída nova. A base precisa incluir SHA256SUMS. A montagem usa Porymap 6.3.1 e arm-none-eabi-gcc. O ensaio usa a biblioteca mGBA compilada conforme o fluxo de estabilidade.

```sh
p=mods/hoenn/gen1-4-vistas-376
python3 "$p/montar.py" /tmp/base380/roms /tmp/vistas
python3 "$p/provar.py" /tmp/mgba.so /tmp/base380/roms /tmp/vistas/roms /tmp/provas
python3 tools/porymap/migrar.py conferir
PYTHONPATH=tools/hoenn:tools/stability python3 -m unittest tools/hoenn/test_gen1_4_vistas_376.py
```

A conferência do ZIP verificou 11.741 arquivos, com nove diferentes da base. A revisão de células cobriu J1593 em (22,5)–(23,13), J1171 e J1632 por inteiro. Os testes das imagens comparam 80 × 128 pixels da loja após compensar o passo e detectam areia ou madeira na entrada dos canais. O teste de campo usa direções reais depois de posicionar o jogador. As provas não abrangem todas as combinações de saves da campanha.
