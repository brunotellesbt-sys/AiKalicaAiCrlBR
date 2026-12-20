# Rotas de Surf de 26 a 96

Os números dão continuidade à Rota 25 de Kanto. O canal de Celadon até Vermilion é a Rota 26. Ao sul de Cinnabar, siga pelas Rotas 36, 37 e 38 na missão da Equipe Aqua. A saída de Three Isle Port para Titan Cave fica na Rota 56.

A coluna de trecho serve para localizar cada rota. No jogo, o Atlas e a janela de entrada mostram o nome curto, como `ROUTE 26`. As falas em português usam `ROTA 26`. As rotas já existentes de Kanto e Hoenn conservam os números originais.

## Conferência no mGBA

| Situação | Normal | Hard |
|---|---|---|
| Saída sul de Celadon | [Entrada](Normal/entrada-26.png) · [Placa](Normal/placa.png) | [Entrada](Hard/entrada-26.png) · [Placa](Hard/placa.png) |
| Rota 26 no Atlas | [1×](Normal/canal-atlas-1x.png) · [2×](Normal/canal-atlas-2x.png) | [1×](Hard/canal-atlas-1x.png) · [2×](Hard/canal-atlas-2x.png) |
| Rota 38 perto de Petalburg | [Divisa interna](Normal/mesma-rota-38.png) · [1×](Normal/petalburg-atlas-1x.png) · [2×](Normal/petalburg-atlas-2x.png) | [Divisa interna](Hard/mesma-rota-38.png) · [1×](Hard/petalburg-atlas-1x.png) · [2×](Hard/petalburg-atlas-2x.png) |
| Rota 56 ao sul de Three Isle Port | [Entrada](Normal/entrada-56.png) · [1×](Normal/three-atlas-1x.png) · [2×](Normal/three-atlas-2x.png) | [Entrada](Hard/entrada-56.png) · [1×](Hard/three-atlas-1x.png) · [2×](Hard/three-atlas-2x.png) |
| Registros de navegação | [Normal](Normal/visita.json) | [Hard](Hard/visita.json) |

[visita.py](visita.py) usa uma sessão temporária com posição inicial preparada, texto rápido e repelente. Cada travessia usa comandos de direção. O teste verifica a janela ao entrar nas Rotas 26 e 56 e a ausência de um segundo aviso na divisa entre 93.93 e 94.16, dentro da Rota 38. Também lê o texto selecionado no Atlas nos dois níveis de zoom.

A [conferência dos dados](../../../tools/hoenn/test_gen1_4_rotas_surf.py) cobre as 71 rotas nas duas edições. Ela verifica continuidade, mergulhos, nomes do Atlas, falas, avisos e reversão dos patches. Os três trechos da tabela acima foram percorridos no emulador.

## Guia por número

| Rota | Trecho |
|---:|---|
| 26 | Canal de Celadon a Vermilion |
| 27 | Lavender · Praia Lunar |
| 28 | Lavender · One Island |
| 29 | Lavender · sul |
| 30 | Farol |
| 31 | Litoral das Rotas 13 e 14 |
| 32 | Fuchsia · enseada |
| 33 | Sul de Kanto |
| 34 | Fuchsia · Cinnabar |
| 35 | Canal de Cinnabar |
| 36 | Cinnabar · Rio Oeste |
| 37 | Rustboro |
| 38 | Petalburg · ligação com a Rota 105 |
| 39 | Dewford · oeste |
| 40 | Dewford · Slateport |
| 41 | Slateport · leste |
| 42 | Canal sul de Sootopolis |
| 43 | Enseada de Sootopolis |
| 44 | Canal oriental de Kanto |
| 45 | Estreito norte de Hoenn |
| 46 | Rota 124 · oeste |
| 47 | Estreito de Sevii |
| 48 | Travessia de Kanto |
| 49 | Costa de Treasure Beach |
| 50 | Mar norte de Sevii |
| 51 | One Island · Two Island |
| 52 | One Island · sul |
| 53 | Two Island · sul |
| 54 | Mar de Brisa |
| 55 | Three Island · oeste |
| 56 | Three Island · sul, acesso a Titan Cave |
| 57 | Four Island · norte |
| 58 | Four Island · oeste |
| 59 | Four Island · leste |
| 60 | Five Island · norte |
| 61 | Canal Four · Five |
| 62 | Travessia leste |
| 63 | Recife de Horizonte |
| 64 | Estreito de Navel |
| 65 | Canal de Five |
| 66 | Four Island · sul |
| 67 | Estreito de Birth |
| 68 | Five Island · sul |
| 69 | Braço leste de Birth |
| 70 | Navel · oeste |
| 71 | Recife de Alvorada |
| 72 | Navel · sul |
| 73 | Maré |
| 74 | Costa de Six |
| 75 | Costa de Seven |
| 76 | Costa de Tanoby |
| 77 | Canal de Tanoby |
| 78 | Canal de Birth |
| 79 | Sudoeste de Sevii |
| 80 | Sevii · oeste |
| 81 | Sevii · centro |
| 82 | Recife de Seven |
| 83 | Canal Six · Seven |
| 84 | Canal de Hoenn |
| 85 | Mar de Mossdeep · leste |
| 86 | Canal norte de Mossdeep |
| 87 | Mossdeep · mar aberto |
| 88 | Mossdeep · oeste |
| 89 | Sootopolis · leste |
| 90 | Canal de Pacifidlog |
| 91 | Artisan |
| 92 | Centro de Hoenn |
| 93 | Espuma |
| 94 | Ever Grande · norte |
| 95 | Ever Grande · sul |
| 96 | Ocaso |

## Reprodução

[Montagem e hashes](../../../mods/hoenn/gen1-4-rotas-surf/README.md) · [Mapas por número](../../../mods/hoenn/gen1-4-rotas-surf/rotas.tsv)

Para repetir o percurso na raiz do repositório com as duas ROMs desta entrega e libmgba, execute os comandos abaixo.

```sh
h=Aqui/ia5-camaras-e-treino/rotas-surf
tmp=$(mktemp -d)
cc -O2 -fPIC -shared "$h/../golpes/estado.c" -o "$tmp/estado.so" -lmgba
python3 "$h/visita.py" "$tmp/estado.so" "$tmp"
```
