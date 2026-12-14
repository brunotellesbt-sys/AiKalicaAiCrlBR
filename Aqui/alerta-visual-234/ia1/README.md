# Caso 13 · Os dois treinadores da Rota 10 e os outros 15 usos

[Normal e Hard](../../../roms/README.md) · [Causa, BPS e hashes](../../../mods/hoenn/gen1-4-npc-117/README.md) · [Alerta da IA 2](../README.md#12-e-13--colisão-e-npc)

O jogador pode abrir um save antigo pelo Continue. Na Rota 10 (37.28), observe o treinador 5 em (13,44), perto da usina, e o 3 que anda perto de (15,70). Ambos aparecem inteiros, inclusive de perfil. A IA 1 corrigiu o agrupamento dos blocos do gráfico compartilhado. Os objetos, coordenadas, movimentos, diálogos, pisos e campos de visão continuam iguais.

Cada linha mostra o grupo, o mapa e o número local. Por edição, as colunas mostram o diálogo no #230, o diálogo corrigido e a reabertura da bateria do #230 na nova ROM. As cenas externas usam a iluminação do jogo. As capturas completas estão nos dois arquivos abaixo.

![Comparação dos 17 NPCs na Normal e na Hard](comparacao.png)

[Publicação confirmada no #240 e controles dos demais alertas](pos-240/README.md) · [Retomadas na v13, Water Path e Rota 115](v13/README.md)

## Resultados de 14/12/2026

| Provas | ROM corrigida | SHA-256 do ZIP |
| --- | --- | --- |
| [Normal](Normal.zip) | `30315563` | `efaa7cf2dda02e464ac04f55612d84c061d1b68b6cdd05ad8092e2f9e52e479a` |
| [Hard](Hard.zip) | `1e27b76e` | `ad2ab88a73ba52dba085bf9442cd9d2ca3216b3579d4b4157b16c60276de7926` |

- Em `antes/` e `depois/`, há 17 gravações de bateria por edição, os diálogos, as câmeras nos dois extremos, o retorno e o Continue após reinício. O arquivo `poses.png` reconstrói as dez poses com a paleta carregada. Cada `terreno-*.png` mostra o mapa inteiro sem atores, montado a partir dos blocos da ROM e dos gráficos e paletas que o mGBA carregou. Os 12 terrenos de cada edição coincidiram antes e depois. As telas de jogo são capturas diretas.
- Em `retorno/`, o teste abriu cada um dos 17 saves antigos por edição no GBA corrigido, leu o quadro exibido, moveu o jogador e voltou. As abordagens em outra partida confirmaram os adversários 925 e 926 na entrada em batalha. Os dois perfis antigos foram reconhecidos pelo controle negativo em cada edição. O novo teste verifica a silhueta de todas as poses e rejeita a reintrodução do recorte em qualquer uma delas.
- A [lista dos 12 mapas](../README.md#12-e-13--colisão-e-npc) inclui interiores e exteriores. O ensaio percorreu dois passos junto a cada NPC e voltou, inclusive nas passagens estreitas de Rock Tunnel e Ruin Valley. O teste espera se um NPC móvel ocupa o caminho. O identificador da pose depende da posição e do momento da leitura.
- Usamos mGBA 0.10.5 sem limite de quadros, texto FAST e cópias reposicionadas. Para isolar as interações com os 17 personagens, usamos a partida de 24 insígnias, treinadores marcados como vencidos, a flag de ocultação de Two Island limpa e Repel. Para as duas abordagens, usamos a partida inicial de Pallet, habilitando o duelo. Os ensaios terminam ao identificar a batalha. Este trabalho cobre o gráfico do caso 13. As demais pendências do #234 e a transferência de Lavender seguem abertas.

## Repetir as provas

Na raiz do repositório, depois de [preparar o par do #230](../../../mods/hoenn/gen1-4-npc-117/README.md), mantenha a variável `base230`. Use Python 3.11 ou superior, Pillow, um compilador C e os cabeçalhos de libmgba 0.10.5. Os testes de câmera usam as ROMs desta revisão em `roms/`.

```bash
set -eu
p=Aqui/alerta-visual-234
out=$(mktemp -d)
cc -O2 -shared -fPIC Aqui/provas-ia2-gen1-4/rodada-144/bridge_campo.c -lmgba -o "$out/campo.so"
python3 -B "$p/npc_rota10.py" "$out/campo.so" "$base230" --reproduzir
python3 -B "$p/npc_rota10.py" "$out/campo.so" roms
for ed in Normal Hard
do
    python3 -B "$p/ia1/atores.py" "$base230" "$out/campo.so" "$out" "$ed" --base
    python3 -B "$p/ia1/atores.py" roms "$out/campo.so" "$out" "$ed"
    python3 -B "$p/ia1/retorno.py" roms "$out/campo.so" "$out" "$ed"
done
python3 -B "$p/ia1/painel.py" "$out" "$out"
python3 -B tools/hoenn/test_gen1_4_npc_117.py
```
