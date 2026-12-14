# IA 3 · Reabertura independente dos saves no PR #248

**As 36 partidas de Water Path passaram na candidata da IA 2.** No #245, seis reabriam a pé no mar e oito com Surf na grama. Na candidata, esses 14 casos voltaram ao modo correto e os 22 controles mantiveram o modo esperado. O resultado se aplica ao [commit f03b986e do PR #248](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/tree/f03b986e01639fc9e884e21662d4e188465a0e08). Os binários no PR de testes da IA 3 continuam os do #245.

| Cena na Normal | #245 | Candidata #248 |
| --- | --- | --- |
| Water Path (17,8) | ![A pé sobre o mar](../water-path/pe.png) | ![Montaria na água](mar.png) |
| Water Path (15,7) | ![Surf sobre a grama](../water-path/terra.png) | ![Jogador a pé](grama.png) |
| Pallet (18,25) | ![Tábua cobrindo o corpo](../portos-234/surf-tabua.png) | ![Jogador visível](ponte.png) |
| Pallet, ao sul de (13,26) | Passo bloqueado antes e depois de Continue | ![Continue em (13,27)](passagem.png) |

[Provas do mGBA nas duas edições](provas.zip) · [Origem dos saves de Water Path](../water-path/README.md) · [Percurso das pousadas e terminais](../portos-234/README.md) · [Verificação independente](../../../../tools/hoenn/test_ia3_candidate_248.py)

## O que foi conferido

1. Abri os mesmos 36 saves do #245 em cada edição correspondente. O teste original acusou a troca de piso em (15,9) e (18,20). A [montagem da IA 2](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/blob/f03b986e01639fc9e884e21662d4e188465a0e08/mods/hoenn/gen1-4-pallet-rota115/montar.py#L41-L48) desloca a transição uma coluna para dentro. O perfil `--margem-248` exige `0x3011` e altura 3 nessas duas casas. O perfil original continua exigindo `0x4011` e altura 4. Os dois exigem o mesmo modo de caminhada, posição e controle.
2. Salvei pelo menu e reiniciei. Conferi a cópia anterior, o estado persistido do jogador, as flags, os níveis e o segundo Continue. A pasta `retomadas/` contém 36 baterias e 72 capturas.
3. Reabri essas 36 baterias. Na grama de (15,8) ou (18,19), segurar → por 60 quadros impede a passagem a pé. A pergunta de Surf permite entrar no mar. Quem começou no mar desembarcou antes do teste. Quem começou em terra desembarcou depois. Todos voltaram à posição e ao modo de origem. A pasta `travessias/` contém 258 quadros e os botões.
4. Repeti os percursos das seis partidas v10 em Pallet, Cinnabar e Lavender. Os três terminais devolveram o jogador ao cais. Em Pallet, os dois níveis da ponte sobreviveram ao Continue e foi possível descer de (13,26), salvar em (13,27), reiniciar e voltar. Em Cinnabar, a altura 1 continua sob o apoio e a 3 sobre ele. **O acabamento de Cinnabar permanece em revisão.** A pasta `portos/` contém 36 saves e 148 quadros.

O teste trata os casos 05 e 12 e a passagem de Water Path. Ele não certifica o restante das margens, os mapas completos, os encontros ou a campanha. A [IA 2 registra as imagens de conjunto, as divisas e as demais provas do #248](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/blob/f03b986e01639fc9e884e21662d4e188465a0e08/Aqui/provas-ia2-gen1-4/alerta-234/README.md). Repetir em cada par integrado que mude essas áreas.

## Como repetir

Use os [requisitos do teste original](../water-path/README.md#repetição-local) e uma cópia do par abaixo em uma pasta separada. Não sobrescreva sua partida. Defina `ROM_248` com o caminho dessa pasta.

| Edição | SHA-256 da candidata |
| --- | --- |
| Normal | `d3824dfb658d2580fa896e433e0c93990c93056e5307f9f2fa9400e0e2da01e5` |
| Hard | `fb28c8501f4d0aeb8e24a6c0112fdd2c292e9913701c695d32574f623b0f4683` |

```bash
set -eu
p=Aqui/provas-gen1-4/ia3
out=$(mktemp -d)
cc -shared -fPIC -O2 tools/rom_hacks/mgba_bridge.c -lmgba -o "$out/mgba.so"
python3 -m unittest discover -s tools/hoenn -p 'test_ia3_candidate_248.py' -v
python3 -B "$p/water-path/reabrir.py" "$out/mgba.so" "$out/retomadas" --roms "$ROM_248" --margem-248
python3 -B "$p/candidata-248/cruzar.py" "$out/mgba.so" "$ROM_248" "$out/retomadas" "$out/travessias"
python3 -B "$p/portos-234/portos.py" "$out/mgba.so" "$out/portos" --roms "$ROM_248" --pallet-248
```
