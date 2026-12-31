# Apoio à IA A · Mergulho, Torre Miragem e Surf

[Resultado por rota e capturas](../../docs/design/apoio-a-fechamento-376/README.md) · [Normal](Normal.zip) · [Hard](Hard.zip) · [Ensaio no mGBA](campo.py) · [Verificador sem emulador](../../tools/hoenn/test_gen1_4_fechamento_376.py)

Base `ee8fda6` após o #384. Estes arquivos completam os sete pares verticais do [inventário de divisas](../divisas-376/divisas.tsv) e a triagem de [nove extremidades](../provas-gen1-4/ia3/pilotos/triagem.tsv). Não há alteração de ROM, save do jogador, Porymap, Atlas ou monitor. O ensaio usa a camada `gen1-4-vistas-376` do #381, idêntica nas entregas #382 a #384.

| Edição | SHA-256 da ROM | SHA-256 do ZIP |
|---|---|---|
| Normal | `4fcd2d34d0ce7759fa136a13cb22acfa981e72b3a5ab4b212942f9eedb03c9ba` | `a90d94fcee2a924f6662df37057183f904962610a6699f85eaa6b47a1a0d9830` |
| Hard | `ce377ee38c3d4971ae7f445b0fc4a659b71dc61bdcac7be7e5fcbd8008eff98f` | `c13d8123281804756b025eed159182ab0a87f472225e39411306ce4ffa0a080a` |

## Como repetir só o necessário

Na raiz do repositório, com Python 3.10 ou posterior, Pillow, compilador C e libmgba-dev 0.10.5, use uma pasta vazia. O segundo comando verifica as provas arquivadas sem abrir o jogo. O primeiro compara o projeto atual com os cartuchos da árvore de trabalho.

```sh
python3 tools/porymap/migrar.py conferir
PYTHONPATH=tools/hoenn python3 -m unittest -v test_gen1_4_fechamento_376 test_gen1_4_divisas_376 test_gen1_4_vistas_376 test_gen1_4_retornos_376
python3 tools/hoenn/gen1_4_stability.py
out=$(mktemp -d)
cc -O2 -shared -fPIC tools/rom_hacks/mgba_bridge.c -lmgba -o "$out/mgba.so"
for ed in Normal Hard; do
    python3 Aqui/apoio-a-fechamento-376/campo.py "$out/mgba.so" "$out" "$ed"
done
```

Para um recorte, acrescente ao comando de campo `torre torre-espera`, `105-9`, `surf` ou uma coordenada como `157,69`. As capturas e o relatório de cada trecho ficam em `$out/EDIÇÃO/TRECHO/`. O arquivo `campo.json` guarda o hash da ROM, o da bateria de partida, os quadros, os totais da memória, o pico de buffers pendentes durante as transições e as amostras em campo. Os nomes dos diretórios de Dive unem rota e estado climático. Os de Surf usam x,y do Atlas.

- A partida usa cópia da [bateria de 24 insígnias](../provas-ia2-gen1-4/24-insignias/), texto rápido, mGBA sem limitador e posicionamento inicial preparado. Para Dive, o script inicial ensina o golpe 291 ao primeiro membro, ajusta o clima e o repelente. A partir da primeira captura, o jogo executa a viagem por comandos. Não alterar as baterias originais.
- Cada ponto de mergulho registra a superfície, o fundo, a volta, o Continue e o retorno à superfície. O arquivo `fundo.sav` é uma bateria de teste. A rotina confere os dois slots, a cópia anterior, o ator, a localização e os bolsos. Em execução compara também identidade e nível do time, insígnias, vitórias, flags e variáveis acompanhadas pelo monitor.
- A sessão permanece aberta nos 30 cruzamentos de cada par. A próxima descida testa SAVE pelo menu, reinício, Continue e subida por B e confirmação. Uma transição natural de Dive reinicializa o alocador, por isso o monitor usa a fase de transição `setup` até a chegada. Em campo exige controle, posição, modo do avatar e zero buffers pendentes.
- Na Torre Miragem, as duas séries iniciam com 0 ou 17 quadros de espera adicional. A primeira ativação varia. Os nomes das séries não determinam se a torre aparece. O conjunto arquivado contém as duas ordens de alocação. Para diagnosticar uma nova execução, olhar `flag`, `ptr`, `tasks`, `blocks`, `raw_111_error` e `end`. A prova negativa original da Hard permanece no [#384](../divisas-376/sul-112/Hard.json).
- Para Surf, a pasta de Four Island inclui a chamada da primeira chegada. Ela desloca o jogador uma casa a oeste. O teste fecha o diálogo e volta a leste antes do retorno. O último comando registrado nessa chegada é esse ajuste. A antiga Rota 42 é verificada nos dados, sem teleporte para a área aposentada.

As verificações usam exclusivamente Normal e Hard Gen 1–4. A preparação não comprova a obtenção de Dive durante uma campanha ou o gatilho da mudança do clima. As provas arquivadas valem para os hashes acima. Se uma versão mudar um dos trechos ou os endereços, comparar os dados e repetir o trecho afetado.
