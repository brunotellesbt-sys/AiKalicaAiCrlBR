# IA 6 · Provas dos portos e do rival

> **Histórico do #317.** A [restauração de Six Island e Water Path](../../../docs/design/water-path-original/README.md) retirou a extensão do cais, o canal e a ponte descritos abaixo. O traço do Big Map permanece.

[Galeria](../../../docs/design/acabamento-portos/README.md) · [Normal](Normal.zip) · [Hard](Hard.zip) · [Montagem e hashes](../../../mods/hoenn/gen1-4-acabamento-portos/README.md)

Em cada ZIP, a raiz tem 66 capturas e campo.json. A pasta rival/ tem as quatro etapas em ordem, de 0 a 3. Cada uma inclui marco.json, resultado.json e imagens do jogo. A pasta 4 mostra quem aparece para cada protagonista em One Island. Os arquivos de bateria usados no ensaio ficam fora dos ZIPs.

## Percurso e acabamento

- O mGBA compara as paredes em Pallet, Cinnabar, Two, Four, Five, Seven, Six, Fuchsia, Cerulean, One, Three, Lavender e Celadon. O teste mede a mesma coluna da parede no par do #318 e no par novo, inclusive a base, sem alterar o contorno ao lado.
- No cais de Six Island, uma bateria do #318 em (15,28) retomou em Surf. Foram 116 passos até (4,12) na Rota 72 e 116 de volta. Uma segunda gravação no trecho ampliado foi reaberta em (15,38). Desembarque a pé em (12,28) e novo embarque em (13,28). A ponte também foi atravessada a pé nos dois sentidos.
- Na entrada de Sevault Canyon, em Seven Island, SAVE, reinício e Continue conferiram a treinadora em terra com bateria antiga e nova. O teste tenta avançar pela face da encosta e pelo fechamento do recife.
- O percurso a pé usa uma bateria de teste com o treinador 0x524 de Water Path já vencido, para evitar uma interrupção durante a medição. Essa preparação e o reposicionamento das câmeras só ocorrem no ensaio.

## Rival

As baterias de Red do #226 fornecem a equipe para os combates. Cada caso prepara insígnias e vitórias anteriores e usa a entrada do ginásio de Slateport. As visitas aos pontos de interesse são preparadas por reposicionamento. A conversa, a luta, a gravação e o Continue usam os controles do jogo.

1. Gravar um passo antes do marco, diante do atendente na ROM do #318. Abrir a bateria na nova edição e andar sobre a antiga posição. Conferir a ausência nos quatro portos.
2. Atingir o marco na bateria de ensaio e conferir uma única presença. Falar com o próprio rival, recusar, salvar, reiniciar e verificar a permanência.
3. Conferir destino e ponto de referência na porta do ginásio. Reproduzir a derrota com Infernape a 1 PS e Flare Blitz. Repetir a trava, voltar, salvar e retomar a revanche.
4. Vencer com a equipe recuperada, salvar e retomar. Verificar o registro, a ausência nos quatro pontos, a passagem livre e a entrada no ginásio.
5. Conferir ainda a máscara antiga 0x6D4A, com vitórias fora de ordem, e a identidade em One Island para Red, Leaf, Brendan e May.

Os quatro casos passaram em cada edição. A prova cobre esses encontros, a porta de Slateport e os locais editados. As demais missões do caso 16 e as viagens desde cada cidade inicial continuam com acompanhamento separado. Não houve ensaio em console físico.

## Reprodução

Use a biblioteca de testes do mGBA com a interface de campo empregada em gen1-4-sea31. Ajuste a variável LIB para a biblioteca compilada. A pasta base318 deve conter os dois downloads anteriores.

```sh
export TZ=UTC
frente=Aqui/ia6-kanto/acabamento-portos
for ed in Normal Hard
do
  python3 -B "$frente/campo.py" "$LIB" /tmp/base318 roms /tmp/campo "$ed"
  for marco in 0 1 2 3 4
  do
    python3 -B "$frente/rival.py" "$LIB" /tmp/base318 roms /tmp/marcos "$ed" "$marco"
  done
done
python3 -B -m unittest discover -s tools/hoenn -p 'test_gen1_4_acabamento_portos.py'
python3 -B -m unittest discover -s tools/hoenn -p 'test_gen1_4_*surf*.py'
PORYMAP_CTRL_S=1 python3 -B -m unittest discover -s tools/porymap -v
```
