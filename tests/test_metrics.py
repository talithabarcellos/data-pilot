"""Testes com os valores de referência do dataset da aula.

Rode:  python -m unittest discover -v
"""
import json
import unittest

import pandas as pd

from src import metrics, tools
from src.data_prep import ARQ_BRUTO, limpar


class TestMetricas(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bruto = pd.read_csv(ARQ_BRUTO)
        cls.df = limpar(cls.bruto)

    def test_limpeza(self):
        self.assertEqual(len(self.bruto), 10025)
        self.assertEqual(len(self.df), 9970)
        self.assertEqual(self.df["categoria"].nunique(), 6)  # ' compras ' virou 'Compras'

    def test_indicadores(self):
        self.assertAlmostEqual(metrics.volume_total(self.df), 1385862.08, places=2)
        self.assertAlmostEqual(metrics.ticket_medio(self.df), 139.00, places=2)

    def test_pix(self):
        pix = metrics.participacao_pix_por_mes(self.df).set_index("mes")["pix_percentual"]
        self.assertAlmostEqual(pix["2025-01"], 24.02, places=2)
        self.assertAlmostEqual(pix["2025-12"], 54.45, places=2)

    def test_ferramenta_com_categoria_sem_acento(self):
        r = json.loads(tools.executar("indicadores", {"categoria": "compras"}, self.df))
        self.assertAlmostEqual(r["volume_brl"], 468182.81, places=2)

    def test_ferramenta_categoria_invalida(self):
        r = json.loads(tools.executar("indicadores", {"categoria": "xyz"}, self.df))
        self.assertIn("erro", r)

    def test_periodo(self):
        r = json.loads(tools.executar(
            "volume_por_periodo", {"data_inicio": "2025-01-01", "data_fim": "2025-12-31"}, self.df))
        self.assertEqual(r["transacoes"], 9970)


if __name__ == "__main__":
    unittest.main()
