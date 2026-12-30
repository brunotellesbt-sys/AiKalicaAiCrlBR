"""Camada reversível de altura da água em Coast04 após o #371."""

from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
transform = run_path(str(HERE.parent / "gen1-4-sem-bases/montar.py"))["transform"]


def install(data, edition):
    return transform(data, edition, False, HERE)


def parent(data, edition):
    return transform(data, edition, True, HERE)
