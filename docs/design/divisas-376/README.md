# Travessias entre bancos gráficos diferentes

[Inventário](../../../Aqui/divisas-376/divisas.tsv) · [Provas Normal](../../../Aqui/divisas-376/Normal.zip) · [Provas Hard](../../../Aqui/divisas-376/Hard.zip) · [Aviso #376](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/376)

O objetivo é detectar perda de controle, posição incorreta e acúmulo de memória nas trocas contínuas de mapa. Os cabeçalhos ativos das ROMs do #381 e a conferência do Porymap deram a mesma base nas duas edições. Os merges #382 e #383 mantiveram os cartuchos. O [apoio da IA A](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/376#issuecomment-8247038291) assumiu as provas verticais e o diagnóstico complementar das rotas 112 e 111.

| Conexão entre bancos diferentes | Pares | Verificação por edição |
|---|---:|---|
| Surf | 239 | 30 travessias por par |
| A pé | 29 | 30 travessias por par |
| Fechada | 14 | Colisão nos dois lados |
| Dive | 7 | Vínculos de mergulho e retorno no inventário |

Os 268 pares navegáveis ou caminháveis somam **8.040 travessias por edição**. Em 103 pares muda o banco primário. Nos outros 165 muda apenas o secundário. Cada ensaio percorre um contato em ambos os sentidos e conserva a sessão por 15 idas e voltas. Cada chegada exige posição, mapa, modo de movimento, controle e zero buffers gráficos pendentes. A partir da segunda chegada de cada lado, a memória livre e o maior bloco livre desse lado não podem diminuir.

## Como ler as provas

Localize a linha no TSV. O nome de cada par indica a origem, o sentido canônico e o destino. L é leste e S é sul. Os endereços identificam os bancos primário e secundário dos dois layouts. As colunas de ida e volta indicam os deslocamentos das conexões, em casas.

No ZIP, abra o JSON de mesmo nome. A primeira amostra mostra a partida e as 30 seguintes mostram o percurso. As imagens 0, 1, 2 e 30 registram a vista inicial, a entrada, o primeiro retorno e o fim. Em Scene064, há também seis baterias de ensaio por edição. As seis passaram por SAVE no menu, reinício, Continue e mais uma ida e volta. Use cópias com a ROM correspondente.

| Edição Gen 1–4 | SHA-256 da ROM |
|---|---|
| Normal | `4fcd2d34d0ce7759fa136a13cb22acfa981e72b3a5ab4b212942f9eedb03c9ba` |
| Hard | `ce377ee38c3d4971ae7f445b0fc4a659b71dc61bdcac7be7e5fcbd8008eff98f` |

## O que exigiu uma segunda verificação

- **Scene064**. No caminho para Scene062, após retornar a (38,7), o terceiro comando podia terminar ainda nessa casa, com controle e zero buffers pendentes. O teste agora aguarda 90 quadros quando a posição diverge. Só repete a direção se o personagem continuar na origem. O registro `delays` guarda a leitura intermediária. A confirmação exige alcançar (0,23) em Scene062 e voltar. Esse comportamento não demonstrou travamento permanente.
- **PokéNav**. Uma ligação interrompe o deslocamento até o fim do diálogo. O ensaio de Rustboro completa o tutorial com o Sr. Stone pelos botões e volta a pé antes da contagem. Na chegada a Slateport a leitura aguarda 200 quadros extras para a indicação de área desaparecer.
- **Rotas 111 e 112**. No contato sul observei uma variação de 216 bytes no lado da 111. A memória voltava ao patamar anterior na 112. As 30 travessias publicadas usam o contato norte, com a mesma verificação de memória. O contato sul não está certificado. A [Hard](../../../Aqui/divisas-376/sul-112/Hard.json) reprovou na comparação com a segunda chegada. Na [Normal](../../../Aqui/divisas-376/sul-112/Normal.json), a segunda chegada já usava os 216 bytes adicionais. O total voltava ao mesmo patamar nas 15 saídas de cada edição. A [investigação da alocação](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/376#issuecomment-8247025026) segue aberta. Para repeti-lo, use `Route112-L-Route111 --choice 5` em uma pasta separada.
- **Rotas 118 e 119**. O posicionamento direto na 119 pode redirecionar o jogador. A prova começa na 118 e cruza a pé para a 119. Em Slateport e Rota 134, a medição também parte da rota para evitar o evento de entrada no posicionamento inicial.
- **Saffron e Rota 6**. Os deslocamentos são 12 e 0. Nenhuma casa da borda norte da Rota 6 permite atravessar. O inventário aceita a diferença apenas quando os dois sentidos estão fechados.

Esta rodada cobre um ponto por divisa lateral aberta. Outros pontos da mesma borda, a execução de Dive, a revisão visual manual de cada imagem e a campanha completa ficam fora da contagem. Não houve alteração de ROM, mapa ou bateria do jogador.

## Reprodução

Use Python 3, Pillow, compilador C e libmgba-dev. O ensaio usa o mGBA sem limitador, texto rápido e cópias das baterias de 24 insígnias. Cada trecho prepara mapa e posição de partida e 500 passos de repelente. A medição usa os direcionais, sem reposicionar o jogador. As rodadas podem partir de baterias separadas entre pares.

```sh
a=Aqui/divisas-376
out=$(mktemp -d)
python3 tools/porymap/migrar.py conferir
python3 "$a/inventario.py" > "$out/divisas.tsv"
cmp "$a/divisas.tsv" "$out/divisas.tsv"
cc -O2 -shared -fPIC tools/rom_hacks/mgba_bridge.c -lmgba -o "$out/mgba.so"
for ed in Normal Hard; do
    python3 "$a/travessias.py" "$out/mgba.so" "$ed" "$out/campo"
done
python3 "$a/empacotar.py" "$out" "$out/campo"
PYTHONPATH=tools/hoenn python3 -m unittest -v test_gen1_4_divisas_376
```

Para uma única prova, acrescente o nome do par ao comando de campo, por exemplo `Scene064-L-Scene062`. O empacotador exige os 268 pares e aceita pastas adicionais de repetição em ordem cronológica. O teste de regressão lê os ZIPs versionados e recupera a ROM da camada do #381 caso a campanha avance.
