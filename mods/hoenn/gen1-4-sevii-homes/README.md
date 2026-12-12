# Entrada das casas de família de Sevii · Gen 1–4

Ao entrar pela rua na própria casa em qualquer uma das sete ilhas, o jogador chegava na ponta direita do tapete e precisava andar à esquerda antes de sair. O reparo coloca a entrada no centro, como em Viridian. A IA 1 pode incorporar a correção à próxima montagem. [Percursos, saves e imagens da IA 6](../../../Aqui/ia6-kanto/quatro-aberturas/README.md)

| Edição | Base #200 | BPS sobre essa base | Resultado | Com AREA do #202 |
| --- | --- | --- | --- | --- |
| Normal | `ed2b7202` | [Normal.bps](Normal.bps) | `cee06239` | `dcb16a55` |
| Hard | `ea7caf1e` | [Hard.bps](Hard.bps) | `081eba44` | `c3e23c65` |

As fachadas apontam para a entrada 0 da casa original. Quando a casa é a residência do protagonista, o jogo usa a sala familiar. As salas 80.8 a 80.14 compartilham a planta de 13 × 10. Na linha 8, os blocos de x 3 a 5 são `3012`, `3013` e `3014` em hexadecimal, todos caminháveis na altura 3. Só o central tem o comportamento de saída `65` em hexadecimal. A entrada 0 caía em x 5.

O [gerador](build.py) troca as coordenadas horizontais das entradas 0 e 1 nas sete salas. As duas já levavam à mesma porta exterior. São **14 bytes por edição**. A rua, as demais casas, as escadas, os eventos, a arte e as colisões permanecem iguais. As coordenadas antigas continuam caminháveis. Em um save dentro da casa em (5, 8), dê um passo à esquerda e desça. As próximas entradas usam (4, 8).

## Reprodução e composição

Use os dois arquivos da [base #200](../gen1-4-norman/completa/lavaridge.json) em uma pasta local. O nome esperado é `Pokemon-Journey-Gen1-4-Normal.gba` ou o equivalente Hard.

```sh
p=mods/hoenn/gen1-4-sevii-homes
TMPDIR=$(mktemp -d)
python3 "$p/build.py" --base "$BASE200" --out "$TMPDIR/patches" --candidate-roms "$TMPDIR/candidatas"
python3 "$p/check.py" --base "$BASE200"
python3 Aqui/ia6-kanto/quatro-aberturas/conferir.py
```

Os BPS de AREA e das casas partem do mesmo #200. Aplique cada BPS à sua própria cópia dessa base. Para compor, use a função `fix` sobre o resultado de AREA e confira `with_area` no [manifesto](validation.json). O [verificador](check.py) compara esse resultado com a aplicação dos 14 bytes à imagem de AREA, confirma a ausência de sobreposição e confere os blocos e os atributos do tapete nas ROMs. A distribuição dos GBAs fica com a IA 1.

## Bases de Surf v12 e das varas

A entrada de cada BPS deve coincidir com o SHA-256 em [surf.json](surf.json). Escolha somente a linha correspondente à base local e à edição.

| Base de entrada | Normal | Hard | mGBA |
| --- | --- | --- | --- |
| [#205 em 6cfb5895](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/tree/6cfb589562d7ef78ea9d1f41c866f372e80a41d7/mods/hoenn/gen1-4-surf-v12) | [49eeadd5 → 64ec0b7f](Normal-surf.bps) | [86ac1d6a → 07ccd8dd](Hard-surf.bps) | Só conferência binária desta variante |
| #205 com as varas do [#204 em 072f62eb](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/tree/072f62eb565ccc705623ab3edbcb67fcc1db5710/mods/hoenn/gen1-4-varas) | [0929b786 → 03ff6b09](Normal-both.bps) | [4cc8c39b → c2326a1d](Hard-both.bps) | 8 portas por edição |

O [montador adicional](compose.py) recebe as pastas dos dois PRs com os BPS e seus manifestos. Calcula a diferença das varas em relação à AREA do #202, rejeita conflitos com o #205 e prepara os dois pares de deltas das casas. A pasta opcional de candidatas recebe apenas a combinação das três mudanças. Use o mesmo diretório de base do comando anterior.

```sh
python3 "$p/compose.py" --base "$BASE200" --surf "$SURF_V12" --rods "$VARAS" \
  --out "$TMPDIR/patches" --candidate-roms "$TMPDIR/conjuntas"
```
