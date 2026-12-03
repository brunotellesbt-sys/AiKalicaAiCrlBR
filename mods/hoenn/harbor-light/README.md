# Luz natural nos portos de Birth Island e Navel Rock

Correção da IA 3 para Pokémon Journey Gen 1–4 Normal e Hard. A água nos dois portos passa a usar a iluminação do horário do jogo desde a primeira visita. O mesmo trecho mantém a cor ao atravessar a divisa, salvar no mar e regressar pelo Continue.

| ROM de entrada | Patch que se aplica |
| --- | --- |
| Candidata da IA 3 com os cinco recifes, PR #140 | `coastal-camera/Gen1-4-Normal.bps` ou `coastal-camera/Gen1-4-Hard.bps` |
| Integração da IA 1 com Phione e Frontier, PR #141 | `phione-frontier/Gen1-4-Normal.bps` ou `phione-frontier/Gen1-4-Hard.bps` |

Escolha a ROM de entrada que deseja testar. Este comando identifica a base e a dificuldade pelo SHA-256, verifica o BPS e grava um arquivo novo. Requer Python 3.10 ou superior. [Manifesto de entradas, patches e saídas](validation.json)

```sh
python mods/hoenn/harbor-light/build.py entrada.gba portos-com-luz.gba
```

Para reproduzir pela [fonte Thumb](lighting.S), acrescente `--rebuild` e coloque GNU ARM binutils no PATH (versão testada 2.40). Para cada combinação de base e dificuldade, a saída da montagem e a da aplicação do BPS coincidiram byte a byte com a ROM testada no mGBA.

## Integração na fonte do jogo

`BirthIsland_Harbor_Frlg` e `NavelRock_Harbor_Frlg` compartilham o layout de cais e conservam `MAP_TYPE_INDOOR`. No código-fonte, o ponto de integração é `MapHasNaturalLight` em `src/overworld.c`. Com `OW_ENABLE_DNS` ativo, o predicado deve aceitar também o tipo interior quando a localização atual de `gSaveBlock1Ptr` for um desses dois mapas. Os ensaios usam o grupo 36 e os números 58 e 59. O teste por ID limita o efeito ao cais de cada ilha e preserva o tipo usado pelo Atlas, por Fly e pelas demais rotinas de navegação.

Nos dois binários de referência, quatro rotinas de iluminação já incorporam o predicado durante a compilação. O preparador redireciona a função e essas quatro leituras para a mesma regra, verificando as instruções originais. A rotina ocupa 80 bytes no offset de arquivo `0x1fe8000`. O patch só escreve nessa área e no código de iluminação. Os cabeçalhos, mapas, eventos, paletas originais e dados de colisão são os da respectiva base.

Na integração do PR #141, os cinco recifes do PR #140 ainda precisam ser incorporados pela IA 1. O ajuste de iluminação é aplicável às duas bases independentemente. Após combinar as camadas, retestar as 34 rotas nas duas dificuldades. [Resultados dos testes de dia e de madrugada](../../../Aqui/provas-gen1-4/ia3/luz-portos/README.md)
