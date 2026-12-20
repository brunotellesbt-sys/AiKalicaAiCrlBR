# Saída sul de Three Isle Port · Gen 1–4

Na ponta direita do píer de madeira, ao lado do telhado vermelho, use Surf e siga para o sul. A abertura fica em frente ao píer e tem cinco casas de largura. A ligação a oeste continua aberta. Se você salvou em frente à antiga barreira, abra a ROM atualizada e use **Continue** no menu do jogo. Um estado instantâneo do emulador pode restaurar a grade antiga.

## Localização

O cursor do mapa-múndi indicava **Kanto–Sevii Sea 31**. O nome do porto na tela do jogo é **Three Isle Port**. A cena do cais corresponde ao mapa `37.49`, em (13,17), e a barreira ficava logo abaixo de (13,25). O nome do trecho no Atlas e o número interno da sala usam identificadores diferentes. Two Island, mapa `37.13`, permanece intacta.

O Atlas já mostrava a linha vertical. Faltavam a conexão ao sul do porto e o caminho sobre as 17 linhas que o jogo tratava como cenário. O [projeto do Porymap](../../../Porymap/README.md) agora contém as duas conexões e os 37 blocos alterados.

| Mapa | Alteração da grade | Conexão nova |
|---|---|---|
| ThreeIsland_Port_Frlg · J643 | Cinco pedras viraram água em x=11–15, y=26 | Sul, deslocamento +10 |
| JourneyAtlasScene014 · J1182 | Cinco pedras viraram água em x=1–5, y=17. Uma fileira de cada lado completa o contorno com 27 pedras | Norte, deslocamento −10 |

A [rotina da passagem](canal.s) posiciona o jogador na coluna 204 do Atlas. A posição passa de (204,51) no cais para (204,54) no canal e chega a (204,64) no cruzamento. O Continue reconstrói a vizinhança quando o save pode conter a antiga parede.

Ao atravessar a divisa repetidamente, o jogo reservava outros 20 KiB por troca de mapa. Os dois bancos primários usam os mesmos 640 tiles. A [montagem](montar.py) verifica essa equivalência antes de permitir que o motor reaproveite os gráficos já carregados. As paletas, animações e os gráficos secundários continuam sob controle do motor. O código e as listas de vizinhos ocupam o intervalo `[0x477F00, 0x478080)`.

## Verificação no mGBA

| Edição | Base do [PR #299](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/pull/299) | SHA-256 atual, início | Provas |
|---|---|---|---|
| Normal | `4328ef3b` | `27807410` | [Percurso e saves](provas/Normal.zip) |
| Hard | `e787bce8` | `f9b66197` | [Percurso e saves](provas/Hard.zip) |

O [ensaio](provar.py) posiciona o personagem no cais da versão anterior e ativa Repel na bateria de teste. Dali em diante usa os controles do jogo. Ele confirma o bloqueio original e salva pelo menu. Na versão nova, abre Continue, verifica os 37 blocos na memória, cruza as cinco colunas nos dois sentidos e testa as duas laterais. O contador de buffers temporários fica em zero nas dez travessias da divisa.

O ensaio também salva e reinicia no meio do canal, testa o acesso a oeste em `90.68`, desce por `91.6`, `91.49` e `91.52` até o cruzamento em `91.64` e volta ao cais. Cada ZIP inclui os dois saves, três imagens e `campo.json` com o percurso e sete leituras do mapa-múndi. O [manifesto](manifest.json) contém as somas completas e os nomes dos arquivos alterados no editor.

## Reprodução

Na raiz do repositório, use Python 3 com Pillow e os binutils de arm-none-eabi. A variável `BASE` aponta para o diretório das duas ROMs do #299 e `LIB` para a biblioteca do mGBA dos testes de campo.

```bash
p=mods/hoenn/gen1-4-sea31
d=$(mktemp -d)
python3 tools/porymap/instalar.py
export PATH="$HOME/.local/bin:$PATH"
python3 "$p/montar.py" "$BASE" "$d/saida"
for ed in Normal Hard; do
    python3 "$p/provar.py" "$LIB" "$BASE" "$d/saida/roms" "$d/provas" "$ed"
done
python3 tools/porymap/migrar.py conferir
python3 tools/hoenn/gen1_4_downloads.py
python3 -m unittest discover -s tools/hoenn -p 'test_gen1_4_sea31.py'
```
