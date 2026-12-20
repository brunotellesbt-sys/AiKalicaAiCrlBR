# Rotas de Surf da Gen 1–4

A [lista de rotas](../../../Aqui/ia5-camaras-e-treino/rotas-surf/README.md) começa depois da Rota 25 de Kanto e termina na 96. As Rotas 97 a 100 ficam livres. Hoenn continua a partir da 101. A numeração segue trechos navegáveis contínuos. Uma mudança de mapa interno ou um mergulho dentro do mesmo trecho conserva o número.

## Cadastro e nomes

- [rotas.tsv](rotas.tsv) relaciona o número e a descrição geográfica com as chaves de grupo e mapa. São 494 mapas de superfície e cinco de mergulho. Os locais de desembarque mantêm o nome da cidade, ilha, porto ou rota original. As cavernas continuam com nome próprio.
- O Atlas usa a tabela de 1.223 pontos em `0x4E24C8`. As duas escalas, o GPS e o aviso de entrada consultam os mesmos nomes. Além das 499 entradas da lista, o cursor ainda considera 267 pontos de antigas ligações marítimas. Cada um recebe o número da superfície atual mais próxima. Os pontos conservam as coordenadas e as ligações desativadas continuam fechadas.
- [aviso.js](aviso.js) ativa a exibição do nome no Porymap 6.3.1. A montagem replica o valor lido no canal de Celadon em `show_map_name` nos mapas da lista. O único campo de mapa alterado é essa opção. Não há mudança em blocos, colisões, conexões ou encontros.
- [entrada.s](entrada.s) compara o número de origem e destino na travessia por conexão. A chamada em `0x1A6FAE` mantém a janela atual quando o número é o mesmo. A rotina, o índice e os textos usam a faixa de `0x523200` até antes de `0x524400`, logo depois da borda de Two Island.
- Os textos seguem o idioma local. A placa e os três treinadores do canal usam ROTA 26. Há novas indicações no estaleiro de Lavender, na missão da Equipe Aqua e na pista de Titan Cave. O barco indica PETALBURG PORT para o terminal de desembarque. A Rota 38 fica no mar. Os 105 textos após batalhas e as cinco falas da Equipe Aqua usam o número do mapa de cada personagem.

## Reprodução

Use a pasta de ROMs e o SHA256SUMS da revisão `ed6e5506` do PR #304. A montagem usa Python, Pillow, Porymap 6.3.1 e os utilitários arm-none-eabi-as e arm-none-eabi-objcopy.

```sh
python3 tools/porymap/instalar.py
export PATH="$HOME/.local/bin:$PATH"
python3 mods/hoenn/gen1-4-rotas-surf/montar.py /caminho/roms-304 /caminho/saida
```

[manifest.json](manifest.json) contém a lista de arquivos alterados e os hashes da base, do resultado e dos patches de ida e volta. Para conferir esta entrega na raiz do repositório, execute os comandos abaixo.

```sh
python3 tools/hoenn/gen1_4_downloads.py
python3 tools/porymap/migrar.py conferir
python3 -m unittest discover -s tools/hoenn -p 'test_gen1_4_rotas_surf.py'
```
