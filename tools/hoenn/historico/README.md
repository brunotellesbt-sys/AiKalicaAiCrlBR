# Verificações históricas de Hoenn

A suíte normal continua com o comando `python3 -m unittest discover -s tools/hoenn -v`. Ela verifica as ROMs, os saves, os mapas e as evidências disponíveis no repositório. Os testes que exigem cópias locais de revisões antigas ficam separados por revisão nesta pasta.

| Revisão | Fonte local na raiz do projeto | Métodos | O que verificam |
|---|---|---:|---|
| 165 | `.local/generated-world-audit-src` | 7 | Habitats e encontros aquáticos |
| 170 | `.local/coast-scenery-review-src` | 19 | Câmeras da costa e passagem ao sul de One Island |
| 171 | `.local/generated-area-review-src` | 32 | Layouts vizinhos, gerador de mapas, mergulho, recifes, projeção no Atlas e ligações marítimas |

Na base do #308, a ausência dessas fontes produzia 49 registros de `skipped`. O `unittest` contava 45 métodos individuais e quatro classes que paravam no `setUpClass`. As quatro classes contêm 13 métodos. Por isso os 49 registros representam 58 métodos ao todo.

Para reproduzir uma comparação antiga, use a cópia original da revisão correspondente e execute o comando na raiz do repositório. Troque `171` por `165` ou `170` para consultar outra revisão.

```bash
PYTHONPATH=tools/hoenn python3 -m unittest discover -s tools/hoenn/historico -p 'rev171_*.py' -v
```

Algumas comparações compilam código C ou C++ e exigem os compiladores locais. Confira o total da revisão e os eventuais registros de `skipped` antes de usar uma execução como evidência.
