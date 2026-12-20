# Revisão das ilhotas com vegetação e das pontas de praia

[Comparações no mGBA e grade por célula](../../../Aqui/ia6-kanto/ilhotas/README.md) · [18 mapas inteiros antes e depois](mapas.zip) · [Projeto do Porymap](../../../Porymap/Journey-Gen1-4.zip)

As imagens em mapas.zip são vistas estáticas do terreno e dos objetos com recursos do projeto. Para ver o movimento da espuma e o personagem, consulte as capturas do emulador. Na lista abaixo, Scene é o sufixo de JourneyAtlasScene no Porymap.

| Atlas | Scene | Layout | Casas editadas | Alteração |
|---|---|---|---:|---|
| 90.60 | 008 | J1176 | 27 | Praia livre a oeste e moita mais curta a leste |
| 90.62 | 010 | J1178 | 22 | Grama só na ilha norte |
| 90.64 | 012 | J1180 | 25 | Expandir o norte e preservar a passagem do NPC |
| 90.66 | 014 | J1182 | 29 | Natu em (16,13) e areia na ilha sul |
| 91.32 | 021 | J1248 | 2 | Cantos em (20,11) e (35,17) |
| 91.63 | 026 | J1279 | 2 | Curvas em (12,9) e (21,11) |
| 91.75 | 028 | J1292 | 1 | Curva em (17,26) |
| 91.77 | 030 | J1294 | 1 | Curva em (18,9) |
| 92.32 | 038 | J1348 | 22 | Recuar a vegetação da ponta leste |
| 92.50 | 039 | J1367 | 31 | Ilha sul com areia e NPC em (13,26) |
| 92.52 | 040 | J1369 | 75 | Passagem de areia até a enseada |
| 93.20 | 053 | J1437 | 2 | Curvas em (11,11) e (20,13) |
| 93.21 | 054 | J1438 | 82 | Clareira entre as moitas e ponta em (27,21) |
| 93.22 | 055 | J1439 | 1 | Curva em (23,9) |
| 93.34 | 057 | J1454 | 1 | Curva em (19,23) |
| 93.39 | 062 | J1460 | 1 | Curva em (17,20) |
| 94.10 | 071 | J1531 | 29 | Areia ao norte e grama no interior da ilha sul |
| 94.11 | 072 | J1532 | 26 | Areia a oeste e moita arredondada a leste |

O teste de regressão confirma que cada moita tem mais de quatro casas conectadas e que a grama está separada do mar até nas diagonais. As onze novas casas de terra em 90.64 são a única mudança de elevação. A [revisão geral](../../AVISO-REVISAO-PORYMAP-SURF.md) continua aberta para os demais trechos.
