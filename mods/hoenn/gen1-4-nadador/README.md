# Nadador e passagem lateral de Kanto–Sevii Sea 31

Ao sul do píer de Three Isle Port, o nadador agora fica no lado direito do canal. O centro continua livre para seguir ao sul. Dá para surfar até a enseada à direita sem contornar a fileira de pedras.

Quem já salvou nesse ponto pode abrir **Continue** pelo menu do jogo. Um estado instantâneo do emulador pode restaurar a posição antiga do nadador.

## O que mudou no Porymap

O #300 abriu a passagem vertical. O treinador ficou na água a leste do novo contorno, separado de quem vinha do píer. O ponto da foto corresponde a (5,11) em **JourneyAtlasScene014**, mapa 90.66. O [projeto completo](../../../Porymap/README.md) recebeu duas edições.

| Arquivo | Alteração |
|---|---|
| `data/maps/JourneyAtlasScene014/map.json` | Evento local 1 de (10,9) para (5,9). Mantidos o script, a direção e o alcance de duas casas. |
| `data/layouts/J1182/map.bin` | Sete pedras em x=6, y=10–16 viraram água de Surf. Permanecem o limite a oeste e o contorno acima da enseada. |

O [Continue](continue.s) corrige a posição guardada no save e a do personagem já carregado. A rotina só atua no mapa 90.66 quando o evento ainda tem o script original e a coluna antiga. Se o jogador salvou em (5,9), (5,10) ou (5,11), o nadador vai para (4,9) nessa visita. Assim o jogador não fica em cima dele nem inicia uma batalha ao abrir o save. Na próxima entrada, o nadador fica em (5,9). Nenhuma flag de batalha é alterada.

## Testes no mGBA

| Edição | Início do SHA-256 do #300 | Início do SHA-256 atualizado | Saves, imagens e percurso |
|---|---|---|---|
| Normal | `27807410` | `beb939fb` | [Normal.zip](provas/Normal.zip) |
| Hard | `f9b66197` | `7ea78ebd` | [Hard.zip](provas/Hard.zip) |

O [teste de campo](provar.py) reproduz o bloqueio no #300. Depois de salvar e usar Continue na ROM nova, atravessa a abertura, salva sobre a antiga pedra em (6,11), reinicia e percorre as sete casas. Na volta, o nadador aproxima-se pela água e inicia a batalha do treinador `0x5E8`. Outro save verifica o caso em que o jogador ocupava o destino. O teste ainda volta ao cais, reentra pelo norte e percorre o centro nos dois sentidos.

A [montagem](montar.py) encadeia a rotina de retomada em `0x478080` com a do #300. O [manifesto](manifest.json) identifica a origem, as ROMs e os patches nos dois sentidos. Para reproduzir, use Python 3 com Pillow, Porymap 6.3.1 e binutils de arm-none-eabi. A variável `BASE` deve apontar para o diretório das ROMs do #300 e `LIB` para a biblioteca de testes de campo do mGBA.

```bash
p=mods/hoenn/gen1-4-nadador
d=$(mktemp -d)
python3 tools/porymap/instalar.py
export PATH="$HOME/.local/bin:$PATH"
python3 "$p/montar.py" "$BASE" "$d/saida"
for ed in Normal Hard; do
    python3 "$p/provar.py" "$LIB" "$BASE" "$d/saida/roms" "$d/provas" "$ed"
done
python3 tools/porymap/migrar.py conferir
python3 tools/hoenn/gen1_4_downloads.py
python3 -m unittest discover -s tools/hoenn -p 'test_gen1_4_nadador.py'
```
