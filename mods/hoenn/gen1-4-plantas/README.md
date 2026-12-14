# Plantas dos oito ginásios extras · Gen 1–4

[ROMs prontas](../../../roms/README.md) · [Mapas e partidas no mGBA](../../../Aqui/provas-gen1-4/ia4/plantas-235/README.md) · [SHA-256 de entrada, BPS e saída](manifest.json)

Cada BPS parte da ROM da mesma edição do [#240](../gen1-4-npc-117/manifest.json), depois dos rivais, Harden, praias, golpes manuais e correção dos 17 NPCs. Os downloads desta revisão já incluem a mudança.

| Edição | Entrada | SHA-256 de saída |
| --- | --- | --- |
| [Normal](Normal.bps) | `30315563` | `b9845bacf0fa378f3c66e62265c2cbb8d303762a71db8577b8d4dd05c19d6d17` |
| [Hard](Hard.bps) | `1e27b76e` | `9dd7f68a5d05aeaf5a803e60a4bd2ca878e880a843c94033d812eae77a0dad4c` |

## Saves e alcance

Guarde uma cópia da bateria e use Continue. Se tiver salvado dentro de um ginásio extra na planta anterior, você volta ao saguão daquela sala. Algumas posições antigas agora são paredes. O próximo SAVE registra a posição normal, inclusive no meio do trajeto. Estados instantâneos do emulador não passaram por essa migração.

Os mapas 87.0–7 conservam números, dimensões, saídas, líderes, scripts, equipes, insígnias e recompensas. A coordenada horizontal do guia fixo passou de centro + 3 para centro + 4. O Continue reconhece essa diferença nos objetos salvos, atualiza os seis modelos, reposiciona o jogador e o guia e descarta a janela antiga do mapa. A rotina em `0x4e7800` encaminha o controle à anterior em `0x4ee400`. As outras salas seguem direto para ela.

O gerador confere se cada banco secundário é exclusivo. Em Lilycove e Fallarbor, aplica uma copa fechada sobre o chão da sala e remove o fundo das raízes. Os bancos comprimidos usam `0x4e4000` e `0x4e5000`. Em Three Island, a base da coluna fecha a peça no piso violeta. O gerador recusa espaços ocupados, origens inesperadas, obstáculos sobre o trajeto, linhas de visão incompletas e desvios até o líder.

## Como reconstruir

Na raiz do repositório com Python 3.12 e GNU binutils para ARM, use uma pasta vazia para a saída. O comando de montagem confere o assembly com `continue.hex`. A montagem do player usa esse binário e exige que a aplicação do BPS e a geração por código coincidam byte a byte.

```sh
mkdir -p /tmp/antes235
for ed in Normal Hard; do
  name=Pokemon-Journey-Gen1-4-$ed.gba
  git show e5ccb195d8171a7affd5f68f6fe074065bbc7d67:roms/$name > /tmp/antes235/$name
done
python3 mods/hoenn/gen1-4-plantas/montar_plantas.py /tmp/antes235 /tmp/depois235
for ed in Normal Hard; do
  name=Pokemon-Journey-Gen1-4-$ed.gba
  cmp /tmp/depois235/$name roms/$name
done
python3 tools/hoenn/test_gen1_4_plantas.py
(cd roms && sha256sum -c SHA256SUMS)
```
