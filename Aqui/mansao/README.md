# Percurso da casa de Blaine no mGBA

[Normal.zip](Normal.zip) e [Hard.zip](Hard.zip) contêm, cada um, 35 capturas originais de 240 × 160, o save anterior na rua, o save do último andar e o registro de coordenadas e SHA-256 em `prova.json`. A [galeria](../../docs/design/mansao/README.md) foi montada com essas telas. A [triagem](triagem.json) de J489 não indicou problemas na área de (11,7) a (23,19).

Para as duas comparações ampliadas, a galeria usa [Normal](Normal-7cb5c6d6.png) e [Hard](Hard-7cb5c6d6.png) da versão inicial do PR e a tela loja.png do respectivo ZIP atualizado. As capturas de entrada, retorno e vista do porto confirmam que apenas 30 pixels de grama por tela passaram a exibir areia, distribuídos igualmente pelos cantos inferiores.

No primeiro commit do #402, o ensaio de habitats encontrou o treinador da Lost Cave em (4,5) durante a passagem por (4,6). O mGBA mostrou o início da fala do treinador no quadro 24.793. O ensaio ao vivo usa (4,7) ↔ (5,7) na mesma sala e com os mesmos encontros, fora da ronda e da visão de um passo. Continuamos exigindo controles livres, ida e volta, 108 trajetos e as mesmas espécies e fases. O caminho das provas históricas foi preservado. Nenhuma alteração de ROM na caverna.

Usamos a bateria de [início em Cinnabar](../estabilidade-b/inicio-cinnabar/README.md). O ensaio prepara horário diurno, locais iniciais e os estados de vitória e de convite do Bill na memória do emulador. O percurso entre a porta, as três escadas, a conversa com Blaine e a volta até o Mart usa botões, incluindo salvar e continuar no quarto. A oferta de revanche foi recusada. Não simulamos uma campanha completa nem o combate.

| Ponto verificado em ambas as edições | Resultado |
|---|---|
| Save anterior em (17,14), agora dentro da loja | Retomada na calçada em (14,12) |
| Save anterior na casa da família | Mantida a posição (4,8), sem o líder e a neta na sala |
| Posição (19,12) e subida completa | 96.112 → 96.113 → 96.114 → 96.115 |
| Save no 4º andar em (7,5) | Mesmas coordenadas ao continuar. Oferta de revanche após a vitória |
| Descida completa e saída | Retorno a 37.8 em (19,12) |
| Entrada e saída do Poké Mart | 46.7 em (4,7), retorno a 37.8 em (19,17) |
| Passagem sob o telhado da mansão | (16,7) → (22,7) → (16,7) |
| Bill após a saída do ginásio | Embarque em (22,8) e chegada com controles livres em 37.46 |

Para reproduzir em uma cópia de trabalho, use as duas ROMs do #400 em BASE e o par desta camada em roms. Use um diretório descartável para as provas. A galeria lê os ZIPs ao lado do script.

```sh
cc -O2 -fPIC -shared Aqui/provas-ia2-gen1-4/rodada-144/bridge_campo.c -lmgba -o /tmp/mansao.so
PYTHONPATH=tools/hoenn:tools/stability python3 Aqui/mansao/percorrer.py /tmp/mansao.so BASE roms /tmp/provas-mansao
python3 Aqui/mansao/galeria.py
python3 tools/porymap/revisar_tiles.py conferir 37.8 --area 11 7 23 19 --saida /tmp/triagem-cinnabar --projeto Porymap/Journey-Gen1-4.zip
```
