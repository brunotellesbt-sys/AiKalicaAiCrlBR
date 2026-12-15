# Pallet, Rota 115 e Water Path · Gen 1–4

O [manifesto](manifest.json) identifica os arquivos com os oito ginásios do #247, preservados no #249. A etapa recebe a Normal `661b62ff` e a Hard `fcd3dd70` e produz a Normal `1ee277ca` e a Hard `68ce77be`. Para obter as duas ROMs a partir dessa base, aplique [Normal.bps](Normal.bps) ou [Hard.bps](Hard.bps) à edição correspondente. O navegador monta esta etapa intermediária, aplica [Torre Pokémon e Four Island](../gen1-4-rival-torre/README.md) e compara o resultado com [roms/](../../../roms/README.md).

## Reproduzir

Use Python 3.11 ou superior e GNU binutils para ARM (testado com 2.40 e 2.44). Na raiz, num checkout com o commit do #249, execute em Bash.

```bash
set -eu
tmp=$(mktemp -d)
mkdir "$tmp/base"
for ed in Normal Hard; do
  name="Pokemon-Journey-Gen1-4-$ed.gba"
  git show "72baa5668efc0f188b04ceb8e85b0713f9ea87a7:roms/$name" > "$tmp/base/$name"
done
pack=mods/hoenn/gen1-4-pallet-rota115
python3 "$pack/montar.py" "$tmp/base" "$tmp/par"
for name in manifest.json Normal.bps Hard.bps; do
  cmp "$tmp/par/$name" "$pack/$name"
done
for ed in Normal Hard; do
  name="Pokemon-Journey-Gen1-4-$ed.gba"
  git show "c718491d6b6028bae4c6ba9e24861d7b8a486eff:roms/$name" | cmp "$tmp/par/$name" -
done
python3 tools/hoenn/gen1_4_downloads.py
python3 tools/hoenn/test_gen1_4_pallet_rota115.py -v
```

## O que muda na ROM

- Em 37.0, as três árvores retiradas ocupavam x=12–17 e y=27–29. As copas que continuam em 37.39 encaixam na nova fileira de Pallet. A ponte continua em `0xF305`, nível 15. Somente o atributo de desenho do metatile `0x305` passa de `0x71` a `0x20000071`. O banco também atende 37.39, onde essa peça não aparece. Permanecem os níveis de quem anda e de quem surfa, o comportamento 113 e as portas.
- Em 0.30, quatro células de pedra soltas voltam à água comum `0x1170`. Completar a parte que faltava teria ocupado células de Surf existentes.
- Em 37.56, o limite leste usa `0x112A`. A extremidade seca está no nível 3. A transição de altura fica uma coluna para dentro. As quatro posições de água continuam no nível 1. A coleta em (17,19) permanece no lugar.

## Continue e compatibilidade

A saída da rotina de fachadas em `0x4EE400` passa por [continue.s](continue.s) em `0x4F2000` e segue para a rotina anterior em `0x4E9F80`. A alteração do ponteiro em `0x4EE428` preserva a entrada de Continue em `0x151292` e os bancos de gráficos dos ginásios em `0x4F0000` e `0x4F1000` do #247. Reservar `[0x4F2000, 0x4F2400)` para este código e tabela. A montagem verifica o espaço usado, a chamada anterior, os bytes de entrada, a assinatura do código e o retorno exato do BPS.

A janela gravada tem 15 colunas e 14 linhas úteis. Cada registro compara mapa, coordenadas relativas à câmera e valor antigo. Uma partida atual não recebe a mesma substituição duas vezes. O par conserva a versão 13 e a posição do jogador. O cadastro inclui as três linhas de Pallet vistas da Rota 21 Norte.

Em Water Path, o jogo já restaurou os objetos quando inicializa a grade. Nesse momento a rotina compara a altura da célula central com o gráfico ativo do jogador nas mesmas coordenadas. Só converte caminhada em Surf no nível 1 e Surf em caminhada nos níveis 3 ou 4. Há pares próprios para Red, Leaf, Brendan e May. A correção usa a cópia ativa em memória. A bateria de origem fica intacta até o jogador salvar pelo menu.

[Provas, comandos e limites da revisão](../../../Aqui/provas-ia2-gen1-4/alerta-234/README.md) · [Alerta permanente #234](../../../Aqui/alerta-visual-234/README.md)
