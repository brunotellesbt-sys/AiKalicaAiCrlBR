# Rota 97 e Casa dos Ciclistas

Na Gen 1–4 Normal e Hard, a nova rota de Surf liga a margem da Rota 18, a leste do portão da Cycling Road, à curva da Rota 26. Ao chegar à curva, vá ao norte para Celadon ou a leste para Vermilion. A entrada da Safari Zone continua livre. [Veja as capturas e os testes no mGBA](../../../Aqui/provas-ia2-gen1-4/ciclismo/README.md).

![Atlas das edições Gen 1–4 com a nova ligação a oeste de Fuchsia](atlas.png)

## Família e desafio

Depois de escolher o inicial, fale com o pai em casa. Ele se identifica como DAD e entrega a Good Rod e a Mach Bike na mesma conversa. Em Littleroot é a mãe que entrega. Quem já recebeu a vara pode voltar para buscar a bicicleta. A verificação de posse inclui o PC e mantém os registros anteriores e a distribuição dos HMs.

Nas antigas lojas de Mauville e Cerulean, seis insígnias no total liberam o convite. Aceite, vença os seis ciclistas em qualquer ordem e fale com o vendedor para a sétima batalha. A bolsa recebe cinco Star Pieces uma vez por casa. Se faltar espaço, libere um lugar e volte ao balcão. O jogador pode sair, salvar e voltar. Perder um duelo mantém as vitórias anteriores.

## Integração para as outras IAs

A base é o PR #306 em `4ece702`. A montagem confere o SHA-256 das duas entradas e recusa áreas inesperadas. O [manifesto](manifest.json) inclui as reversões BPS. Os arquivos de distribuição são o [projeto Porymap](../../../Porymap/Journey-Gen1-4.zip), as [duas ROMs](../../../roms/README.md) e o Atlas. Inclua os três no mesmo PR sempre que a edição afetar o mapa do mundo. Um PR de mapa deve trazer o projeto e ambas as ROMs sincronizadas.

| Mapa | Alteração |
| --- | --- |
| 37.36 · Route18_Frlg · J509 | 55 células junto à placa. A saída norte com deslocamento 0 leva à Rota 17. A segunda usa +32 para a Rota 97. |
| 96.12 · JourneyCyclingChannel · J1837 | Canal de 76 × 80, com 4.797 alterações sobre o mar inicial. Norte +48, sul −32. Usa o mesmo conjunto de encontros do canal de Celadon. |
| 96.9 · JourneyCeladonChannel · J1836 | 58 células no recife sul e uma ligação com deslocamento −48. Os quatro treinadores, o porto e as saídas anteriores foram preservados. |
| 10.1 · Mauville e 41.6 · Cerulean | Vendedor local 1, ciclistas de 2 a 7. Preservar o acesso ao balcão pelo piso de Cerulean em (7,5). |

O script C e a montagem ficam em [circuito.c](circuito.c) e [casas.py](casas.py). Reservar o intervalo de ROM de `0x519000` até antes de `0x51EC00`. Os dois placares usam `0x409D` e `0x40A1`, com assinatura `0xC1` no byte alto. No byte baixo, os bits 0 a 5 registram os ciclistas vencidos, o bit 6 registra o vendedor e o bit 7 registra o pagamento. A seleção das equipes 819–825 e 1660–1666 no banco alternativo exige a rotina de retorno deste desafio. Os demais combates continuam usando o seletor anterior. Os níveis reais seguem o ajuste de dificuldade da campanha.

## Reproduzir

Use o Porymap 6.3.1, Python com Pillow e o compilador e binutils arm-none-eabi. Na raiz, para conferir a edição recebida e refazer a montagem sobre o par anterior, execute os comandos abaixo. A variável `base` aponta para uma pasta com as duas ROMs do #306. O destino deve ser novo.

```sh
python3 tools/porymap/instalar.py
export PATH="$HOME/.local/bin:$PATH"
python3 tools/porymap/migrar.py conferir
python3 mods/hoenn/gen1-4-ciclismo/montar.py "$base" "$destino"
PYTHONPATH=tools/hoenn python3 -m unittest -v test_gen1_4_ciclismo test_gen1_4_rotas_surf test_gen1_4_surf_122_sevii
```

O montador cria o mapa e os vínculos, aplica as três grades pela API do Porymap, lê cada célula de volta, grava a dupla e compara a reexportação com o projeto editado. A mudança de estrutura exige esta montagem específica. As edições seguintes em grades existentes podem usar o [fluxo comum](../../../Porymap/README.md).
