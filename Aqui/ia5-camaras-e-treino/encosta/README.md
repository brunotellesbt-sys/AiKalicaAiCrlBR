# IA 5 · Two Island e Coast 33

No porto, os três patamares da montanha agora fazem a curva até a água além do limite de Surf. O barco e a fileira de pedrinhas ficam na mesma posição.

| Trecho no mGBA | Normal | Hard |
|---|---|---|
| Ao lado do barco | [Antes](Normal/antes.png) · [Depois](Normal/porto.png) | [Antes](Hard/antes.png) · [Depois](Hard/porto.png) |
| Divisa nos dois sentidos | [Coast 33](Normal/coast33.png) · [Two Island](Normal/divisa.png) | [Coast 33](Hard/coast33.png) · [Two Island](Hard/divisa.png) |
| Retorno após Continue | [Volta](Normal/volta.png) · [Percurso](Normal/trajeto.json) | [Volta](Hard/volta.png) · [Percurso](Hard/trajeto.json) |
| Limites da ilha | [Noroeste](Normal/noroeste.png) · [Cape Brink](Normal/cape-brink.png) · [Leste](Normal/leste.png) | [Noroeste](Hard/noroeste.png) · [Cape Brink](Hard/cape-brink.png) · [Leste](Hard/leste.png) |

[visita.py](visita.py) usa uma cópia descartável, posicionamento inicial, texto rápido e repelente. Em cada edição, os comandos levam o jogador da Coast 33 em (6,4) até Two Island em (15,19) em 23 passos. Depois de salvar, reiniciar e usar Continue no porto, o jogador volta pelos mesmos 23 passos em Surf. As três vistas adicionais dos limites usam posicionamento direto.

[Coordenadas do Porymap e montagem](../../../mods/hoenn/gen1-4-encosta/README.md)

Para repetir na raiz do projeto com libmgba, execute os comandos abaixo.

```sh
python3 -m unittest discover -s tools/hoenn -p 'test_gen1_4_encosta.py'
h=Aqui/ia5-camaras-e-treino/encosta
tmp=$(mktemp -d)
cc -O2 -fPIC -shared "$h/../golpes/estado.c" -o "$tmp/estado.so" -lmgba
python3 "$h/visita.py" "$tmp/estado.so" "$tmp"
```
