# IA 1 · Personagens, bolsa e Good Rod

[Resultados do mGBA](aberturas.zip) · [Montagem e patches](../../../../mods/hoenn/gen1-4-abertura/README.md) · [Aviso](../../../../AVISO-INICIO-E-RIVAL.txt)

| Resposta ao professor | Primeira opção | Segunda opção |
| --- | --- | --- |
| BOY | Red | Brendan |
| GIRL | Leaf | May |

A escolha do nome permanece antes da lista do caminhão. O personagem independe da região de partida. A bolsa de Oak em casa é idêntica à de Birch. Depois de escolher o inicial e se despedir do professor, o pai entrega a Good Rod automaticamente. Em Pallet e Littleroot, o pai envia a vara ao laboratório. Se já tiver um save sem a vara depois dessa cena, fale com o pai na mesma edição.

## Ensaios no mGBA

Na Normal e na Hard, testei cada um dos quatro personagens em Viridian, One Island e Oldale. As 24 partidas começaram com bateria vazia e texto FAST, em avanço rápido. Os comandos vieram do [percurso histórico](../../../ia6-kanto/quatro-aberturas/README.md), adaptado para escolher o personagem pela resposta e pela linha. A seleção de Red em Viridian inclui mudar o cursor para Brendan e voltar antes de confirmar.

Em todas as partidas, conferi os dois nomes da lista e a ausência da vara no caminhão. A mochila tinha uma Good Rod quando o professor saiu, depois de voltar ao pai e no Continue após fechar o emulador. O nome e o personagem persistiram. O teste automático relê as quantidades nas 24 baterias gravadas pelo menu.

Para os laboratórios, usei cópias da bateria de Viridian, preparei a posição e iniciei o script no ponto da entrega. Em cada edição e laboratório, executei uma vez sem vara e outra com uma unidade. Os oito ensaios terminaram com uma unidade e a etapa seguinte liberada. Esses ensaios isolam os dois eventos. As partidas completas até o SAVE cobrem as três cidades da tabela de testes abaixo.

| Origem | Casa | Personagens por edição |
| --- | --- | --- |
| Kanto | Viridian | 4 |
| Sevii | One Island | 4 |
| Hoenn | Oldale | 4 |

Para repetir na raiz, use a biblioteca de testes do mGBA com o caminho em `LIB`. Os controles da gravação Normal são usados nas duas dificuldades.

```bash
set -e
q=Aqui/alerta-visual-234/ia1/abertura
out=$(mktemp -d)
for ed in Normal Hard; do
    for casa in 2 10 18; do
        for heroi in 1 2 3 4; do
            python3 "$q/jogar.py" "$LIB" Aqui/ia6-kanto/quatro-aberturas/Normal.zip roms "$out" "$ed" "$casa" "$heroi"
        done
    done
    python3 "$q/laboratorios.py" "$LIB" roms "$out" "$ed"
done
```
