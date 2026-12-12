# Heatran em Fiery Path e Jirachi na Victory Road

A [candidata posterior com os interiores de Moon-Dream e Gratitude](interiores.md) corrige a exibição de saves antigos de Heatran e Jirachi. Os resultados abaixo documentam a entrega do #177.

Nas candidatas Gen 1–4 Normal e Hard, a porta lateral de Fiery Path leva à galeria termal de Heatran. Em Victory Road de Hoenn, a passagem do primeiro andar leva à câmara de Jirachi, com uma abertura para o céu. Os dois encontros exigem oito insígnias de Hoenn. Quem salvou dentro da sala antiga reaparece na mesma posição e pode sair para o novo destino.

| Espécie | Acesso e porta | Ponto na AREA | Capturas do emulador |
| --- | --- | --- | --- |
| Heatran | Fiery Path (4, 6) | (48, 75) | [Sala](../../../Aqui/provas-gen1-4/ia4/camaras/Normal/485-sala.png) · [Pokédex](../../../Aqui/provas-gen1-4/ia4/camaras/Normal/485-area.png) |
| Jirachi | Victory Road 1F (38, 3) | (138, 94) | [Sala](../../../Aqui/provas-gen1-4/ia4/camaras/Normal/385-sala.png) · [Pokédex](../../../Aqui/provas-gen1-4/ia4/camaras/Normal/385-area.png) |

## Aplicar à sua edição

Aplique um destes BPS sobre o download público do PR #161 da mesma edição. O resultado inclui a costa e o Atlas do #169, a loja de Dewford do #170, a Good Rod e os duelos de rival do #174 e a correção da primeira visita a Four Island do #175. [Patch Normal](Normal-fiery-victory.bps) · [Patch Hard](Hard-fiery-victory.bps) · [Hashes de entrada, saída e patches](validation.json)

Para gerar a mesma ROM com Python a partir da raiz do repositório, use um novo nome de arquivo na saída.

```bash
python mods/hoenn/gen1-4-fiery-victory/build.py Pokemon-Journey-Gen1-4-Normal.gba Fiery-Victory-Normal.gba
python mods/hoenn/gen1-4-fiery-victory/build.py Pokemon-Journey-Gen1-4-Hard.gba Fiery-Victory-Hard.gba
```

## Verificação da candidata

O mGBA percorreu as duas salas em cada edição. Com sete insígnias de Hoenn e oito de Kanto, o encontro exibiu a mensagem de bloqueio. Com oito em cada região, o jogador entrou pela nova porta, caminhou até o Pokémon e usou uma Master Ball fornecida na cópia de teste. Depois de salvar e reiniciar, o jogo conservou a captura, permitiu voltar pela porta e mostrou o marcador no destino correspondente ao abrir a AREA pelos controles. Um segundo teste capturou o Pokémon na versão anterior, salvou dentro da sala e abriu esse save na candidata. O jogador retomou no mesmo ponto, sem reencontrar o Pokémon, e pôde sair. [Resultados Normal](../../../Aqui/provas-gen1-4/ia4/camaras/Normal/resultado.json) · [Resultados Hard](../../../Aqui/provas-gen1-4/ia4/camaras/Hard/resultado.json)

O validador compara os 728 quadrados da sala de Jirachi e os 567 da sala de Heatran quanto a elevação, colisão e atributos de terreno. Também confere que o piso dos dois mapas de aproximação é idêntico ao da base. A arte usa os gráficos nativos e tabelas de cores próprias para as duas salas. [Montagem](build.py) · [Teste de percurso, captura e migração](../../../Aqui/provas-gen1-4/ia4/camaras/testar.py)


Para repetir a prova no mGBA com os saves do repositório, execute os comandos abaixo para cada edição.

```bash
cc -O2 -fPIC -shared tools/rom_hacks/mgba_bridge.c -o /tmp/ia4-mgba.so -lmgba
for ed in Normal Hard; do
    python Aqui/provas-gen1-4/ia4/camaras/testar.py "$ed" "Pokemon-Journey-Gen1-4-$ed.gba" "Fiery-Victory-$ed.gba" /tmp/ia4-mgba.so "/tmp/provas-camaras/$ed"
done
```
