# Vestíbulos das cavernas · Gen 1–4 Normal e Hard

[Baixar registros e imagens](provas.zip) · [BPS e instruções](../../../../mods/hoenn/gen1-4-vestibulos/README.md) · [Detalhes técnicos](../../../../docs/design/ia4-vestibulos-gen1-4.md)

À esquerda, a base do #210. À direita, a candidata com as praias do #213 e o acabamento interno. A primeira linha mostra Moon-Dream Cave. A segunda mostra Stormbird Cave. A escada iluminada à direita do personagem é a saída.

![Saídas antes e depois](escadas.png)

Nas extremidades, uma faixa de rocha substitui a textura de piso que se repetia além do mapa.

![Câmera oeste e leste](laterais.png)

## Cobertura em cada edição

- **Imagens e terreno.** Há 14 pares de panoramas completos e quatro ângulos por sala, antes e depois. Para cada uma das 6.776 casas o teste compara colisão, elevação e atributos. Nos mapas completos todos os pixels fora do contorno e dos dois blocos da escada precisam coincidir com a origem. As imagens finais da Normal e da Hard também precisam coincidir entre si.
- **Passagens.** O teste inicia no vestíbulo, ao lado da saída, numa cópia do save de 24 insígnias. Grava na versão do #210 e abre na candidata. A partir daí percorre as escadas pelos controles, entra e volta das 41 salas, salva e retoma novamente, sai e volta pela entrada original. As 41 passagens incluem as de 15 salas destinadas a outras gerações. A contagem é de salas, sem atribuir capturas a essas espécies na Gen 1–4.
- **Partidas antigas.** No controle com a atualização da vista desativada, um save do #213 em 83.0 recoloca 150 blocos antigos em memória. Com o ajuste, as 484 casas da sala conferem. As outras retomadas verificam também posição e conjunto de atores visíveis.
- **Campanha.** Em 92.36, o jogador entra na Moon-Dream Cave, captura Cresselia e Darkrai nas duas ordens e retorna à praia. Shaymin continua em Cerulean. O teste confere a Pokédex, o bloqueio com sete insígnias de Hoenn e oito de Kanto e três baterias antigas. Nas 18 ilhas o ensaio começa no mar junto à praia, dá a volta a pé, entra na caverna, sai e retorna ao Surf. Há retomadas tanto em terra quanto no mar.
- **Cenário privado.** A repetição do #207 começa no porto, percorre a costa proposta em ambos os sentidos e repete as capturas com os endereços transferidos. A câmera é conferida em 120 posições e oito fases da água. A montagem das duas mudanças em ordens diferentes deve produzir bytes idênticos.

A imagem abaixo mostra a mesma bateria do #213 com a lista antiga de salas à esquerda e a lista corrigida à direita.

![Retomada de uma bateria do #213](retomada.png)

## Como ler o arquivo de provas

As pastas `provas/Normal` e `provas/Hard` contêm os mapas em `salas`, cada percurso em `rotas`, o controle em `cache.json`, as capturas em `campanha` e o cenário provisório em `lavender`. O número de cada vestíbulo é o sufixo do mapa 83. A pasta `exteriores` usa a numeração das 18 ilhas do #213. A Moon-Dream Cave corresponde ao vestíbulo 05 e à ilha 13.

## Reprodução

Use o checkout completo, Python 3.11 ou superior sem otimização, Pillow, binutils ARM e libmgba-dev 0.10.5. Defina `BASE210` com os dois GBAs do #210 como `Normal.gba` e `Hard.gba`. As posições iniciais e de câmera são preparadas no emulador sem limite de quadros. Os ensaios de captura preparam uma Master Ball por encontro em cópias descartáveis. Os deslocamentos entre portas, as batalhas e o menu usam os comandos do jogo.

```sh
set -eu
dir=$(mktemp -d)
v=Aqui/provas-gen1-4/ia4/vestibulos
p=mods/hoenn/gen1-4-vestibulos
cc -O2 -shared -fPIC tools/rom_hacks/mgba_bridge.c -lmgba -o "$dir/bridge.so"
python3 "$p/vestibulos.py" "$BASE210" "$dir/final"
python3 "$v/conferir_bps.py" "$BASE210"
for ed in Normal Hard
do
  cmp "$dir/final/$ed.bps" "$p/$ed.bps"
  for teste in salas rotas cache campanha lavender
  do
    python3 "$v/$teste.py" "$ed" "$BASE210" "$dir/final" "$dir/bridge.so" "$dir/provas"
  done
  for teste in circuito retomadas mar
  do
    python3 "$v/../fachadas/$teste.py" "$ed" "$BASE210" "$dir/final" "$dir/bridge.so" "$dir/exteriores"
  done
done
python3 "$v/resumo.py" "$dir" "$dir/relatorio"
```
