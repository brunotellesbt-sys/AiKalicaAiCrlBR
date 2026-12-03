# Recifes e luz dos portos na base Frontier e Pokédex

As candidatas Gen 1–4 Normal e Hard desta camada partem das ROMs `frontier-dex-habitats` do PR #143, que reúnem Phione, Frontier e Pokédex. Cada BPS aplica os cinco reparos de recife do PR #140 e a iluminação de Birth Island e Navel Rock do PR #144 à edição correspondente. [Manifesto da base](../frontier-dex-habitats/validation.json) · [Hashes de entrada, BPS e saída](validation.json)

| Edição | Patch |
| --- | --- |
| Gen 1–4 Normal | [Normal.bps](Normal.bps) |
| Gen 1–4 Hard | [Hard.bps](Hard.bps) |

A partir da raiz do repositório, forneça a ROM do PR #143 e um nome novo para a saída. O comando identifica a edição pelo SHA-256, aplica o BPS, verifica o hash da ROM final e confere os 17 intervalos de terreno e gráficos do Atlas registrados na base.

```sh
python mods/hoenn/coastal-frontier/build.py entrada.gba candidata.gba
```

A opção `--rebuild` produz a mesma ROM a partir das fontes de câmera e iluminação. A montagem foi conferida byte a byte com o BPS nas duas edições, usando Python 3.12, GNU ARM GCC 12.2.1 e binutils 2.40. Os executáveis `arm-none-eabi-*` devem estar no PATH para essa opção.

## Endereços conferidos nesta compilação

A tabela de grupos fica no offset `0x1516b80`. Nas dez entradas de mapa que formam os cinco pares, a compilação Frontier/Pokédex deslocou os layouts originais em `0x58` bytes em relação à compilação do PR #140. Confirmamos também o deslocamento dos bancos e das definições originais dos recifes. O preparador aplica esse deslocamento aos endereços de dados da ROM original. Os gráficos acrescentados pela câmera ocupam a área que começa em `0x1fd8000`, e a iluminação ocupa 80 bytes a partir de `0x1fe8000`. A rotina de desenho continua em `0x08135a44`. A compilação histórica do PR #140 foi repetida com deslocamento zero e reproduziu os dois hashes publicados.

O PR entrega as candidatas marítimas à IA 1. A correção da volta da qualificatória ao PWT do PR #145 usa outra camada e tem um reteste próprio de acesso à praça. [Reteste de rotas, colisões e saves da Frontier](../../../Aqui/provas-gen1-4/ia3/recifes-frontier/README.md) · [Correção do PWT](../gen1-4-qualifier-return/README.md)
