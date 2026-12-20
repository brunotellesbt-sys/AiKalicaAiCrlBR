# Rota 97 e Casa dos Ciclistas no mGBA

[Montagem e Atlas](../../../mods/hoenn/gen1-4-ciclismo/README.md) · [Normal](Normal/) · [Hard](Hard/)

| Etapa | Normal | Hard |
| --- | --- | --- |
| Rota 18, junto à placa | ![Margem Normal](Normal/margem.png) | ![Margem Hard](Hard/margem.png) |
| Entrada na Rota 97 | ![Surf Normal](Normal/entrada-sul.png) | ![Surf Hard](Hard/entrada-sul.png) |
| Posição no Atlas | ![Atlas Normal](Normal/atlas-2x.png) | ![Atlas Hard](Hard/atlas-2x.png) |
| Chegada à curva da Rota 26 | ![Norte Normal](Normal/entrada-norte.png) | ![Norte Hard](Hard/entrada-norte.png) |
| Pai e Good Rod | ![Vara Normal](Normal/1-fala.png) | ![Vara Hard](Hard/1-fala.png) |
| Bicicleta para quem já tinha a vara | ![Bicicleta Normal](Normal/1-legado.png) | ![Bicicleta Hard](Hard/1-legado.png) |
| Acesso com cinco insígnias | ![Bloqueio Normal](Normal/casa0-cinco.png) | ![Bloqueio Hard](Hard/casa0-cinco.png) |
| Sétimo adversário em Cerulean | ![Vendedor Normal](Normal/casa1-7.png) | ![Vendedor Hard](Hard/casa1-7.png) |
| Retirada após liberar espaço em Mauville | ![Prêmio Normal](Normal/casa0-buscar.png) | ![Prêmio Hard](Hard/casa0-buscar.png) |

## Resultados por edição

- [Percurso](surf.py) com 271 passos registrados, ida e volta pelas duas divisas e retomada no mar após salvar e reiniciar. O Atlas marcou a Rota 97 nas duas escalas. O teste usa um save com Surf e repelente para isolar a travessia.
- [Famílias](moradias.py) com 136 interações nas 31 origens. As contagens da vara, da bicicleta e as flags estão em [Normal](Normal/casas.json) e [Hard](Hard/casas.json). A simulação de partida anterior retira só a bicicleta e o recibo, mantendo a vara.
- [Circuitos](lojas.py) com 14 batalhas por edição. O teste começa na entrada de cada loja, caminha até os sete NPCs, recusa e aceita o convite, tenta antecipar o vendedor e salva após duas vitórias. Em Mauville o bolso de itens foi preenchido antes da final para testar a retirada posterior. O total de Star Pieces passou de zero a cinco e depois a dez. Uma nova conversa após o pagamento manteve o total. [Registro da Normal](Normal/batalhas.txt) e [registro da Hard](Hard/batalhas.txt).
- O emulador rodou sem limitação de velocidade. Os testes de combate reforçaram o Pokémon ativo do jogador na memória da sessão. O jogo registrou os resultados. As provas verificam acesso, ordem, persistência e prêmio. A dificuldade com times comuns requer uma avaliação própria.

## Repetir na raiz do repositório

```sh
dir=Aqui/provas-ia2-gen1-4/ciclismo
tmp=$(mktemp -d)
gcc -shared -fPIC -O2 tools/rom_hacks/mgba_bridge.c -lmgba -o "$tmp/mgba.so"
export PYTHONPATH=tools/hoenn
for ed in Normal Hard
do
  python3 "$dir/moradias.py" "$tmp/mgba.so" roms "$tmp/familia" "$ed"
  python3 "$dir/lojas.py" "$tmp/mgba.so" roms "$tmp/lojas" "$ed"
  python3 "$dir/surf.py" "$ed" "$tmp/surf" "$tmp/mgba.so"
done
```
