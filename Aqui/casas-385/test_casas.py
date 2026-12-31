"""Regressão local das provas do #385, inclusive casos negativos."""

from unittest import TestCase, main
from zipfile import ZipFile

from conferir import HERE, ROOT, battery, slots, verify


class Cases(TestCase):
    def test_normal(self):
        verify("Normal")

    def test_hard(self):
        verify("Hard")

    def test_rejeita_prova_incorreta(self):
        seed = ROOT / "Aqui/provas-ia2-gen1-4/24-insignias/normal-24-insignias.sav"
        initial = slots(seed.read_bytes())[1]
        with ZipFile(HERE / "Normal.zip") as z:
            raw = z.read("02/jogo.sav")
            wrong = z.read("03/jogo.sav")
        battery(raw, initial, 2, 79 * 256, [10, 3])
        for reason, save, home, xy in [
            ("outra casa", wrong, 2, [10, 3]),
            ("mesma posição, origem trocada", raw, 3, [10, 3]),
            ("um passo de diferença", raw, 2, [10, 2]),
            ("flash truncada", raw[:-1], 2, [10, 3]),
            ("setor danificado", bytes([raw[0] ^ 1]) + raw[1:], 2, [10, 3]),
        ]:
            with self.subTest(reason), self.assertRaises((ValueError, AssertionError)):
                battery(save, initial, home, 79 * 256, xy)


if __name__ == "__main__":
    main()
