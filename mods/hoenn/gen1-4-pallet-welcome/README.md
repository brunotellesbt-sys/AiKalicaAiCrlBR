# Gen 1–4 · Chegada a Pallet pela Rota 1

Quem começa em Hoenn pode passar pelo Centro Pokémon de Oldale, sair em Viridian e entrar em Pallet pelo norte. Oak dizia que o jogador precisava de um Pokémon para se proteger, mesmo depois de vencer a luta da Rota 103. No laboratório, os quatro possíveis rivais tratavam Oak como avô. A nova apresentação evita presumir a equipe ou o parentesco e orienta o jogador a falar com o professor para escolher o inicial de Kanto.

[Antes e depois no mGBA](../../../Aqui/ia6-kanto/primeiros-rivais/README.md) · [Normal](Normal.bps) · [Hard](Hard.bps) · [Hashes da correção isolada](validation.json) · [Hashes do ensaio com #212 e #213](joint.json)

## Limites da correção

Os BPS partem das duas [saídas do #210](../gen1-4-varas-sevii/manifest.json). Cada um altera 481 bytes em cinco mensagens, duas em Pallet e três no laboratório. O gerador conserva as variáveis de nome, verifica o texto original e a referência única de cada mensagem e preenche a sobra no mesmo espaço. Os novos textos são comuns a quem acionar essas mensagens. O patch preserva as escolhas, os eventos, os mapas, a equipe do adversário e os indicadores do save.

Nas oito partidas que começam em Oldale, a cena exibiu o rival previsto, entregou o segundo inicial e permitiu o duelo da Rota 22. A vitória assistida persistiu após fechar o emulador e carregar a bateria. O ensaio com Red repetiu esse percurso nas duas edições com o [tutor do #212](../gen1-4-reaprendizado/README.md) e as [praias do #213](../gen1-4-fachadas/README.md). As três alterações usam posições distintas. O teste conjunto conferiu Pallet e a Rota 22. A homologação do tutor e das cavernas continua nos lotes de origem.

## Reprodução para a IA 1

Use Python 3 na raiz e cópias privadas das ROMs de entrada com os nomes `Pokemon-Journey-Gen1-4-Normal.gba` e `Pokemon-Journey-Gen1-4-Hard.gba`. Defina `base210` como a pasta dessas cópias e `saida` como uma pasta nova fora do repositório.

```sh
p=mods/hoenn/gen1-4-pallet-welcome
python3 -B "$p/check.py" --base "$base210"
python3 -B "$p/build.py" --base "$base210" --out "$saida/bps" --candidate-roms "$saida/isolada"
cmp "$p/validation.json" "$saida/bps/validation.json"
cmp "$p/Normal.bps" "$saida/bps/Normal.bps"
cmp "$p/Hard.bps" "$saida/bps/Hard.bps"
python3 -B "$p/compose.py" --base "$base210" --out "$saida/conjunta"
cmp "$p/joint.json" "$saida/conjunta/joint.json"
python3 -B Aqui/ia6-kanto/primeiros-rivais/conferir.py
```

`check.py` restaura as cinco faixas do original em memória e compara a ROM inteira, incluindo os ponteiros. Também exige que o gerador recuse uma mensagem ou referência adulterada. Os três BPS de cada edição têm a mesma origem. `compose.py` abre cada patch sobre o #210, recusa qualquer sobreposição de bytes e compara a união com a aplicação dos textos sobre as outras duas correções. A publicação da versão integrada cabe à IA 1.
