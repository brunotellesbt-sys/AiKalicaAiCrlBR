# Gen 1–4 · Encosta do porto de Two Island

Em TwoIsland_Frlg (37.13), olhe para a direita do barco em (15,19). A área jogável tem 48 × 20 blocos. A câmera mostra mais terreno ao sul. O filtro de mar aberto preenchia essa faixa com água e interrompia os três patamares da península na última linha do mapa.

[grade.py](grade.py) desenha uma curva para cada patamar nas linhas 20 a 23. Uma linha de pedrinhas vai até a rocha, de x=0 a 15. O contorno continua a leste da cerca e no encontro noroeste com TwoIsland_CapeBrink_Frlg. Os 34 blocos internos de J633 e os 12 de J641 que mudam de desenho conservam a altura e a colisão. Os eventos, as ligações e o traçado navegável da Coast 33 permanecem iguais.

## Como a câmera lê a borda

- O Porymap lê e grava a borda de J633 em 64 × 36, uma margem de oito blocos por lado. No formato FRLG cada dimensão ocupa um byte. A leitura do arquivo continua limitada aos bytes disponíveis.
- A borda ocupa o intervalo de ROM de `0x522000` até antes de `0x523200`. O desvio em `0x477C2E` usa os 12 bytes em `0x477C58` para selecionar a leitura nativa pelo endereço da borda. A projeção entre mapas conserva o identificador de recife do #299.
- Os cinco espaços livres de `0x3DC` a `0x3E0` no banco secundário combinam o fundo animado de água com a rocha local. A montagem verifica se esses espaços continuam livres antes de gravar.

## Reprodução

Use o diretório de ROMs do #303 com o arquivo SHA256SUMS. A montagem requer Python, Pillow, Porymap 6.3.1 e as ferramentas arm-none-eabi-as e arm-none-eabi-objcopy.

```sh
python3 tools/porymap/instalar.py
export PATH="$HOME/.local/bin:$PATH"
python3 mods/hoenn/gen1-4-encosta/montar.py /caminho/roms-303 /caminho/saida
```

[manifest.json](manifest.json) registra os arquivos do projeto e os hashes das ROMs e dos patches reversíveis. Na árvore desta entrega, `python3 tools/porymap/migrar.py conferir` compara o ZIP versionado com a exportação das duas ROMs.

[Percurso no mGBA e imagens da divisa](../../../Aqui/ia5-camaras-e-treino/encosta/README.md)
