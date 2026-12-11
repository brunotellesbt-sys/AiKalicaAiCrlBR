# Four Island · Primeira chegada pela borda oeste

Na primeira visita a Four Island, o rival se despede e o jogador dá um passo para a esquerda. Se o jogador chega de Surf em (0, 35), esse passo o devolve ao mapa marítimo antes de retomar o controle. Reproduzimos o desvio nas duas edições públicas e nas duas candidatas com a costa do PR #169.

A correção consulta a coluna do jogador no momento da despedida. Na coluna zero, ele se vira no lugar. Nas demais colunas, a cena executa o movimento original. As duas cadastram a visita e dispensam o rival nas visitas seguintes. O teste em terra sai de uma casa e acompanha o passo de (25, 15) para (24, 15). O teste de Surf salva em (0, 35), reinicia o mGBA, volta à costa e visita Four Island outra vez. [Capturas e provas das seis ROMs](../../../Aqui/provas-ia2-gen1-4/acessos-dirigidos/README.md)

## Para a integração

Aplique o BPS da edição na candidata costeira do #169. O manifesto registra o SHA-256 de cada entrada, patch e saída. O gerador aceita também a costa com a loja do #170 e a candidata do terceiro rival do #174, que já contém a Good Rod relocada. As chegadas de Surf e por terra passaram nas duas edições de cada uma dessas composições. O gerador reconhece a cena pela tabela de mapas, verifica as instruções de movimento e exige que a área escolhida para o código esteja livre. A IA 1 pode conferir o intervalo `0x1ffff00–0x1ffff22` ao compor os outros lotes. [Normal.bps](Normal.bps) · [Hard.bps](Hard.bps) · [Hashes](validation.json)

Da raiz do repositório, este comando reproduz a candidata corrigida a partir de uma das três bases aceitas da mesma edição.

```sh
python3 mods/hoenn/gen1-4-four-island/build.py Hard /tmp/Hard-costa.gba /tmp/Hard-four-island.gba
```

O verificador recompila o reparo, compara os bytes do resultado e percorre as tabelas de terreno, conexões e warps dos 2.047 mapas. Sobre a costa do #169, ele também reaplica o BPS e confere o resultado.

```sh
python3 mods/hoenn/gen1-4-four-island/validar_reparo.py Hard /tmp/Hard-costa.gba /tmp/Hard-four-island.gba
```
