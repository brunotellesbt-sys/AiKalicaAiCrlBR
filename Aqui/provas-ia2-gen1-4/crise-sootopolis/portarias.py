"""Teste de controle com as 24 insígnias antes da seletiva, sem gravar nessa cópia."""

from ligas import ROOT, Rescue, execute, gates

if __name__ == "__main__":
    execute(lambda game: gates(game, False), ROOT / "titas", "navio.sav", Rescue)
