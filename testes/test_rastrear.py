import sqlite3
import unittest

from rastrear import ROOT, carregar, normalizar_mac


class Conferencia(unittest.TestCase):
    def test_formatos_equivalentes_e_malformados(self):
        for mac in ["02000000000a", "02-00-00-00-00-0A", "0200.0000.000a"]:
            self.assertEqual(normalizar_mac(mac), "02:00:00:00:00:0A")
        for mac in ["0200..0000000a", "02:00-00:00:00:0A", "02:00:00:00:00:GG", ""]:
            self.assertIsNone(normalizar_mac(mac))

    def test_evidencias_e_releituras(self):
        with sqlite3.connect(":memory:") as db:
            carregar(db, ROOT / "dados/leituras.csv")
            resultado = set(db.execute("SELECT evento, motivo FROM excecoes"))
            self.assertEqual(resultado, {
                ("E04", "MAC_COMPARTILHADO"), ("E05", "MAC_COMPARTILHADO"),
                ("E06", "SERIAL_COM_VARIOS_MACS"), ("E07", "SERIAL_COM_VARIOS_MACS"),
                ("E08", "MAC_INVALIDO"), ("E09", "SERIAL_AUSENTE"), ("E11", "MAC_AUSENTE")
            })
            self.assertEqual(db.execute("SELECT COUNT(*) FROM leituras WHERE serial='SIM-0001'").fetchone()[0], 3)
