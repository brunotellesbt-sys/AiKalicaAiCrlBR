# Cinnabar, Lavender Port e Tanoby Ruins

**IA 2 · Gen 1–4 · [Alerta permanente #234](../../alerta-visual-234/README.md) · Casos 06–09.** As imagens mostram as ROMs do #253 e as novas edições [Normal `318566bf` e Hard `79d0515e`](../../../roms/README.md). Cada comparação usa a mesma bateria, reiniciada pelo menu do jogo. A [montagem](../../../mods/hoenn/gen1-4-costa-234/README.md) preserva as mudanças dos ginásios, da Torre, de Four Island e de Nicolas.

## O que mudou para quem joga

- **Cinnabar.** O cais vai de x=4 a 11 em y=15, sustentando toda a fachada. A prova percorre a extremidade oeste, desce até (10,17), confere o bloqueio do casco e volta pela porta do terminal 76.47. Em (8,15) é possível continuar a pé na altura 3 ou em Surf na altura 1. O teste do barco cobre a aproximação pela rampa. As viagens por balsa têm testes próprios.
- **Atrás do ginásio.** Entrando pela Rota 21, o teto ocupava a água e escondia o personagem. O teste parte de um SAVE antigo em (19,0), percorre as seis colunas a partir de x=17 e tenta descer em cada uma. O telhado fica fora do canal e bloqueia os seis passos. A porta na frente continua levando ao ginásio 46.0.
- **Lavender Port.** As três cenas ficam na Rota 12 (37.30), a oeste do mapa do terminal. O teste coleta a TM48, dá uma volta completa em Surf ao redor da ilha e retorna sem duplicar o item. Também passa pelas duas passarelas e pela porta da casa azul (12,86), com retorno do interior 57.2.
- **Tanoby Ruins.** A saída de Sevault Canyon termina num gramado contornado. O teste faz a curva por baixo em Surf e desembarca novamente a leste.

[Campo e divisas](campo.zip) · [Script](costa.py) · [Regressão automática](../../../tools/hoenn/test_gen1_4_costa_234.py) · [Somas dos arquivos](SHA256SUMS)

São **14 baterias do #253 por edição**. Cada uma passou por mais dois ciclos de SAVE, reinício e Continue na edição nova. Os registros por edição incluem 135 passos conferidos e 80 quadros. Antes do primeiro passo, o teste compara as células corrigidas na janela carregada. Nas divisas, também compara a janela na volta. As partidas usam 24 insígnias, posição inicial assistida, texto rápido e Repel. O mGBA avança sem esperar o tempo real. Os movimentos e salvamentos usam o controle do jogo. Os testes cobrem estes percursos dirigidos.

| Lado de partida | Entrada testada | Arquivo por edição em `campo.zip` |
| --- | --- | --- |
| Rota 20 (0,6) | Cinnabar (23,6) | `37-38.json` |
| Rota 21 (19,49) | Cinnabar (19,0) | `37-40.json` |
| 91.82 (2,0) | Cinnabar (8,19) | `91-82.json` |
| 90.53 (0,2) | Rota 12 (23,57) | `90-53.json` |
| Lavender Port (0,25) | Rota 12 (23,85) | `76-17.json` |
| Sevault Canyon (16,79) | Tanoby Ruins (64,0) | `37-60.json` |

## Mapas completos

Os mosaicos usam câmeras sobrepostas do mGBA e retiram o personagem usando a segunda câmera. A água e os NPCs podem mudar entre capturas. Em Tanoby Ruins, a câmera percorre a parte a leste de x=127 com o controle para evitar o limite do comando de posicionamento.

| Mapa | Normal | Hard |
| --- | --- | --- |
| Cinnabar | [Antes](mapas/antes/Normal/37-8.png) · [Depois](mapas/depois/Normal/37-8.png) | [Antes](mapas/antes/Hard/37-8.png) · [Depois](mapas/depois/Hard/37-8.png) |
| Rota 12 | [Antes](mapas/antes/Normal/37-30.png) · [Depois](mapas/depois/Normal/37-30.png) | [Antes](mapas/antes/Hard/37-30.png) · [Depois](mapas/depois/Hard/37-30.png) |
| Tanoby Ruins | [Antes](mapas/antes/Normal/37-61.png) · [Depois](mapas/depois/Normal/37-61.png) | [Antes](mapas/antes/Hard/37-61.png) · [Depois](mapas/depois/Hard/37-61.png) |

A triagem leu 2.048 cabeçalhos por edição e examinou o banco de margens em 184 mapas e o de rochas em 38. O controle do #253 aponta cinco trechos com grama e água sem contorno. Os inventários [Normal](inventario-Normal.json) e [Hard](inventario-Hard.json) mostram zero ocorrências desse padrão. Os outros mapas e os demais casos do #234 continuam sujeitos à revisão visual.

## Normal

| Cena | #253 | Após Continue na nova ROM |
| --- | --- | --- |
| Cinnabar · o apoio do porto alcança a extremidade esquerda da fachada em x=4 | ![Normal 06 antes](Normal/06-antes.png) | ![Normal 06 depois](Normal/06-depois.png) |
| A antiga água livre em (4,15) agora permite Surf sob a extensão do cais | ![Normal 06-mar antes](Normal/06-mar-antes.png) | ![Normal 06-mar depois](Normal/06-mar-depois.png) |
| Entrada pela Rota 21 · jogador visível em (19,0) antes de dar um passo | ![Normal telhado antes](Normal/telhado-antes.png) | ![Normal telhado depois](Normal/telhado-depois.png) |
| Borda leste junto à placa do ginásio em (22,6) | ![Normal leste antes](Normal/leste-antes.png) | ![Normal leste depois](Normal/leste-depois.png) |
| Lavender Port · ilha da TM48 e cantos fechados | ![Normal 07 antes](Normal/07-antes.png) | ![Normal 07 depois](Normal/07-depois.png) |
| Lavender Port · junção entre as duas passarelas | ![Normal 08 antes](Normal/08-antes.png) | ![Normal 08 depois](Normal/08-depois.png) |
| Lavender Port · margem da casa azul até a base da cerca | ![Normal 09 antes](Normal/09-antes.png) | ![Normal 09 depois](Normal/09-depois.png) |
| Tanoby Ruins · bordas do gramado abaixo de Sevault Canyon | ![Normal sul antes](Normal/sul-antes.png) | ![Normal sul depois](Normal/sul-depois.png) |

| A pé em (8,15) | Em Surf em (8,15) | Rampa e barco | Ginásio |
| --- | --- | --- | --- |
| ![A pé](Normal/pe-apoio.png) | ![Surf](Normal/surf-apoio.png) | ![Rampa](Normal/06-barco.png) | ![Entrada](Normal/ginasio.png) |

| Coleta da TM48 | Passarela oeste | Passarela norte | Casa azul |
| --- | --- | --- | --- |
| ![Item](Normal/07-item.png) | ![Oeste](Normal/08-oeste.png) | ![Norte](Normal/08-norte.png) | ![Casa](Normal/09-casa.png) |

## Hard

| Cena | #253 | Após Continue na nova ROM |
| --- | --- | --- |
| Cinnabar · o apoio do porto alcança a extremidade esquerda da fachada em x=4 | ![Hard 06 antes](Hard/06-antes.png) | ![Hard 06 depois](Hard/06-depois.png) |
| A antiga água livre em (4,15) agora permite Surf sob a extensão do cais | ![Hard 06-mar antes](Hard/06-mar-antes.png) | ![Hard 06-mar depois](Hard/06-mar-depois.png) |
| Entrada pela Rota 21 · jogador visível em (19,0) antes de dar um passo | ![Hard telhado antes](Hard/telhado-antes.png) | ![Hard telhado depois](Hard/telhado-depois.png) |
| Borda leste junto à placa do ginásio em (22,6) | ![Hard leste antes](Hard/leste-antes.png) | ![Hard leste depois](Hard/leste-depois.png) |
| Lavender Port · ilha da TM48 e cantos fechados | ![Hard 07 antes](Hard/07-antes.png) | ![Hard 07 depois](Hard/07-depois.png) |
| Lavender Port · junção entre as duas passarelas | ![Hard 08 antes](Hard/08-antes.png) | ![Hard 08 depois](Hard/08-depois.png) |
| Lavender Port · margem da casa azul até a base da cerca | ![Hard 09 antes](Hard/09-antes.png) | ![Hard 09 depois](Hard/09-depois.png) |
| Tanoby Ruins · bordas do gramado abaixo de Sevault Canyon | ![Hard sul antes](Hard/sul-antes.png) | ![Hard sul depois](Hard/sul-depois.png) |

| A pé em (8,15) | Em Surf em (8,15) | Rampa e barco | Ginásio |
| --- | --- | --- | --- |
| ![A pé](Hard/pe-apoio.png) | ![Surf](Hard/surf-apoio.png) | ![Rampa](Hard/06-barco.png) | ![Entrada](Hard/ginasio.png) |

| Coleta da TM48 | Passarela oeste | Passarela norte | Casa azul |
| --- | --- | --- | --- |
| ![Item](Hard/07-item.png) | ![Oeste](Hard/08-oeste.png) | ![Norte](Hard/08-norte.png) | ![Casa](Hard/09-casa.png) |

## Repetição

Na raiz, use Python 3.11+, Pillow, um compilador C e libmgba-dev. O script cria pastas temporárias para as partidas. Informe uma pasta de resultados nova em `run`. A [montagem](../../../mods/hoenn/gen1-4-costa-234/README.md) explica como recuperar `base` do #253.

```bash
set -eu
p=Aqui/provas-ia2-gen1-4/costa-234
u=Aqui/alerta-visual-234/ia1/v13
run=$(mktemp -d)
cc -O2 -shared -fPIC Aqui/provas-ia2-gen1-4/rodada-144/bridge_campo.c -lmgba -o "$run/campo.so"
python3 "$u/triagem.py" roms "$run/triagem"
for ed in Normal Hard; do
  python3 "$p/costa.py" "$run/campo.so" "$base" roms "$run/costa" "$ed"
  python3 "$p/mapas.py" "$run/campo.so" "$base" "$ed" "$run/antes"
  python3 "$p/mapas.py" "$run/campo.so" roms "$ed" "$run/depois"
done
(cd "$p" && sha256sum -c SHA256SUMS)
python3 -m unittest discover -s tools/hoenn -p test_gen1_4_costa_234.py -v
```
