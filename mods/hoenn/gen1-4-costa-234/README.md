# Cais de Cinnabar, Rota 12 e Tanoby Ruins

O par da Gen 1–4 usa o [#253](../gen1-4-nicolas/README.md) como entrada. Cada BPS transforma apenas a edição correspondente. [Manifesto com hashes de entrada, saída e patch](manifest.json) · [Mapas, saves, trajetos e galeria](../../../Aqui/provas-ia2-gen1-4/costa-234/README.md)

Esta etapa gera o par intermediário de `c3bd0be9`. Para comparar com os downloads, concluir a [montagem de Fallarbor](../gen1-4-fallarbor/README.md).

## Montagem a partir da raiz

Com Python 3.11 ou mais recente e o commit `3b9e2682` disponível, use uma pasta temporária. O gerador confere a base, cada célula e a aplicação do BPS antes de gravar o resultado.

```bash
set -eu
tmp=$(mktemp -d)
m=mods/hoenn/gen1-4-costa-234
mkdir "$tmp/base"
for ed in Normal Hard; do
  f="Pokemon-Journey-Gen1-4-$ed.gba"
  git show "3b9e26828471497b084c94d1c4ccfa86ecbf0f68:roms/$f" > "$tmp/base/$f"
done
python3 "$m/montar.py" "$tmp/base" "$tmp/out"
for ed in Normal Hard; do
  f="Pokemon-Journey-Gen1-4-$ed.gba"
  sha256sum "$tmp/out/$f"
  cmp "$tmp/out/$ed.bps" "$m/$ed.bps"
done
cmp "$tmp/out/manifest.json" "$m/manifest.json"
python3 tools/hoenn/gen1_4_downloads.py
python3 -m unittest discover -s tools/hoenn -p test_gen1_4_costa_234.py -v
```

## Terreno e compatibilidade

São 845 bytes diferentes por edição. A alteração compreende 46 células, três atributos de camada e a extensão da tabela de Continue. Os mapas mantêm dimensões, conexões, portas e posições dos objetos.

| Mapa | Células | O que conferir |
| --- | ---: | --- |
| Cinnabar 37.8 | 17 | A base do terminal começa em x=4. Na faixa norte, a linha y=0 fica inteiramente livre entre x=17 e 22. A linha y=1 conserva o topo completo do ginásio e impede a passagem. A borda do gramado fecha a leste da placa. |
| Rota 12 · 37.30 | 17 | A água em x=20 acompanha as três ilhas. O canto norte da primeira e os três cantos ao sul completam o contorno. |
| Tanoby Ruins 37.61 | 12 | A margem acompanha as laterais e o pé do gramado ao sair de Sevault Canyon. |

No banco secundário de Cinnabar, os três blocos `0x3F8–0x3FA` conservam o comportamento `0x71`. A camada agora deixa o personagem visível nos dois níveis. A regressão procura usuários dos mesmos atributos em todos os mapas e exige exatamente os oito apoios do cais. A rampa continua em x=9–10 e o terminal usa a porta (7,14).

O [Continue do #248](../gen1-4-pallet-rota115/continue.s) conserva a entrada, a rotina, os 74 registros anteriores e a versão de mapa 13. Em `0x4F2320`, o antigo terminador dá lugar a 98 registros de oito bytes e ao novo terminador. O primeiro byte seguinte é `0x4F2632`. Reserve até antes de `0x4F2800`. Cada linha só troca a palavra antiga esperada na janela de 15 × 14. As 52 réplicas cobrem os seis vizinhos que recebem parte do terreno. O modo de locomoção no cais continua vindo da partida.

O teste reconstrói o par anterior byte a byte, reaplica o patch, recusa uma segunda aplicação e simula a perda de cada célula, camada e terminador. Uma partida em andamento deve atualizar a partir do SAVE do jogo, pelo menu Continue. Um estado instantâneo do emulador pode restaurar a memória anterior.
