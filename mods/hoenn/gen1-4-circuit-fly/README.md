# Fly em Circuit Town

[Galeria](../../../docs/design/circuit-fly/README.md) · [Normal](provas/Normal.zip) · [Hard](provas/Hard.zip) · [Hashes e BPS](manifest.json)

Depois de visitar a vila, abra Fly no menu da equipe e selecione o quadrado azul de Circuit Town. O personagem pousa na calçada em frente ao Centro Pokémon da rua norte. Quem já passou pela vila em uma versão anterior pode precisar voltar uma vez para registrar a visita.

## Funcionamento

A Rota 25 e Circuit Town compartilham a seção 125. O Fly usa a chave própria da vila `0x3E00`, ponto 1224 do Atlas em (83,6). O trecho oeste mantém o ponto 107. Os outros destinos seguem o código original, inclusive a exceção de Lavender.

O passo de x=42 para x=43 em 37.44 e a chegada por mudança de mapa registram a visita. O segundo caso consulta a mesma rotina de localização do Atlas, incluindo o terminal 76.48 e a rua norte 96.98. O destino usa o retorno externo 43 do #342 em (14,11). A viagem preserva os requisitos normais para usar Fly.

A rotina ocupa 164 bytes em `[0x4EC180, 0x4EC224)`. O bit persistente `0x1ACD` fica depois das nove reservas das ilhotas (`0x1AC3–0x1ACB`) e antes dos santuários (`0x1AD0`). O tamanho do save e o das ROMs permanecem iguais. A montagem confere os ponteiros, os pontos de entrada e as coordenadas antes de aplicar a alteração. O projeto do Porymap permanece idêntico.

## Reprodução

A partir da raiz, com Python, Pillow, GNU Arm binutils e mGBA de desenvolvimento, use a base do #344. O montador gera os dois BPS de cada edição, testa ida e volta e compara o projeto com o ZIP do repositório.

```sh
dir=mods/hoenn/gen1-4-circuit-fly
work=$(mktemp -d)
mkdir "$work/base"
for file in Pokemon-Journey-Gen1-4-{Normal,Hard}.gba SHA256SUMS; do
    git show "d4b6a9da:roms/$file" > "$work/base/$file"
done
python3 "$dir/montar.py" "$work/base" "$work/saida"
cc -O2 -shared -fPIC tools/rom_hacks/mgba_bridge.c -o "$work/mgba.so" -lmgba
for ed in Normal Hard; do
    cmp "$work/saida/roms/Pokemon-Journey-Gen1-4-$ed.gba" "roms/Pokemon-Journey-Gen1-4-$ed.gba"
    python3 "$dir/provar.py" "$work/mgba.so" "$work/base" roms "$work/provas" "$ed"
done
python3 tools/hoenn/gen1_4_downloads.py
python3 tools/porymap/migrar.py conferir
python3 -m unittest discover -s tools/hoenn -p 'test_gen1_4_circuit*.py'
```

O ensaio usa uma cópia da bateria de testes, posiciona o jogador, marca a treinadora da passagem como vencida e ensina Fly ao primeiro Pokémon. A divisa, o SAVE, o Continue, a seleção no menu da equipe, o pouso, o primeiro passo e a balsa usam os controles do mGBA. Em cada ZIP, `campo.json` registra a ROM, o cursor e as posições. A última dupla de valores de cada captura indica visita registrada e personagem livre para andar.
