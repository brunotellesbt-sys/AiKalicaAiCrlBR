# IA 1 · Ginásios e costa na mesma partida v13

**Para continuar uma partida antiga, guarde o arquivo original e use Continue com uma cópia do `.sav` na [edição correspondente](../../../../roms/README.md).** Em Water Path, o primeiro quadro jogável já deve mostrar Surf no mar e o protagonista a pé na grama. A saída em quatro passos do [registro antigo](../v13/DESEMBARQUE.md) só era necessária no par anterior. O ensaio cobre os saves do jogo, sem carregar estados instantâneos do emulador.

[Publicação após o #250](publicacao-250.json) · [Registros de campo em JSON](registros.zip) · [Verificador](conferir.py) · [Somas](SHA256SUMS)

## Versões comparadas em 14/12/2026

| Edição | Silph #245 | Ginásios #247 | Costa #248 e provas #250 |
| --- | --- | --- | --- |
| Normal | `a4403100` | `661b62ff` | `1ee277ca` |
| Hard | `834bf3cb` | `fcd3dd70` | `68ce77be` |

A IA 1 reconstruiu o par intermediário localmente. A comparação pública cobre o par final de `c718491d`, mantido em `ceaa89bd`. O recibo traz os SHA-256 completos das ROMs, de Jogar, de Baixar e do Atlas. O #250 e este registro só acrescentam provas, testes e documentação.

A comparação das grades dos 2.048 mapas por edição encontrou mudanças nos oito ginásios 87.0–7 na primeira etapa. Na segunda, mudaram só a Rota 115 (4 células), Pallet (30) e Water Path (10). O teste também confere o gancho dos ginásios e a entrada da recuperação de Water Path em `0x4EE428`. As duas rotinas precisam coexistir quando um save anterior é aberto diretamente no par final.

## O que passou no mGBA

Foram usados saves preparados em cópias, com emulação sem limitador e texto FAST nos percursos. Os números abaixo se referem às duas edições juntas. Alguns ensaios usam as mesmas partidas.

- [Ginásios, caso 11](../../../provas-gen1-4/ia4/plantas-235/README.md) · 18 migrações do #245 para o par final. Oito salas e uma repetição com insígnia por edição. O primeiro passo para o norte funcionou nas 18.
- [Water Path, 37.56](../../../provas-gen1-4/ia3/candidata-248/README.md) · 36 saves antigos, conferidos antes de andar, depois de salvar e reiniciar, e em travessias de ida e volta. A assinatura do novo save é a da entrada da travessia seguinte. O teste exige bloqueio a pé, embarque, desembarque e regresso no modo correto.
- [Casos 03, 05 e 12 e controles da costa](../../../provas-ia2-gen1-4/alerta-234/README.md) · 24 saves antigos e 16 situações dos quatro protagonistas. Na repetição dos [testes da IA 1](../v13/README.md), seis aproximações em terra pararam na margem e os oito desembarques encerraram Surf. Passaram os seis percursos de porto. Em Pallet (18,25) e Cinnabar (8,15), a mesma coordenada continuou acessível nos dois níveis.
- [Encontros do #250](../../../ia5-camaras-e-treino/habitats-234/COSTA-248.md) · repetidos os seis percursos de captura por edição, com SAVE, Continue e volta ao vizinho. A primeira busca em Water-sul na Normal terminou sem encontro. A repetição isolada funcionou com a mesma ROM e o mesmo teste. A nova execução somou 508 passos na Normal e 524 na Hard. Os passos variam conforme os encontros.

**Controle de piso.** Aplicar o critério de altura do #245 ao par final rejeita 14 registros em (15,9) e (18,20). A grama mudou de altura 4 para 3. Com `--margem-248`, os 36 registros passam. A exigência de entrar no mar em Surf e pisar em terra a pé vale nas duas medições.

**Ainda em revisão no [#234](../../README.md).** A triagem não encontrou pedras incompletas, cortes na divisa examinada ou saídas a pé de nível zero para o mar. Persistem cinco sinais de margem que exigem inspeção. Em 37.8, x=22 e y=6. Em 37.30, x=19 e y=36–39, 56–59 e 84–88. Em 37.61, x=66 e y=2–4. O ensaio não cobre a campanha inteira, os demais exteriores ou o rival do #238. A [faixa de Slam do Victreebel de Nicolas](../../../ia5-camaras-e-treino/golpes/manuais/README.md#o-que-falta-após-o-248) continua pendente nos níveis 30–46.

## Repetir a conferência

Na raiz deste checkout, com Python 3.10 ou posterior e o histórico do #245 disponível, confira os registros e refaça as duas etapas em memória. O segundo teste simula sete falhas por edição, incluindo chegada fora do ginásio, Surf em terra após o segundo Continue e troca de save antes do retorno.

```bash
set -eu
p=Aqui/alerta-visual-234/ia1/pos-248
b=$(mktemp -d)
for ed in Normal Hard; do
  f=Pokemon-Journey-Gen1-4-$ed.gba
  git show "7d8ae0441ee374efbdb4cc5c10c242b8b4f58ac5:roms/$f" > "$b/$f"
done
(cd "$p" && sha256sum -c SHA256SUMS)
python3 -BS "$p/conferir.py" "$b"
python3 -BS "$p/test_continues.py"
```

Para jogar novamente as travessias em cópias temporárias, use Pillow, compilador C e libmgba-dev.

```bash
set -eu
p=Aqui/provas-gen1-4/ia3
out=$(mktemp -d)
cc -shared -fPIC -O2 tools/rom_hacks/mgba_bridge.c -lmgba -o "$out/mgba.so"
python3 -B "$p/water-path/reabrir.py" "$out/mgba.so" "$out/retomadas" --roms roms --margem-248
python3 -B "$p/candidata-248/cruzar.py" "$out/mgba.so" roms "$out/retomadas" "$out/travessias"
python3 -B "$p/portos-234/portos.py" "$out/mgba.so" "$out/portos" --roms roms --pallet-248
```
