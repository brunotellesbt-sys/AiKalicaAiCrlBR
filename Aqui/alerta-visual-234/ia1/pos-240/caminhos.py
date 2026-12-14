"""Testa caminhos possíveis sem cruzar a visão de cada treinador. Na raiz do #240."""

import hashlib
import json
import sys
from collections import deque
from pathlib import Path

sys.path.insert(0, "Aqui/provas-gen1-4/ia4/ginasios")
from planta import GEOMETRY, Cart, sightlines


def rota(livres, origem, alvos, excluidos):
    fila = deque([(origem, 0)])
    visitados = set(excluidos) | {origem}
    while fila:
        aqui, n = fila.popleft()
        if aqui in alvos:
            return n
        x, y = aqui
        for vizinho in ((x, y - 1), (x, y + 1), (x - 1, y), (x + 1, y)):
            if vizinho not in visitados and vizinho in livres:
                visitados.add(vizinho)
                fila.append((vizinho, n + 1))
    return None


def examinar(ed, provas):
    data = Path(f"roms/Pokemon-Journey-Gen1-4-{ed}.gba").read_bytes()
    sha = hashlib.sha256(data).hexdigest()
    cart = Cart(data)
    resultados = []
    for i, nome in enumerate(GEOMETRY):
        sala = cart.room((87, i))
        w, h, _, portas = sala
        prova = json.loads((provas / ed / f"{nome.lower()}.json").read_bytes())
        raios = sightlines(cart, i, prova)
        entrada = tuple(portas[0][:2])
        x, y = prova["walked_route"][-1]
        chefe = x, y - 1
        alvos = {(x, y), (x, y - 2), (x - 1, y - 1), (x + 1, y - 1)}
        livres = {
            (x, y) for y in range(h) for x in range(w) if cart.walkable(sala, x, y)
        }
        livres.difference_update([chefe, *(a for a, b in raios)])
        minimo = rota(livres, entrada, alvos, set())
        assert minimo is not None
        desvios = []
        for a, b in raios:
            dx, dy = (b[0] - a[0]) // 6, (b[1] - a[1]) // 6
            riscos = {(a[0] + k * dx, a[1] + k * dy) for k in range(1, 7)}
            assert len(riscos) == 6 and riscos <= livres
            desvios.append(rota(livres, entrada, alvos, riscos))
        resultados.append(
            dict(
                lider=nome,
                percurso=prova["steps_to_leader"],
                distancia_minima=minimo,
                evitando_treinador=desvios,
            )
        )
    return dict(sha256=sha, salas=resultados)


if __name__ == "__main__":
    pasta = (
        Path(sys.argv[1])
        if len(sys.argv) > 1
        else Path("Aqui/provas-gen1-4/ia4/ginasios/revisao")
    )
    dados = {ed: examinar(ed, pasta) for ed in ("Normal", "Hard")}
    assert dados["Normal"]["salas"] == dados["Hard"]["salas"]
    print(json.dumps(dados, indent=2))
