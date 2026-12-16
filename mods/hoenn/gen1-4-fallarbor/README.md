# Fallarbor e divisas com as Rotas 113 e 114

**IA 2 · Casos 01 e 02 do [alerta permanente #234](../../../Aqui/alerta-visual-234/README.md).** [Antes e depois e provas de campo](../../../Aqui/provas-ia2-gen1-4/fallarbor-234/README.md) · [Hashes do par](manifest.json) · [Lista das mudanças](terreno.txt) · [Teste](../../../tools/hoenn/test_gen1_4_fallarbor.py)

O par parte da [camada da costa](../gen1-4-costa-234/README.md) no commit `c3bd0be9` do PR #254. O player aplica Nicolas, a costa e Fallarbor nessa ordem. O BPS exige o arquivo intermediário da mesma edição. A [pasta de downloads](../../../roms/README.md) inclui ainda a etapa seguinte de [Lavender Norte](../gen1-4-lavender-norte/README.md).

| Edição | Base da costa | Após Fallarbor |
| --- | --- | --- |
| Normal | `318566bf` | `710ca620` |
| Hard | `79d0515e` | `7078c669` |

## Terreno e compatibilidade

- A calçada passa em duas colunas a leste do ginásio, dobra ao sul e encontra a porta em (14,22). Os contatos com os dois mapas vizinhos usam a vegetação e o chão do banco original.
- A primeira tentativa moveu a oclusão para a linha 25. Essa linha já permitia salvar em parte da largura, então ela virou chão contínuo. A cidade passa de 20 × 26 para 20 × 28. As duas linhas acrescentadas contêm 20 pares verticais que formam dez árvores. Não há nova passagem ao sul. Nenhuma célula antes livre recebe colisão.
- A grade anterior continua intacta em `0x12DB218`. Somente o layout de 0.13 passa a apontar para `0x4F3000`. A cópia termina antes de `0x4F3460`. Na cidade, 79 casas mudam e 40 são novas. Na Rota 113, dez casas acertam a chegada leste. Na Rota 114, 49 casas fecham a mata e a curva do barranco na face leste. O leito oeste e a cachoeira da Rota 114 ficam fora da edição.
- Os registros anteriores do Continue ficam intactos. Em `0x4F2630`, o terminador anterior dá lugar a 294 registros, incluindo 116 vistas dos vizinhos, e ao novo terminador. O primeiro byte seguinte é `0x4F2F62`. As antigas posições externas `0x03FF` só são substituídas onde a cidade ganhou as duas fileiras. Manter a versão 13 e reservar a faixa até antes de `0x4F3460`.
- Os mapas mantêm as conexões, os offsets, as portas, os atores, os encontros e os eventos. A ligação oeste do [caso 10](../../../Aqui/provas-ia2-gen1-4/fallarbor-234/rota114/README.md) continua aberta para trabalho com a IA 3.

## Reproduzir a partir do #253

Na raiz do projeto, com Python 3.11+ e o commit `3b9e2682` disponível, use uma pasta temporária.

```bash
set -eu
run=$(mktemp -d)
d=mods/hoenn/gen1-4-fallarbor
mkdir "$run/253"
for ed in Normal Hard; do
  n="Pokemon-Journey-Gen1-4-$ed.gba"
  git show "3b9e26828471497b084c94d1c4ccfa86ecbf0f68:roms/$n" > "$run/253/$n"
done
python3 mods/hoenn/gen1-4-costa-234/montar.py "$run/253" "$run/costa"
python3 "$d/montar.py" "$run/costa" "$run/fallarbor"
for ed in Normal Hard; do
  n="Pokemon-Journey-Gen1-4-$ed.gba"
  cmp "$run/fallarbor/$n" "roms/$n"
  cmp "$run/fallarbor/$ed.bps" "$d/$ed.bps"
done
cmp "$run/fallarbor/manifest.json" "$d/manifest.json"
python3 tools/hoenn/gen1_4_downloads.py
python3 -m unittest discover -s tools/hoenn -p 'test_gen1_4_fallarbor.py' -v
```
