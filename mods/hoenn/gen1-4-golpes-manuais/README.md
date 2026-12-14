# Gen 1–4 · Golpes dos treinadores da campanha

Os [downloads completos](../../../roms/README.md) incluem os rivais do #226, o Harden do #228, as curvas do #232 e esta alteração. Para jogar, guarde uma cópia do save e carregue pelo menu Continue antes da luta. A equipe é gerada no início do confronto.

| BPS sobre o [#232](../gen1-4-curvas-praia/manifest.json) | Início do SHA-256 de entrada | SHA-256 de saída |
| --- | --- | --- |
| [Normal](Normal.bps) | `fe1a2fa3` | `9b53fa7869d336122e574a641262db0b3d6614884aaf6310578f6a37db48b768` |
| [Hard](Hard.bps) | `0d06695c` | `968917b6dadd417135b7852ec09c394e277ccf9d22815050f1bee765588b8226` |

## Como o jogo escolhe os golpes

[manuais.c](manuais.c) trabalha na cópia temporária do treinador, depois do sorteio do nível. O código testa se o golpe passaria em `JourneyBossMoveLegal` no nível 100 e falha agora. Só nessa situação procura um substituto no repertório por nível. Golpes ensináveis por outros métodos e exceções ausentes da lista local até o nível 100 ficam como estavam.

A prioridade é a mesma categoria. Se faltar um ataque físico ou especial, o jogo prefere um ataque da outra categoria a um golpe de status. Em empate vence a última opção disponível na tabela compilada. O jogo reserva os golpes mantidos, evita repetição e elimina lacunas. Se faltarem alternativas, a lista fica mais curta.

O Wailmer de Lucas é um caso especial. Se ainda não aprendeu Astonish e precisa substituir Water Gun, o motor verifica a compatibilidade com Whirlpool por máquina. Isso mantém um ataque disponível mesmo quando o repertório natural se resume a Splash e Growl.

O filtro ignora Smeargle, nível 100, equipes competitivas, registros fora do banco da campanha e o intervalo do PWT. O ponteiro em `0x080873dc` leva ao código Thumb de 516 bytes em `0x084e7400`, dentro da reserva de 1 KiB após os rivais. O retorno pelo endereço `0x084e7001` preserva o seletor do #226. O instalador também confere os três conjuntos fixos de Dianne e Owen antes da troca. [Motivos, limites e testes](../../../Aqui/ia5-camaras-e-treino/golpes/manuais/README.md)

A [etapa seguinte](../gen1-4-npc-117/README.md) exige o resultado histórico desta página. As comparações abaixo usam o #230 antes da correção do gráfico.

## Montagem independente

Na raiz do repositório com o histórico do #232, Python 3.11 ou posterior, GNU Arm Embedded GCC 14.2.1 (20241119) e arm-none-eabi-objcopy. A montagem do player usa o [manifesto](manifest.json) e os BPS, sem depender do compilador. Para recompilar e comparar em Bash, use uma pasta temporária.

```bash
set -eu
m=mods/hoenn/gen1-4-golpes-manuais
d=$(mktemp -d)
base232=$d/entrada
mkdir "$base232"
for ed in Normal Hard
do
    nome=Pokemon-Journey-Gen1-4-$ed.gba
    git show "4aca5b6637331ff7e07ef29be1fd74815b31f6ef:roms/$nome" > "$base232/$nome"
done
python3 -S "$m/montar.py" "$base232" "$d/resultado"
cmp "$m/manifest.json" "$d/resultado/manifest.json"
for ed in Normal Hard
do
    nome=Pokemon-Journey-Gen1-4-$ed.gba
    git show "be0aa393fb14dea6fbededd3822d65de3f6f2b91:roms/$nome" | cmp - "$d/resultado/$nome"
    cmp "$m/$ed.bps" "$d/resultado/$ed.bps"
done
python3 tools/hoenn/gen1_4_downloads.py
```

Para os ensaios históricos da IA 1 e da IA 2, extraia também o par anterior em outra pasta. Os BPS desta página usam somente `base232`.

```bash
base228=$(mktemp -d)
for ed in Normal Hard
do
    nome=Pokemon-Journey-Gen1-4-$ed.gba
    git show "6b8a9bc9878c44f1fc2a6c24ec7fcec2b3330593:roms/$nome" > "$base228/$nome"
done
```

[Montagem acumulada do player](../../../tools/hoenn/verify_gen1_4_atlas_campaign.py) · [Jogar e Baixar em navegador local](../versions-validation/browser-gen1-4-atlas-campaign/browser-versions.json) · [Entrega de cada PR](../../../roms/README.md#entrega-de-cada-pr)
