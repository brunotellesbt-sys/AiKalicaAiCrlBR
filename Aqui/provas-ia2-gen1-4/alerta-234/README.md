# Pallet, Rota 115 e Water Path · IA 2

Em Pallet, já dá para descer a partir de (13,26), contornar os canteiros e voltar. Quem passa em Surf na frente do porto continua visível. Na Rota 115, a água ocupa os dois pontos com pedras cortadas. Em Water Path, o personagem precisa de Surf para entrar na água e desembarca ao voltar para a grama.

[Normal e Hard](../../../roms/README.md) · [Montagem e BPS](../../../mods/hoenn/gen1-4-pallet-rota115/README.md) · [Saves, quadros nativos, comandos e hashes](provas.zip) · [Regressões automáticas](../../../tools/hoenn/test_gen1_4_pallet_rota115.py)

| Ponto | Antes, Normal do #245 | Depois, Normal | Depois, Hard |
| --- | --- | --- | --- |
| 03 · Rota 115, (7,42–43) | ![Meia rocha vertical](Normal/03-antes.png) | ![Normal](Normal/03-depois.png) | ![Hard](Hard/03-depois.png) |
| 03 · Rota 115, (1–2,48) | ![Base de pedra sem topo](Normal/03-sul-antes.png) | ![Normal](Normal/03-sul-depois.png) | ![Hard](Hard/03-sul-depois.png) |
| 05 · Pallet, (18,25) | ![Prancha sobre o corpo](Normal/05-surf-antes.png) | ![Surf visível](Normal/05-surf-depois.png) | ![Surf visível](Hard/05-surf-depois.png) |
| 12 · Pallet, ↓ em (13,26) | ![Copa bloqueando](Normal/12-antes.png) | ![Passagem](Normal/12-depois.png) | ![Passagem](Hard/12-depois.png) |
| Water Path, (17,8) | ![A pé no mar](Normal/agua-15-8-9-antes.png) | ![Retomada em Surf](Normal/antigo-15-mar.png) | ![Retomada em Surf](Hard/antigo-15-mar.png) |
| Water Path, (20,19) | ![A pé no mar](Normal/agua-18-19-20-antes.png) | ![Retomada em Surf](Normal/antigo-18-mar.png) | ![Retomada em Surf](Hard/antigo-18-mar.png) |

## Mapas completos

Os panoramas combinam faixas de câmeras do mGBA. Uma segunda câmera fornece a área tapada pelo protagonista. NPCs móveis e ondas podem estar em quadros diferentes. Os testes de travessia usam capturas individuais.

| Mapa | Normal | Hard |
| --- | --- | --- |
| 37.0 · Pallet | [Antes](Normal/37-0-antes.png) · [Depois](Normal/37-0-depois.png) | [Antes](Hard/37-0-antes.png) · [Depois](Hard/37-0-depois.png) |
| 0.30 · Rota 115 | [Antes](Normal/0-30-antes.png) · [Depois](Normal/0-30-depois.png) | [Antes](Hard/0-30-antes.png) · [Depois](Hard/0-30-depois.png) |
| 37.56 · Water Path | [Antes](Normal/37-56-antes.png) · [Depois](Normal/37-56-depois.png) | [Antes](Hard/37-56-antes.png) · [Depois](Hard/37-56-depois.png) |

## Como repetir jogando

- **Pallet.** Desça de (13,26), salve e reinicie. Volte à linha 26 e percorra a 27 até a árvore em x=18. Na ponte, caminhe de (18,26) até a porta e volte. Em Surf, vá de (17,25) a (19,25), volte e desembarque ao sul. Os testes incluem a porta de 76.41 e a divisa com a Rota 21 Norte em x=8.
- **Rota 115.** Cruze em Surf de x=6 a x=8 e volte nas linhas 42 e 43. Desça de (1,47), passe por (2,48) e volte. O teste também cruza a passagem oeste em y=35, salva do outro lado em 92.69 e volta pelo Continue.
- **Water Path.** Em (15,8) ou (18,19), segure → a pé. O personagem para na grama. Use A para entrar com Surf e vá duas casas para leste. Volte com ← ←. O personagem sai da montaria na grama. A prova inclui o [Elixir em (17,19)](Normal/elixir.png), o retorno lateral e as três divisas com 37.55, 37.18 e 37.57. Nos saves antigos do [#246](../../alerta-visual-234/ia1/v13/DESEMBARQUE.md), Continue confere a posição e o modo antes do primeiro passo.

| Caminho a pé na ponte | Encaixe das copas na cerca | Retorno à grama |
| --- | --- | --- |
| ![Ponte](Hard/05-pe-depois.png) | ![Copas](Hard/12-copas.png) | ![Desembarque](Hard/agua-18-19-volta.png) |

## Cobertura e limites

Por edição, `campo/campo.json` registra 72 passos verificados, 52 capturas e 16 retomadas pelo menu, além das gravações de origem em Water Path. `divisas/divisas.json` cobre três partidas anteriores em terra e os três vizinhos. `legacy/legado.json` guarda as 12 partidas v12, v13 e terra do #246 e os dois estados inválidos recriados para cada um dos quatro protagonistas. `habitats/` contém os encontros por movimento com Pelipper, Lanturn e Pachirisu, a captura, o Continue e a volta.

Usamos mGBA sem limitador, texto FAST, posições iniciais preparadas e Repel nas provas de travessia. A captura usa uma Master Ball preparada e o roteiro da IA 5 para fugir de encontros extras. As provas cobrem esses trechos. A obtenção de Surf durante uma partida completa e a publicação no Pages são verificações separadas.

Os inventários da [Normal](inventario-Normal.json) e da [Hard](inventario-Hard.json) leem 2.048 mapas cada. As sete pedras completas foram preservadas nos 38 mapas do mesmo banco. A triagem não encontrou mais fragmentos dessa família nem saída de nível zero do padrão examinado. **O filtro global continua reprovando cinco trechos** de grama em contato direto com água a leste. São Cinnabar, três trechos da Rota 12 em Lavender e 37.61. Os registros completos e o [alerta #234](../../alerta-visual-234/README.md) permanecem disponíveis.

## Reproduzir na raiz do repositório

Use os diretórios `tmp/base` e `tmp/par` da [montagem](../../../mods/hoenn/gen1-4-pallet-rota115/README.md), Pillow e libmgba 0.10.5 com cabeçalhos. O teste global de triagem é executado separadamente para expor as pendências.

```bash
set -eu
p=Aqui/provas-ia2-gen1-4/alerta-234
a=Aqui/alerta-visual-234/ia1/v13
h=Aqui/ia5-camaras-e-treino/habitats-234
out=$(mktemp -d)
lib="$out/campo.so"
cc -O2 -shared -fPIC "$p/../rodada-144/bridge_campo.c" -lmgba -o "$lib"
cc -O2 -shared -fPIC "$h/../golpes/estado.c" -lmgba -o "$out/estado.so"
for ed in Normal Hard; do
  python3 "$p/panorama.py" "$lib" "$tmp/base" "$ed" "$out/campo/$ed/antes"
  python3 "$p/panorama.py" "$lib" roms "$ed" "$out/campo/$ed/depois"
  python3 "$p/percursos.py" "$lib" "$tmp/base" roms "$out/campo" "$ed"
  python3 "$p/legado.py" "$lib" "$tmp/base" roms "$out/legacy" "$ed"
  python3 "$h/capturas.py" "$out/estado.so" "$ed" "$out/habs" Pallet 115-mar 115-terra
done
python3 "$p/divisas.py" "$lib" roms "$out/divisas"
python3 "$a/desembarque.py" roms "$lib" "$out/desembarque"
python3 "$a/agua.py" roms "$lib" "$out/agua-final"
python3 "$a/margens.py" roms "$lib" "$out/margens-final"
python3 "$p/arquivar.py" "$out" "$out/galeria"
python3 "$a/triagem.py" roms "$out"
```

## Compatibilidade com os ginásios do #247

O [comparativo binário](compatibilidade-247.json) usa o commit [621e99b6](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/pull/247/commits/621e99b6d8e782d1ed99eda9081950a545178f47) da IA 4 e a base do #245. Os ginásios alteram 20.500 bytes por edição. Os exteriores alteram 833. As duas listas de posições têm interseção vazia. A composição dos geradores nas duas ordens resultou em arquivos idênticos, um para cada edição.

[Retomadas no mGBA com as duas mudanças](retomadas-247.zip). Por edição, nove partidas antigas de ginásio passaram pela mudança de planta e por um novo Continue. A prova inclui a posição (22,52) de Fallarbor. Também passaram as 12 baterias do #246 e oito cenários com os quatro protagonistas em Water Path. O teste combinado cobre essas retomadas. Os percursos completos dos ginásios estão no PR da IA 4.

O código desta revisão usa a saída da rotina das fachadas. A IA 4 mantém a entrada do Continue e os bancos dos ginásios. Os arquivos de teste combinados ficam fora dos downloads. Quando um PR entrar na main, a outra entrega ainda precisará regenerar os BPS e as duas ROMs sobre a nova base. Os dois BPS originais têm o mesmo arquivo de entrada.

Para repetir, use a variável `tmp` da montagem e um checkout que contenha o commit do #247. As ROMs combinadas são temporárias. A prova abaixo testa a migração dos ginásios da IA 4 e os dois modos de locomoção da IA 2 no mGBA.

```bash
set -eu
work=$(mktemp -d)
p=Aqui/provas-ia2-gen1-4/alerta-234
h=Aqui/provas-gen1-4/ia4/plantas-235
g=mods/hoenn/gen1-4-plantas
git archive 621e99b6d8e782d1ed99eda9081950a545178f47 "$g" "$h" | tar -C "$work" -x
ln -s "$PWD/mods/hoenn/gen1-4-fachadas" "$work/mods/hoenn/gen1-4-fachadas"
python3 "$p/comparar_247.py" "$tmp/base" "$work/$g" "$work/dupla" > "$work/compatibilidade.json"
cmp "$work/compatibilidade.json" "$p/compatibilidade-247.json"
cc -O2 -shared -fPIC tools/rom_hacks/mgba_bridge.c -lmgba -o "$work/gym.so"
cc -O2 -shared -fPIC "$p/../rodada-144/bridge_campo.c" -lmgba -o "$work/campo.so"
for ed in Normal Hard; do
  name=Pokemon-Journey-Gen1-4-$ed.gba
  unzip -p "$work/$h/provas.zip" "$ed/circuito.sav" > "$work/$ed.sav"
  PYTHONPATH="$PWD/Aqui/provas-gen1-4/ia4/ginasios" python3 "$work/$h/legado.py" "$tmp/base/$name" "$work/dupla/$name" "$work/gym.so" "$work/$ed.sav" "$work/trial/$ed/ginasios"
  python3 "$p/legado.py" "$work/campo.so" "$tmp/base" "$work/dupla" "$work/trial" "$ed"
done
```
