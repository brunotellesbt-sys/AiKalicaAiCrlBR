"""Controles negativos em memória. As baterias originais permanecem intactas."""

import json
import unittest
from copy import deepcopy
from zipfile import ZipFile

import conferir_aurora
import conferir_criacao
import conferir_duas_ligas
import conferir_galactic
import conferir_hall
import conferir_ilhas
import conferir_niveis
import conferir_resgate
import conferir_retorno
import conferir_segundo_hall
import conferir_seletiva
import secoes
from conferir_crise import ROOT, digest


class ProofTest(unittest.TestCase):
    def reject(self, stage, module, edit, **kwargs):
        with ZipFile(ROOT / stage / "Hard.zip") as z:
            data = json.loads(z.read("A/resultado.json"))
            edit(data)

            def read(name):
                if name == "A/resultado.json":
                    return json.dumps(data).encode()
                return z.read(name)

            with self.assertRaises(ValueError):
                module.verify(read, "Hard", "A", **kwargs)

    def test_viagens_do_pos_jogo(self):
        for case, key, old, new in [
            ("balcao", "destinos", [0, 6], [0, 2, 6]),
            ("viagem", "destinos", [0, 2, 5, 6], [0, 2, 6]),
            ("viagem", "especie", 381, 380),
            ("viagem", "preparar", "distribuicao-eon", "sem-preparo"),
            ("viagem", "master_balls_adicionadas", 1, 2),
        ]:
            with self.subTest(case=case, key=key):
                def edit(data, key=key, old=old, new=new):
                    next(e for e in data["etapas"] if e.get(key) == old)[key] = new

                self.reject("ilhas-226/" + case, conferir_ilhas, edit, case=case)

    def test_pares_de_niveis(self):
        with ZipFile(ROOT / "niveis-228/1551.zip") as z:
            pair = [json.loads(z.read(ed + "/123/resultado.json")) for ed in ("Normal", "Hard")]
        conferir_niveis.pair(pair)
        original = pair[1]["equipe_sha256"]
        pair[1]["equipe_sha256"] = "0" * 64
        with self.assertRaisesRegex(ValueError, "equipes diferentes"):
            conferir_niveis.pair(pair)
        pair[1]["equipe_sha256"] = original
        next(e for e in pair[1]["etapas"] if "duelo" in e)["adversarios"][0]["nivel"] += 1
        with self.assertRaisesRegex(ValueError, "sorteios diferentes"):
            conferir_niveis.pair(pair)

    def test_surf_sem_mudar_as_outras_condicoes(self):
        def report(name):
            with ZipFile(ROOT / f"niveis-228/{name}.zip") as z:
                return json.loads(z.read("Normal/123/resultado.json"))

        base, test = report("1557"), report("1557-surf")
        conferir_niveis.surf_control(base, test)
        next(e for e in test["etapas"] if "duelo" in e)["equipe"][0]["ps"] += 1
        with self.assertRaisesRegex(ValueError, "controle de Surf"):
            conferir_niveis.surf_control(base, test)

    def test_continue_em_kanto_sem_regiao(self):
        def edit(d):
            next(
                e
                for e in d["etapas"]
                if e.get("tela", {}).get("arquivo") == "segunda-entrada-liga-continue.png"
            )["kanto"] = 0

        self.reject("segunda-liga", conferir_duas_ligas, edit)

    def test_revanche_antes_de_vencer_kanto(self):
        def edit(d):
            next(e for e in d["etapas"] if e.get("duelo") == "segunda-elite-1")["treinador"] = 1470

        self.reject("segunda-liga", conferir_duas_ligas, edit)

    def test_secoes_especiais_de_kanto(self):
        def edit(d):
            next(e for e in d["etapas"] if e.get("tela", {}).get("arquivo") == "secao-210-continue.png")[
                "kanto"
            ] = 0

        self.reject("secoes", secoes, edit)

    def test_tv_repetida_apos_segundo_titulo(self):
        with ZipFile(ROOT / "segundo-hall/Hard.zip") as z:
            data = json.loads(z.read("A/resultado.json"))
            steps = data["etapas"]
            index = next(
                i for i, e in enumerate(steps) if e.get("tela", {}).get("arquivo") == "revisita.png"
            )
            fake = deepcopy(steps[index])
            fake["tela"]["arquivo"] = "cor.png"
            steps.insert(index + 1, fake)

            def read(name):
                if name == "A/resultado.json":
                    return json.dumps(data).encode()
                return z.read("A/revisita.png" if name == "A/cor.png" else name)

            with self.assertRaisesRegex(ValueError, "cor"):
                conferir_segundo_hall.verify(read, "Hard", "A")

    def test_triangulo_incorreto(self):
        def edit(d):
            for e in d["etapas"]:
                if e.get("tela", {}).get("arquivo") == "triangulo-3.png":
                    e["tela"]["xy"] = [19, 12]

        self.reject("aurora", conferir_aurora, edit)

    def test_especie_da_captura(self):
        def edit(d):
            next(e for e in d["etapas"] if e.get("especie") == 493)["especie"] = 483

        self.reject("criacao", conferir_criacao, edit)

    def test_pc_sem_arceus(self):
        with ZipFile(ROOT / "criacao/Hard.zip") as z:
            data = bytearray(conferir_criacao.slots(z.read("A/criacao.sav"))[1][1])
            # Um registro vazio ainda tem checksum válido.
            pos = 6 * 4096 + 4 + 80 * 4
            data[pos : pos + 80] = bytes(80)
            with self.assertRaisesRegex(ValueError, "PC"):
                conferir_criacao.storage(data, 4, False)

    def test_escolta_fora_da_agua(self):
        def edit(d):
            next(e for e in d["etapas"] if e.get("tela", {}).get("arquivo") == "escolta-continue.png")[
                "surf"
            ] = False

        self.reject("resgate", conferir_resgate, edit)

    def test_seletiva_sem_final(self):
        def edit(d):
            next(e for e in d["etapas"] if "rodadas" in e)["rodadas"].pop()

        self.reject("seletiva", conferir_seletiva, edit)

    def test_parceiro_errado(self):
        def edit(d):
            next(e for e in d["etapas"] if "rodadas" in e)["rodadas"][0]["parceiro"] = 1626

        self.reject("galactic", conferir_galactic, edit)

    def test_continue_na_sala_da_cerimonia(self):
        def edit(d):
            d["etapas"][-1]["tela"]["grupo_numero"] = [16, 11]

        self.reject("hall", conferir_hall, edit)

    def test_bateria_de_outra_ordem(self):
        with ZipFile(ROOT / "retorno/Hard.zip") as z:

            def read(name):
                return z.read("B/pos-jogo.sav" if name == "A/pos-jogo.sav" else name)

            with self.assertRaises(ValueError):
                conferir_retorno.verify(read, "Hard", "A")

    def test_setor_anterior_modificado(self):
        with ZipFile(ROOT / "retorno/Hard.zip") as z:
            # Atualizar o hash do arquivo força a conferir os 15 setores anteriores.
            raw = z.read("A/pos-jogo.sav")
            values = [int.from_bytes(raw[i + 4092 : i + 4096], "little") for i in (0, 15 * 4096)]
            pos = values.index(min(values)) * 15 * 4096 + 3000
            raw = raw[:pos] + bytes([raw[pos] ^ 1]) + raw[pos + 1 :]
            data = json.loads(z.read("A/resultado.json"))
            next(e for e in data["etapas"] if "save" in e)["save"]["save_sha256"] = digest(raw)

            def read(name):
                if name == "A/resultado.json":
                    return json.dumps(data).encode()
                return raw if name == "A/pos-jogo.sav" else z.read(name)

            with self.assertRaisesRegex(ValueError, "continuidade da v12"):
                conferir_retorno.verify(read, "Hard", "A")


if __name__ == "__main__":
    unittest.main()
