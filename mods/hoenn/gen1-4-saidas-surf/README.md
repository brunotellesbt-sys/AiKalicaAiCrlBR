# Four Island e as saídas de Surf da Gen 1–4

Em Four Island, contorne o iate pela parte de cima. Desça entre o iate e o barco pequeno, pelas seis casas livres. A faixa passa por Sea224 e continua em Sea229, na Rota 66. O acesso a oeste pela Coast06 segue aberto. A [prova em campo](../../../Aqui/ia5-camaras-e-treino/saidas-surf/README.md) identifica as outras 15 passagens.

## O que mudou

Na base [#311](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/pull/311), Four Island só tinha conexão a oeste. O extremo norte da Rota 66 estava fechado. Havia água com colisão no lugar de pedrinhas sob o iate e uma falha ao lado da encosta. Em J635, a última linha de mar agora tem um recife dos dois lados da abertura em x=9–14. As quatro peças de gelo, o cais e os barcos permanecem no lugar. A linha oeste deixa livres as seis casas de y=30–35.

[montar.py](montar.py) trabalha sobre o ZIP completo e usa o Porymap 6.3.1 para editar e reler os blocos. São 586 alterações em 29 grades, mais 32 conexões de passagem e duas de continuidade visual. A faixa sul das Rotas 132 e 131 e de Pacifidlog termina com a face da encosta. Os números, encontros, eventos e desenhos do Atlas foram preservados.

- Two Island incorpora ao mapa J633 as quatro fileiras inferiores que antes só apareciam na borda. A grade de 48 × 24 ocupa de `0x51E200` até antes de `0x51EB00`. Sea025 e Sea026 usam os mesmos bancos para desenhar os três patamares de rocha. A conexão adicional com Sea026 só mostra a face leste na câmera. A fileira superior de Sea026 segue inteiramente fechada.
- A tabela de conexões e os adaptadores de gráficos cabem entre `0x51A400` e `0x51B000` exclusivo. Quatro divisas usam o mesmo gráfico primário em bancos FRLG distintos. A chamada em `0x1A6F50` reaproveita a rotina já usada em Water Path e na Rota 97.
- A tabela da janela de câmera passa a ocupar parte de `0x520000` até antes de `0x522000`. O leitor em `0x51EE24` conserva as entradas anteriores e recebe as novas substituições das grades locais e vizinhas.
- O [manifesto](manifest.json) identifica as ROMs de entrada e saída, os arquivos do projeto alterados e os quatro BPS reversíveis. O ZIP foi exportado novamente das duas ROMs e comparado com o projeto editado.

## Como reproduzir

Na raiz do repositório, com a base de `1ca01a5b`, coloque as duas ROMs de jogador Gen 1–4, o arquivo `SHA256SUMS` e `Journey-Gen1-4.zip` juntos na pasta indicada por `BASE`. Use uma pasta de saída nova.

```sh
python3 tools/porymap/instalar.py
export PATH="$HOME/.local/bin:$PATH"
python3 mods/hoenn/gen1-4-saidas-surf/montar.py "$BASE" "$SAIDA"
```

Para conferir os arquivos desta entrega, execute os comandos abaixo na raiz.

```sh
python3 tools/porymap/migrar.py conferir
python3 mods/hoenn/gen1-4-saidas-surf/auditar.py
PYTHONPATH=tools/hoenn python3 -m unittest tools/hoenn/test_gen1_4_saidas_surf.py
python3 tools/hoenn/gen1_4_downloads.py
```

O teste desfaz e reaplica a camada, compara os dois níveis de zoom, verifica cada faixa e exige que o percurso de campo corresponda aos hashes publicados no PR. O [relatório do Atlas](../../../Aqui/ia5-camaras-e-treino/saidas-surf/atlas.json) separa os trechos projetados diretamente, os que cruzam um mapa nativo e as áreas fora dessa projeção.
