# Saídas de Surf · Four Island, Sevii, Kanto e Hoenn

Em Four Island, passe pela água entre o iate e o barco menor. A passagem de seis casas leva à Rota 66. À esquerda do iate e ao lado do gelo as pedrinhas marcam o limite. O caminho oeste continua levando à Rota 58.

| Four Island | Normal | Hard |
| --- | --- | --- |
| Limite junto ao iate | [Ver](Normal/barco.png) | [Ver](Hard/barco.png) |
| Limite junto ao gelo | [Ver](Normal/gelo.png) | [Ver](Hard/gelo.png) |
| Continuação na Rota 66 | [Ver](Normal/canal.png) | [Ver](Hard/canal.png) |

## Travessias no mGBA

A sessão de teste coloca o jogador em Surf perto de cada divisa e dispensa a cena de chegada a Four Island. A partir daí, a travessia e a volta usam comandos de direção. Em Four Island o percurso começa em (2,38), contorna o iate e atravessa dois mapas ao sul antes de voltar. O teste também tenta avançar sobre cada falha das fotos e verifica a saída oeste.

Em cada passagem, a câmera do jogo foi lida na aproximação, do outro lado e depois da volta. A leitura cobre todas as 88 posições de passagem nas 16 divisas. O percurso com o personagem segue uma posição central por divisa. Os registros de [Normal](Normal/visita.json) e [Hard](Hard/visita.json) incluem os passos, os blocos esperados pela câmera e os hashes das capturas.

| Origem | Saída | Destino | Normal | Hard |
| --- | --- | --- | --- | --- |
| Four Island (37.15) | Sul, x=9–14 | Rota 66 (92.24) | [Ida](Normal/four-ida.png) · [Volta](Normal/four-volta.png) | [Ida](Hard/four-ida.png) · [Volta](Hard/four-volta.png) |
| Kindle Road (37.45) | Leste, y=122–125 | Rota 51 (95.34) | [Ida](Normal/kindle-ida.png) · [Volta](Normal/kindle-volta.png) | [Ida](Hard/kindle-ida.png) · [Volta](Hard/kindle-volta.png) |
| Two Island (37.13) | Sul, x=8–12 | Rota 54 (90.25) | [Ida](Normal/two-ida.png) · [Volta](Normal/two-volta.png) | [Ida](Hard/two-ida.png) · [Volta](Hard/two-volta.png) |
| Porto de Three Island (37.49) | Sul, x=2–7 | Rota 56 (95.47) | [Ida](Normal/three-ida.png) · [Volta](Normal/three-volta.png) | [Ida](Hard/three-ida.png) · [Volta](Hard/three-volta.png) |
| Birth Island (36.56) | Leste, y=5–9 | Rota 72 (95.10) | [Ida](Normal/birth-ida.png) · [Volta](Normal/birth-volta.png) | [Ida](Hard/birth-ida.png) · [Volta](Hard/birth-volta.png) |
| Rota 19 (37.37) | Oeste, y=20–23 | Rota 34 (91.35) | [Ida](Normal/fuchsia-ida.png) · [Volta](Normal/fuchsia-volta.png) | [Ida](Hard/fuchsia-ida.png) · [Volta](Hard/fuchsia-volta.png) |
| Rota 21 Norte (37.39) | Oeste, y=25–29 | Rota 35 (95.41) | [Ida](Normal/pallet-ida.png) · [Volta](Normal/pallet-volta.png) | [Ida](Hard/pallet-ida.png) · [Volta](Hard/pallet-volta.png) |
| Rota 109 (0.24) | Leste, y=34–39 | Rota 40 (95.99) | [Ida](Normal/slateport-ida.png) · [Volta](Normal/slateport-volta.png) | [Ida](Hard/slateport-ida.png) · [Volta](Hard/slateport-volta.png) |
| Rota 132 (0.47) | Sul, x=59–63 | Rota 41 (94.48) | [Ida](Normal/pacifidlog-oeste-ida.png) · [Volta](Normal/pacifidlog-oeste-volta.png) | [Ida](Hard/pacifidlog-oeste-ida.png) · [Volta](Hard/pacifidlog-oeste-volta.png) |
| Rota 131 (0.46) | Sul, x=26–31 | Rota 42 (95.96) | [Ida](Normal/pacifidlog-leste-ida.png) · [Volta](Normal/pacifidlog-leste-volta.png) | [Ida](Hard/pacifidlog-leste-ida.png) · [Volta](Hard/pacifidlog-leste-volta.png) |
| Rota 130 (0.45) | Sul, x=27–32 | Rota 42 (94.59) | [Ida](Normal/mirage-ida.png) · [Volta](Normal/mirage-volta.png) | [Ida](Hard/mirage-ida.png) · [Volta](Hard/mirage-volta.png) |
| Rota 124 (0.39) | Oeste, y=63–68 | Rota 89 (95.82) | [Ida](Normal/rota-124-ida.png) · [Volta](Normal/rota-124-volta.png) | [Ida](Hard/rota-124-ida.png) · [Volta](Hard/rota-124-volta.png) |
| Rota 125 (0.40) | Norte, x=9–14 | Rota 88 (95.79) | [Ida](Normal/rota-125-ida.png) · [Volta](Normal/rota-125-volta.png) | [Ida](Hard/rota-125-ida.png) · [Volta](Hard/rota-125-volta.png) |
| Rota 128 (0.43) | Norte, x=96–101 | Rota 89 (95.93) | [Ida](Normal/rota-128-ida.png) · [Volta](Normal/rota-128-volta.png) | [Ida](Hard/rota-128-ida.png) · [Volta](Hard/rota-128-volta.png) |
| Rota 129 (0.44) | Leste, y=11–16 | Rota 90 (94.25) | [Ida](Normal/rota-129-ida.png) · [Volta](Normal/rota-129-volta.png) | [Ida](Hard/rota-129-ida.png) · [Volta](Hard/rota-129-volta.png) |
| Ever Grande (0.8) | Leste, y=71–76 | Rota 92 (94.17) | [Ida](Normal/ever-grande-ida.png) · [Volta](Normal/ever-grande-volta.png) | [Ida](Hard/ever-grande-ida.png) · [Volta](Hard/ever-grande-volta.png) |

## Encosta de Two Island

O canal começa em x=8–12. A câmera de Sea025 e a de Sea026 mostram a mesma escadaria de rocha. A passagem por cima das pedras continua bloqueada. A prova segue do barco até a divisa leste e retorna ao porto.

| Edição | Entrada | Antes da divisa | Depois da divisa |
| --- | --- | --- | --- |
| Normal | [Porto](Normal/two-porto.png) | [Sea025](Normal/two-encosta.png) | [Sea026](Normal/two-leste.png) |
| Hard | [Porto](Hard/two-porto.png) | [Sea025](Hard/two-encosta.png) | [Sea026](Hard/two-leste.png) |

## Comparação com o mapa-múndi

O [verificador](../../../mods/hoenn/gen1-4-saidas-surf/auditar.py) lê os traços azuis do Atlas das duas ROMs. Para os 527 mapas de superfície do sistema JourneyAtlas, ele agrupa casas livres na altitude 1 e usa as origens do GPS para localizar cada grupo no desenho. Exclui áreas inteiras de fundo. As correntes, os eventos e os demais tipos de terreno ainda exigem verificação no jogo.

- Dos 1.417 pixels azuis, 1.338 têm correspondência direta nessa projeção. Em 1.357 pares de pixels vizinhos há continuidade direta.
- Nove pares passam por mapas nativos. Na base do #311, os nove exigiam um desvio maior ou não tinham passagem. Agora há um caminho local nos nove, por Rota 19, Rotas 124, 130, 128, 129 e 125, Ever Grande, Birth Island e o porto de Three Island. O [relatório](atlas.json) mostra cada sequência de mapas.
- Outros 79 pixels em 18 grupos ficam fora dessa comparação automática. Incluem o canal de Celadon, os acessos de Lavender, a Rota 122, praias, trechos de mergulho e símbolos do mapa. Os dois grupos ao lado de Pacifidlog foram conferidos em campo pelas Rotas 132 e 131. Esses 79 pixels não representam 79 passagens faltantes.

O levantamento compara a geometria do mapa com as grades. A visita no emulador se restringe às áreas da alteração. Nenhum número de rota ou traço do mapa-múndi foi alterado para fazer a comparação passar.

## Repetir as travessias

Com a biblioteca de desenvolvimento do mGBA e as dependências de teste do projeto, execute na raiz.

```sh
h=Aqui/ia5-camaras-e-treino/saidas-surf
tmp=$(mktemp -d)
cc -O2 -fPIC -shared "$h/../golpes/estado.c" -o "$tmp/estado.so" -lmgba
python3 "$h/visita.py" "$tmp/estado.so" "$tmp" ambas
```

[Montagem, grades e hashes](../../../mods/hoenn/gen1-4-saidas-surf/README.md) · [Projeto completo no Porymap](../../../Porymap/README.md)
