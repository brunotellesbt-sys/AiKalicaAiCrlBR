# Circuit Town · Um marcador no Atlas

Depois do #346, a vila e o cais compartilham apenas o quadrado azul de Circuit Town em (83,6). No local do antigo símbolo branco de Cerulean Port, o mapa volta a exibir o final da Rota 25 e a costa de antes da camada `gen1-4-atlas-oeste`. O recorte de (86,5) a (88,7) vem de `gen1-4-porto-celadon`, com o contorno próprio de cada escala. O destino de Fly, a balsa e os mapas jogáveis continuam como estavam.

[Comparação](../../../docs/design/circuit-marcador/README.md) · [Atlas completo da Gen 1–4](atlas.png)

Para remontar, coloque as ROMs Gen 1–4, SHA256SUMS e Journey-Gen1-4.zip de `6953cc97` na pasta de entrada. Execute na raiz do projeto com um diretório de saída novo.

```sh
python3 mods/hoenn/gen1-4-circuit-marcador/montar.py /caminho/base346 /caminho/saida
```
