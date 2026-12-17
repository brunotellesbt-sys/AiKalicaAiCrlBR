# Cinnabar · Uma tábua, dois níveis

**IA 3 · Caso 06 do [alerta #234](../../../alerta-visual-234/README.md) · 17/12/2026.** O Continue do par integrado no #268 preserva a diferença entre caminhar sobre o cais e nadar por baixo dele. Em (4,15), onde havia uma tábua, agora há água. Quem estava a pé reaparece em (5,15). Quem já usava Surf continua em (4,15).

| Edição | A pé em (5,15) | Surf em (5,15) | Água em (4,11) | Volta a (4,15) |
| --- | --- | --- | --- | --- |
| Normal | ![Pés na madeira](Normal-madeira-continue.png) | ![Surf sob o apoio](Normal-sob-continue.png) | ![Extremo norte](Normal-norte-continue.png) | ![Volta na água](Normal-volta-continue.png) |
| Hard | ![Pés na madeira](Hard-madeira-continue.png) | ![Surf sob o apoio](Hard-sob-continue.png) | ![Extremo norte](Hard-norte-continue.png) | ![Volta na água](Hard-volta-continue.png) |

São quadros de 240 × 160 do mGBA após SAVE, reinício do núcleo e Continue. As duas janelas redondas estão inteiras. O personagem permanece visível nos dois níveis do bloco `0xF3F8`. Nos quatro primeiros Continues com as baterias antigas, os pixels coincidem com as [referências da IA 2 após o recuo](../../../provas-ia2-gen1-4/recuo/README.md#cinnabar). Essa referência inclui a ilha inteira antes e depois, a porta e o barco. Esses percursos ficaram no arquivo anterior.

## O teste no trecho alterado

A [origem](../../../provas-ia2-gen1-4/recuo/campo.zip) contém os SAVEs `ponta-base.sav` e `surf-base.sav` de cada edição do #256. A IA 2 preparou a posição inicial e o Repel antes de chegar ao tile e salvar pelo menu. A IA 3 usou cópias intactas das quatro baterias. Depois de cada Continue, o gravador lê o estado e usa apenas comandos do controle. As seis posições percorridas pertencem às dez casas alteradas em 37.8, colunas 4 e 5 das linhas 11 a 15.

1. **A pé.** A tentativa de andar à esquerda para na ponta, antes e depois de salvar. A altura permanece 3. O botão A oferece Surf na água restaurada. Aceitar leva a (4,15) na altura 1. Salvar e reiniciar ali preserva o Surf.
2. **Em Surf.** O jogador passa por baixo da primeira tábua, salva na mesma casa em que o pedestre ficou e retorna à água na altura 1. Sobe pela lateral até (4,11), salva, reinicia e desce pela mesma coluna. Na volta, uma chamada de Scott interrompe a direção em (4,14). Depois do diálogo o controle volta e é possível descer, salvar e continuar em (4,15).

| Edição | Pergunta de Surf | Depois de aceitar e reiniciar |
| --- | --- | --- |
| Normal | ![Surf disponível](Normal-pergunta.png) | ![Embarque Normal](Normal-embarque-continue.png) |
| Hard | ![Surf disponível](Hard-pergunta.png) | ![Embarque Hard](Hard-embarque-continue.png) |

[Chamada durante a volta](Normal-pausa-13.png) · [Gravador](cais.py) · [32 capturas, 10 baterias novas e 4 registros](campo.zip) · [Testes](../../../../tools/hoenn/test_cinnabar_268.py) · [Somas](SHA256SUMS)

Cada registro associa os comandos à posição, modo, altura e aos dez blocos carregados. A ordem dos blocos é de cima para baixo em x=4, depois em x=5. O teste confere a ROM, a janela em RAM e a janela de cada SAVE. Ele verifica os dois slots com suas somas, a cópia anterior, os seis integrantes da equipe e as 24 insígnias. A única diferença na faixa de flags é o consumo de `FLAG_SCOTT_CALL_BATTLE_FRONTIER` (0x72) no último SAVE da volta em Surf. Uma nova migração do pedestre, perda de Surf, tábua antiga em (4,15) ou outra mudança nas flags faz o teste falhar.

## ROMs e publicação

Base `faecea6f`, com a [camada de páginas do cartão](../../../../mods/hoenn/gen1-4-paginas-estojo/manifest.json) aplicada sobre a câmera da foz. Esta rodada verifica a integração e corrige a seleção do pacote de publicação. Os bytes das ROMs seguem iguais.

| Gen 1–4 | SHA-256 em roms/, no site local e no download público |
| --- | --- |
| Normal | `b0607e50b04d44b31e29bc8f3eb73a290641ec4fbccad9c355dc2675702f71fc` |
| Hard | `148f29e76089c2789ff5d7c56303f29065084ebbfb9a87ae380c54f570074c2f` |

O Chromium abriu as cinco edições [localmente](local.json) e no [Pages público](pages.json). Os dois downloads Gen 1–4 e o Atlas foram comparados byte a byte. A primeira consulta ainda devolveu o par do #264. A segunda já entregava os arquivos acima. O navegador testa inicialização e identidade das edições. A prova de campo se limita à Normal e à Hard da Gen 1–4.

A [execução do #268](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/actions/runs/50040332660) terminou com dois artefatos chamados `github-pages`. A conferência externa do site é independente desse resultado. [Mudança e verificação da próxima publicação](../../../../tools/ci/README.md#publicação-do-pages-em-uma-nova-tentativa).

## Conferência a partir da raiz

```bash
p=Aqui/provas-gen1-4/ia3/cinnabar-268
(cd "$p" && sha256sum -c SHA256SUMS)
python3 -m unittest discover -s tools/hoenn -p 'test_cinnabar_268.py' -v
```

Os testes leem os registros sem visitar o mapa. Para reproduzir a coleta histórica quando o trecho voltar a ser editado, usar a mesma camada e a ponte de mGBA 0.10 em uma pasta nova. A chamada e o tempo de espera podem variar em outra execução. Guardar os resultados separadamente.

```bash
out=$(mktemp -d)
cc -O2 -shared -fPIC tools/rom_hacks/mgba_bridge.c -lmgba -o "$out/mgba.so"
python3 "$p/cais.py" "$out/mgba.so" "$out/campo"
python3 "$p/../rota114/divisas/arquivar.py" "$out/campo" "$out/campo.zip"
```
