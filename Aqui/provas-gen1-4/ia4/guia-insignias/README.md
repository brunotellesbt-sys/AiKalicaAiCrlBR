# Como localizar as insígnias que faltam

Abra o cartão em **Start → seu nome**. Use **R** ou **Select** para avançar entre Hoenn, Kanto e Extras e **L** para voltar. Pressione **→** para consultar o primeiro quadro ou **←** para começar pelo último. Você pode dar a volta nos dois sentidos.

**FALTA** indica uma insígnia pendente. **OK** indica uma insígnia conquistada. O número é a posição do quadro na página. Você continua livre para escolher o próximo ginásio.

| Edição | Dica ao entrar | Hoenn · 4 | Kanto · 8 | Extras · 2 |
| --- | --- | --- | --- | --- |
| [Normal](Normal/registro.json) | ![Dica](Normal/entrada.png) | ![Flannery](Normal/parcial-1.png) | ![Blue](Normal/parcial-2.png) | ![Whitney](Normal/parcial-3.png) |
| [Hard](Hard/registro.json) | ![Dica](Hard/entrada.png) | ![Flannery](Hard/parcial-1.png) | ![Blue](Hard/parcial-2.png) | ![Whitney](Hard/parcial-3.png) |

## Depois de SAVE e Continue

| Partida | Hoenn | Kanto | Extras | Verso com A |
| --- | --- | --- | --- | --- |
| [Normal](Normal/retorno.sav) | ![Hoenn](Normal/continue-1.png) | ![Kanto](Normal/continue-2.png) | ![Extras](Normal/continue-3.png) | ![Verso](Normal/verso.png) |
| [Hard](Hard/retorno.sav) | ![Hoenn](Hard/continue-1.png) | ![Kanto](Hard/continue-2.png) | ![Extras](Hard/continue-3.png) | ![Verso](Hard/verso.png) |

As baterias são cópias de teste com 24 insígnias. Guarde sua partida pessoal separada. O cenário parcial das capturas e o cartão vazio foram simulados apenas na memória do emulador. O verso foi capturado durante o cenário parcial.

## Conferência no mGBA

O [roteiro](conferir.py) carrega as [baterias do #266](../paginas-estojo/canal) em 96.8 (2,30), abre o cartão e não desloca o jogador. Cada edição passa por quatro leituras completas das três páginas. Cada leitura confere as 24 posições nos dois sentidos. A posição volta à dica quando se troca a região. O roteiro abre o verso com A e fecha com B. A posição e as insígnias permanecem iguais ao sair.

O teste compara a faixa dos nomes e a de situação separadamente, inclusive após dar a volta. O recorte em y=112–135 preserva a contagem e as oito insígnias. A linha de fundo y=111 é redesenhada pelo relógio. O teste detectou dois pixels da barra entre Tate e Liza em y=135. A versão final usa “TATE E LIZA” e mantém a consulta em y=136–143.

[Montagem e versões](../../../../mods/hoenn/gen1-4-guia-insignias/README.md) · [Teste das provas](../../../../tools/hoenn/test_gen1_4_guia_insignias.py)

Com Pillow, compilador C e libmgba-dev, execute na raiz do repositório.

```sh
tmp=$(mktemp -d)
cc -O2 -shared -fPIC tools/rom_hacks/mgba_bridge.c -lmgba -o "$tmp/bridge.so"
python3 Aqui/provas-gen1-4/ia4/guia-insignias/conferir.py "$tmp/bridge.so" "$tmp/telas"
```
