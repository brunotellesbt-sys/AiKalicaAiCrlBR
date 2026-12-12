# Reaprendizado de golpes em Two Island

Na distribuição do #210, Swampert esquece Earthquake ao aprender Muddy Water no nível 42. Mesmo com dois Tiny Mushrooms na mochila, o tutor de Two Island recusa Swampert. Em Fallarbor o mesmo Pokémon pode recuperar Earthquake.

O seletor de equipe de Two Island devolve a posição em `0x8004`. O evento consultava `0x8005` sem pedir a lista de golpes e usava a posição para decidir se devia cobrar. Assim, a primeira posição equivalia a cancelar.

A [correção](build.py) preserva o seletor da equipe, a saída para ovos e o preço de cada opção. A partir de `0x36F125`, o evento usa o mesmo teste de Fallarbor (`special 0x14B`) e lê `VAR_RESULT`. O salto para o próximo bloco deu espaço à chamada, sem deslocar os destinos. Em `0x36F143`, a cobrança passa a depender do resultado de `special 0xE3`. Ao desistir, o jogador volta à seleção. Os dois BPS mudam 17 bytes por edição, todos no evento.

## Reprodução

Use as duas saídas de [varas e casas de Sevii](../gen1-4-varas-sevii/README.md) com os nomes `Pokemon-Journey-Gen1-4-Normal.gba` e `Pokemon-Journey-Gen1-4-Hard.gba`. Execute a partir da raiz, com diretórios externos ao repositório.

```sh
p=mods/hoenn/gen1-4-reaprendizado
python3 "$p/build.py" "$base210" "$candidatas"
for f in manifest.json Normal.bps Hard.bps; do cmp "$p/$f" "$candidatas/$f" || exit 1; done
```

O [manifesto](manifest.json) identifica cada entrada, patch e saída. O gerador confere os hashes de origem, os comandos originais e a reaplicação de cada BPS. A IA 1 cuida da integração e da publicação.

[Ensaio no mGBA, instruções, relatórios e 16 saves](../../../Aqui/ia5-camaras-e-treino/golpes/menus/README.md) · A Normal e a Hard passaram nas duas opções de pagamento, na desistência em duas posições da equipe e no retorno a Surf e à batalha.
