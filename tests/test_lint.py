import json
import os
import sys
import threading
import unittest
import urllib.request
from http.server import ThreadingHTTPServer

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from lintoficina.core import analisar, grafico_svg, mesclar_regras, REGRAS_PADRAO
from lintoficina.server import Manipulador, demo


class TestNucleo(unittest.TestCase):
    def test_demo_valores(self):
        r = demo()
        self.assertEqual(r["total"], 6)
        self.assertEqual(r["nota"], 73)
        self.assertEqual(r["por_severidade"], {"aviso": 4, "erro": 1, "info": 1})

    def test_codigo_limpo_nota_100(self):
        r = analisar("def somar(a, b):\n    return a + b\n")
        self.assertEqual((r["total"], r["nota"]), (0, 100))

    def test_tabs_e_espacos(self):
        r = analisar("x = 1   \n\ty = 2\n")
        regras = {v["regra"] for v in r["violacoes"]}
        self.assertIn("tabs", regras)
        self.assertIn("espacos_no_fim", regras)

    def test_regra_personalizada_limite(self):
        r = analisar("x = " + "1" * 30 + "\n", {"linha_longa": {"limite": 10}})
        self.assertEqual(r["por_regra"].get("linha_longa"), 1)

    def test_proibido_personalizado(self):
        regras = {"proibidos": [{"padrao": r"\bsenha\s*=", "mensagem": "senha no código", "severidade": "erro"}]}
        r = analisar("senha = 'x'\n", regras)
        self.assertEqual(r["total"], 1)
        self.assertEqual(r["violacoes"][0]["mensagem"], "senha no código")

    def test_mesclar_preserva_padrao(self):
        m = mesclar_regras(REGRAS_PADRAO, {"linha_longa": {"limite": 72}})
        self.assertEqual(m["linha_longa"]["limite"], 72)
        self.assertEqual(m["linha_longa"]["severidade"], "aviso")
        self.assertIn("tabs", m)

    def test_grafico_deterministico(self):
        self.assertEqual(grafico_svg(demo()), grafico_svg(demo()))
        self.assertIn("nota 73/100", grafico_svg(demo()))


class TestServidor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.srv = ThreadingHTTPServer(("127.0.0.1", 0), Manipulador)
        cls.porta = cls.srv.server_address[1]
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()

    def test_health_e_demo(self):
        with urllib.request.urlopen(f"http://127.0.0.1:{self.porta}/api/health") as r:
            self.assertTrue(json.load(r)["ok"])
        with urllib.request.urlopen(f"http://127.0.0.1:{self.porta}/api/demo") as r:
            self.assertEqual(json.load(r)["nota"], 73)

    def test_post_analisar(self):
        req = urllib.request.Request(
            f"http://127.0.0.1:{self.porta}/api/analisar",
            data=json.dumps({"codigo": "print('oi')\n"}).encode(),
            headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req) as r:
            dados = json.load(r)
        self.assertEqual(dados["total"], 1)

    def test_pagina_quadro(self):
        with urllib.request.urlopen(f"http://127.0.0.1:{self.porta}/") as r:
            html = r.read().decode()
        self.assertIn("Regras da oficina", html)


if __name__ == "__main__":
    unittest.main()
