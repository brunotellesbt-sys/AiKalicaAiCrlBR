# IA 6 · Onde o rival aparece na Torre e em Four Island

[Montagem e hashes](../../../mods/hoenn/gen1-4-rival-torre/README.md) · [Normal.zip](Normal.zip) · [Hard.zip](Hard.zip) · [Testes automáticos](../../../tools/hoenn/test_gen1_4_rival_torre.py)

**Caso 16 do alerta #234, parte do #238.** A Torre agora traz o rival quando o jogador pisa em um dos dois pontos de duelo. Em Four Island, a conversa de chegada pelo PokéNav preserva o texto original e acontece uma vez. A área da praia fica livre. A chamada da balsa do #243 e a restrição da Silph do #245 continuam em vigor.

## Antes e depois na mesma bateria

| Trecho | Antes no #248 | Continue atualizado | Cena na nova versão |
| --- | --- | --- | --- |
| Torre, Normal | ![Rival parado](Normal/torre-leste-antes.png) | ![Casa livre](Normal/torre-leste-atualizado.png) | ![Desafio a leste](Normal/torre-leste-encontro.png) |
| Torre, Hard | ![Rival parado](Hard/torre-leste-antes.png) | ![Casa livre](Hard/torre-leste-atualizado.png) | ![Desafio a leste](Hard/torre-leste-encontro.png) |
| Four Island, Normal | ![Cópia na praia](Normal/legado-surf-praia.png) | ![Praia liberada](Normal/legado-surf-atualizado.png) | ![Chamada em Surf](Normal/atual-surf-fala.png) |
| Four Island, Hard | ![Cópia na praia](Hard/legado-surf-praia.png) | ![Praia liberada](Hard/legado-surf-atualizado.png) | ![Chamada em Surf](Hard/atual-surf-fala.png) |

| Edição | Mapas inteiros | Segunda aproximação | Primeiro perfil |
| --- | --- | --- | --- |
| Normal | [Torre](Normal/torre-sul-mapa-35-89.png) · [Ilha](Normal/atual-casa-mapa-37-15.png) | [Sul](Normal/torre-sul-encontro.png) | [Leaf em Kanto](Normal/perfis-02-2-nativas-nome-ilha.png) |
| Hard | [Torre](Hard/torre-sul-mapa-35-89.png) · [Ilha](Hard/atual-casa-mapa-37-15.png) | [Sul](Hard/torre-sul-encontro.png) | [Leaf em Kanto](Hard/perfis-02-2-nativas-nome-ilha.png) |

## Como conferir no jogo

1. Entre na Torre Pokémon em Lavender e suba ao segundo andar (35.89). No #248 o rival já estava em (16,5). Salve ao lado, reinicie com o par atualizado e use Continue. A posição está livre. Aproxime-se pelo leste (17,5) ou pelo sul (16,6) com a luta pendente. Confira um único rival. Perder permite voltar e lutar de novo. Após vencer, salve, reinicie, desça a escada, saia para Lavender e retorne. A luta não deve se repetir.
2. Com uma cópia do save anterior à primeira visita, chegue a Four Island (37.15) pelo cais (4,34), pela casa (24,15) ou por Surf a oeste (0,35). No #248, depois da fala fora de quadro, sair e voltar à praia expunha o ator em (8,25). Na nova versão a conversa tem o símbolo de telefone. Faça SAVE, reinicie, use Continue e volte pelo mesmo caminho. Em Surf confira a prancha ao cruzar a divisa nos dois sentidos. Caminhe de (7,25) para (8,25). A passagem deve estar livre, inclusive após atualizar o save antigo.
3. Sem insígnias, recuse o duelo na balsa e confira o mesmo progresso nos outros locais. A chamada da ilha é uma conversa de chegada independente das vitórias da balsa.

## O que foi medido

- **Em cada edição** foram oito percursos com uma partida de 20 insígnias. Quatro partiram de baterias gravadas no #248, com o ator antigo visível. Os outros quatro partiram da versão nova. Os dois acessos da Torre chegaram ao treinador 1185 nessa partida. O acesso sul incluiu derrota, cura e nova tentativa. As três chegadas à ilha preservaram o destino. A fala inicial ocorreu uma vez.
- **Nas duas edições juntas** foram 16 perfis de zero insígnias, começando com Leaf em Kanto e cobrindo Red, Leaf, Brendan e May com as duas origens. Foram 80 visitas aos portos, de Lavender a Vermilion, One Island e Slateport, com retorno a Lavender. Após recusa e Continue, houve 176 inspeções em 11 locais por perfil. Rustboro, Lavaridge, Rota 119, Cerulean, Torre, Rota 22, Silph, Pallet, rotas 107 e 19 e Four Island ficaram sem o ator ocioso investigado. A Silph fechada devolveu o jogador ao saguão.
- **Regressão** de nove fases de Saffron e 12 aproximações por edição. Em Water Path passaram 36 retomadas, 24 ensaios com saves anteriores e 16 combinações adicionais de personagem, edição e locomoção. Os arquivos de água incluem o resumo conjunto das duas edições. Conte cada bateria uma vez.
- **Método e limite.** mGBA acelerado por execução direta de quadros, texto FAST, posições assistidas entre trechos e equipe preparada para a derrota. Os comandos de movimento, transições, SAVE, reinício, Continue e batalhas foram executados no emulador. As inspeções em mapas avançados com zero insígnias são testes de visibilidade. Não comprovam que o jogador alcança esses locais nessa fase. O #238 segue aberto para cruzar as demais fases das missões com os reencontros após 19, 20 e 21 insígnias, inclusive os bloqueios de ginásio. Falta uma travessia integral sem assistência.

## Repetir o ensaio

Parta da raiz do repositório com Python 3, compilador C, libmgba e os arquivos de prova da campanha. Prepare `/tmp/par248` conforme a [montagem](../../../mods/hoenn/gen1-4-rival-torre/README.md) e use diretórios de trabalho novos. O último comando recria a galeria e os dois ZIPs com JSON e PNG. Ele deixa de fora as baterias e as ROMs.

```sh
set -eu
P=Aqui/ia6-kanto/torre-four
Q=Aqui/ia6-kanto/chamada-portos
B=/tmp/ponte238.so
mkdir -p /tmp/par245
cc -shared -fPIC -O2 Aqui/provas-ia2-gen1-4/rodada-144/bridge_campo.c -lmgba -o "$B"
for ed in Normal Hard
do
  f=Pokemon-Journey-Gen1-4-$ed.gba
  git show 7d8ae0441ee374efbdb4cc5c10c242b8b4f58ac5:roms/"$f" > /tmp/par245/"$f"
  python3 -B "$P/campo_rival.py" "$B" /tmp/par248 roms /tmp/qa238 "$ed"
  python3 -B "$Q/visitas.py" "$B" roms /tmp/perf238 --edition "$ed"
  python3 -B "$P/perfis.py" "$B" roms /tmp/perf238 "$ed"
  python3 -B Aqui/alerta-visual-234/ia1/pos-240/saffron.py "$ed" "$B" /tmp/silph238 --candidata "roms/$f"
  python3 -B "$Q/entrada.py" "$B" roms /tmp/door238 "$ed"
  python3 -B Aqui/provas-ia2-gen1-4/alerta-234/legado.py "$B" /tmp/par245 roms /tmp/waterold238 "$ed"
done
python3 -B "$Q/ocupacao.py" /tmp/door238
python3 -B Aqui/provas-gen1-4/ia3/water-path/reabrir.py "$B" /tmp/water238 --roms roms --margem-248
python3 -B "$P/arquivar.py" /tmp/qa238 /tmp/perf238 /tmp/silph238 /tmp/door238 /tmp/water238 /tmp/waterold238
python3 -B -m unittest discover -s tools/hoenn -p 'test_gen1_4_rival_torre.py'
```

### Regressão costeira após o #250

O [recibo](costa.json) registra seis capturas com retorno por edição, 552 passos na Normal e 434 na Hard. O teste conferiu 11 fichas AREA e 1.152 sorteios por edição. Na primeira tentativa da Normal, a automação excedeu o limite durante a dupla em (13,7) na Rota 115. A repetição isolada de `115-terra` venceu a dupla e concluiu o percurso com os mesmos comandos. A causa da primeira interrupção ficou indeterminada.

Execute a [rotina do #250](../../ia5-camaras-e-treino/habitats-234/COSTA-248.md#repetir-no-mgba) com as ROMs desta etapa. Depois de `divisas_248.py`, use `python3 -BS Aqui/ia6-kanto/torre-four/conferir_costa_ia6.py "$out/provas"` no lugar do empacotamento histórico. Ele usa o manifesto desta etapa no verificador da IA 5, valida as baterias e executa os controles negativos antes de gerar o recibo. Os trechos originais ficam vinculados ao #248. Espécies, duração e duelos podem variar.
