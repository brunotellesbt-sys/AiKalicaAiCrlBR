# Porto de Circuit Town e recifes de Hoenn

IA 5 · Gen 1–4 Normal e Hard · Aplicar depois de `gen1-4-eventos-obrigatorios` (#349).

[Antes e depois](../../../docs/design/recifes-sul/README.md) · [302 células alteradas](grade.tsv) · [Arquivos e SHA-256](manifest.json) · [Provas Normal](provas/Normal.zip) · [Provas Hard](provas/Hard.zip)

## O que mudou

| Local | Grade do Porymap | Correção |
| --- | --- | --- |
| Circuit Town | 37.44 · J516 | A cerca acabava em cima do beiral. O tile (61,6) usava `330B`, com passagem livre. A cerca agora dobra em (60,5) e termina em (60,6). Os sete tiles do telhado em x=61–67, y=6 mantêm a arte e ganham colisão. O acesso ao deque passa por (60,7) e a porta permanece em (64,9). |
| Rota 126 | 0.41 · J42 | As pedras mostram a borda oeste em x=1. Completamos as bases de três formações e alinhamos a borda sul em y=78. As seis colunas de água em x=36–41 continuam livres até o canal 93.97. |
| Rota 127 | 0.42 · J43 | Oito pedrinhas em x=0–7, y=78 fecham a horizontal até a encosta, com a continuação para a lateral da 128. |
| Rota 130 | 0.45 · J263 | A barreira acompanha a altura da 131 a oeste e da 129 a leste. A encosta leste tem base contínua. |
| Rota 131 | 0.46 · J319 | Completamos a ponta do paredão em x=48 e duas rochas em y=33. Removemos o contorno duplicado acima das pedras dos mapas do sul. |

A câmera também mostra parte do mapa vizinho. A tabela de prolongamentos do #316 recebeu 32 posições e perdeu 14, dentro da reserva existente. Isso mantém a quina 126/127/128 e a junção 131/130 visíveis quando a câmera muda, sem duplicar a fileira ao voltar pelo canal. As colisões vêm das grades. As ROMs permanecem com 32 MiB cada. A edição preserva barcos, Fly, conexões, eventos e diálogos.

## Conferência

As duas edições passaram pela mesma sequência de 103 comandos direcionais por edição no mGBA, incluindo tentativas bloqueadas. Para isolar os pontos das fotos, o roteiro usa a bateria de bancada do projeto, posiciona o jogador por memória, acelera o texto e usa repelente. A partir de cada ponto, o teste usa o direcional. Na base, dois passos à direita a partir de (59,6) reproduzem a entrada sob o telhado. Na versão corrigida, a cerca bloqueia a aproximação pelos dois lados da curva. O roteiro entra no terminal e retorna à rua, salva ali, reinicia, usa Continue e verifica a barreira de novo.

Na água, o roteiro cruza as divisas 131/130 e 126/127 e o canal 93.97 nos dois sentidos. Tenta descer em cada uma das oito posições fechadas na 127. Os ZIPs guardam capturas originais e `run.json` com coordenadas, comandos e hashes. O teste de regressão confere os tiles, os prolongamentos e a aplicação e reversão dos BPS em ambas as edições.

O revisor local de tiles registrou zero tipos de alerta nos seis recortes conferidos. A comparação automática de câmeras do revisor cobre o litoral de Kanto e Sevii. Em Hoenn, usamos o jogo e a leitura das posições da tabela. A sincronização do Porymap conferiu 11.741 arquivos nas duas edições.

## Reproduzir a partir da raiz

Defina `BASE349` como a pasta das ROMs do #349 com SHA256SUMS. A montagem requer Porymap 6.3.1. Para os percursos, instale os cabeçalhos do mGBA e Pillow.

```sh
m=mods/hoenn/gen1-4-recifes-sul
tmp=$(mktemp -d)
python3 "$m/montar.py" "$BASE349" "$tmp/final"
python3 tools/porymap/migrar.py conferir
python3 tools/hoenn/gen1_4_downloads.py
python3 -m unittest discover -s tools/hoenn -p test_gen1_4_recifes_sul.py
cc -O2 -fPIC -shared tools/rom_hacks/mgba_bridge.c -o "$tmp/mgba.so" -lmgba
for ed in Normal Hard
do
    python3 "$m/provar.py" "$tmp/mgba.so" "$BASE349" "$tmp/provas" "$ed" antes
    python3 "$m/provar.py" "$tmp/mgba.so" "$tmp/final/roms" "$tmp/provas" "$ed" depois
done
```
