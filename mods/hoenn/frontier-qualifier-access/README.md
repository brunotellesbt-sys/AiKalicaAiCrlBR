# Primeira viagem à qualificatória da Battle Frontier

No porto mundial, **Hoenn → Battle Frontier** oferece a viagem da qualificatória a quem tem pelo menos 18 insígnias e ainda precisa vencê-la. O embarque usa a cena da rede mundial e o desembarque já configurado na Frontier. Depois da vitória, aplicam-se os requisitos do serviço regular, com o título de Hoenn, o S.S. Ticket e a primeira visita pelo S.S. Tidal.

Os BPS são candidatos para as duas Gen 1–4 do player na camada `pwt-arena-positions`. Aplique o BPS da edição ao GBA com o SHA-256 de origem no manifesto. [Hashes e patches](builds.json) · [Conferência dos arquivos](SHA256SUMS)

## Prova no mGBA 0.10.5

Preparei cópias dos saves de campanha para chegar ao porto de Dewford. Nos controles de 17 e 18, removi três e duas insígnias extras da bateria de 20. O transporte e o caminho na ilha foram feitos pelos controles.

| Caso | Normal e Hard |
| --- | --- |
| 17 com qualificatória pendente | Permanece no porto. [Normal](provas/normal-fin17-access.png) · [Hard](provas/hard-fin17-access.png) |
| 18 com qualificatória pendente | O capitão chama para embarcar. A cena do barco termina em `(20,71)` na Frontier. Subi pelo cais e falei com Luffy em `(20,67)`. A reunião ocorreu na praça. [Embarque](provas/hard-fin18-access.png) · [Reunião](provas/normal-fin18-qualifier-contact.png) |
| 20 com qualificatória pendente | A viagem chega à Frontier. [Normal](provas/normal-fin20-arrival.png) · [Hard](provas/hard-fin20-arrival.png) |
| 20 com qualificatória vencida e antes da Liga | O porto pede o título e o S.S. Ticket. [Normal](provas/normal-fin20-postqual-guard.png) · [Hard](provas/hard-fin20-postqual-guard.png) |

O barco de volta desembarcou em Vermilion `(23,33)`. SAVE e Continue em outro núcleo voltaram ao cais da Frontier em `(20,71)`, com 18 insígnias e os oito encontros registrados. [Retorno](provas/hard-fin18-returned.png) · [Save Normal](provas/normal-frontier-18-continue.sav) · [Save Hard](provas/hard-frontier-18-continue.sav)

## Reprodução

```sh
python tools/hoenn/prepare_frontier_qualifier_access.py \
  --base-dir /caminho/para/as-duas-roms-do-player \
  --output /caminho/para/os-patches \
  --rom-dir /caminho/para/as-copias-gba
```

O gerador confere o SHA-256, o script de embarque, a rotina da qualificatória e o preenchimento livre da ROM. A mudança binária consiste em um salto no script da rede mundial e uma nova ramificação no preenchimento final. O gerador verifica a reaplicação integral de cada BPS.

Na integração de fonte, o ponto é `LavenderNetwork_Destination15`. Depois da checagem de porto atual, chame `JourneyQualifierAvailable`. Quando `VAR_RESULT` for verdadeiro, mostre “The QUALIFIER is ready.” e prossiga pelos parâmetros já existentes de `DoSeagallopFerryScene`. Nos demais casos, execute o bloco do S.S. Ticket, título de Hoenn e Scott.
