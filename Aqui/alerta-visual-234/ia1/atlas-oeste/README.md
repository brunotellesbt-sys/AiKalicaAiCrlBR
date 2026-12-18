# IA 1 · Atlas, Rota 114 e Petalburg Coast

[Mapa geral](../../../../mods/hoenn/gen1-4-atlas-oeste/mapa.png) · [Montagem](../../../../mods/hoenn/gen1-4-atlas-oeste/README.md) · [Provas do mGBA](provas.zip)

A bateria inicial tem 24 insígnias. Os testes trabalham em cópias. O script prepara a posição inicial e usa texto rápido, execução sem limitador de quadros e Repel nos trechos de Surf. As travessias, os retornos e o SAVE são por controle. Os testes de marcador abrem o menu em pontos preparados. Não percorrem o restante da campanha.

| Pasta por edição | Verificação |
| --- | --- |
| 0 | 506 passos de ida e volta pelo acesso horizontal, enseada, canal sul e poço de Dive. Sete reinícios com Continue. |
| 1 | 32 passos até o segundo poço de Dive e de volta. Dois reinícios. |
| 2 | 72 passos nos dois sentidos em Rustboro Coast. Dois reinícios. |
| rio | 252 passos da Rota 114 ao primeiro recife da Rota 115, com retorno. Dois reinícios. |
| pontos | 15 posições no mapa geral e no zoom. Entradas e interiores dos dois terminais, Fallarbor, Rotas 114 e 115, Moon-Dream e as sete ilhas. |
| legado | 12 baterias gravadas na versão anterior. Oito reposicionamentos e quatro controles sem deslocamento. Verificação da equipe, insígnias, Surf, passo de ida e volta, SAVE e novo Continue. |
| antes e depois | Visão completa dos 14 mapas de campo alterados em cada edição, montada com quadros do emulador. |

O [teste automático](../../../../tools/hoenn/test_gen1_4_atlas_oeste.py) relê os passos pelos cabeçalhos ativos, confere os hashes e compara o marcador nas duas escalas. Para repetir o campo, use o mesmo diretório temporário e a base preparados na [montagem](../../../../mods/hoenn/gen1-4-atlas-oeste/README.md). É necessário libmgba-dev e um compilador C.

```bash
q=Aqui/alerta-visual-234/ia1/atlas-oeste
cc -O2 -shared -fPIC tools/rom_hacks/mgba_bridge.c -lmgba -o "$tmp/mgba.so"
for ed in Normal Hard; do
    python3 "$q/jogar.py" "$tmp/mgba.so" roms "$tmp/provas" "$ed"
    python3 "$q/pontos.py" "$tmp/mgba.so" roms "$tmp/provas" "$ed"
    python3 "$q/legado.py" "$tmp/mgba.so" "$tmp/base" roms "$tmp/provas" "$ed"
    python3 "$q/panos.py" "$tmp/mgba.so" "$tmp/base" "$tmp/provas/$ed/antes" "$ed"
    python3 "$q/panos.py" "$tmp/mgba.so" roms "$tmp/provas/$ed/depois" "$ed"
done
```
