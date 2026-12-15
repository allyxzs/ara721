"""Servidor local do ARA 721 — só 127.0.0.1, sem rede externa."""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from .core import PORTA, VERSAO, analisar
from .web import PAGINA

DEMO_CODIGO = (
    "class caixa_de_ferramentas:\n"
    "    def AbrirTampa(self):\n"
    '        print("abrindo a tampa da caixa de ferramentas da oficina para conferir")\n'
    '        return eval("1 + 1")\n'
    "\n\n"
    "def guardar_chave(chave):\n"
    "    # TODO: etiquetar cada chave antes de guardar\n"
    "    return chave.strip()\n"
)
DEMO_REGRAS = {"linha_longa": {"limite": 72}}


def demo():
    return analisar(DEMO_CODIGO, DEMO_REGRAS)


class Manipulador(BaseHTTPRequestHandler):
    def _json(self, obj, status=200):
        corpo = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(corpo)))
        self.end_headers()
        self.wfile.write(corpo)

    def do_GET(self):
        if self.path == "/":
            corpo = PAGINA.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(corpo)))
            self.end_headers()
            self.wfile.write(corpo)
        elif self.path == "/api/health":
            self._json({"ok": True, "agente": "ara721", "versao": VERSAO, "porta": PORTA})
        elif self.path == "/api/demo":
            self._json(demo())
        else:
            self._json({"erro": "rota não encontrada"}, 404)

    def do_POST(self):
        if self.path != "/api/analisar":
            self._json({"erro": "rota não encontrada"}, 404)
            return
        tamanho = int(self.headers.get("Content-Length") or 0)
        try:
            dados = json.loads(self.rfile.read(tamanho) or b"{}")
        except json.JSONDecodeError:
            self._json({"erro": "JSON inválido"}, 400)
            return
        self._json(analisar(str(dados.get("codigo", "")), dados.get("regras")))

    def log_message(self, *args):
        pass


def servir(porta=PORTA):
    servidor = ThreadingHTTPServer(("127.0.0.1", porta), Manipulador)
    print(f"ARA 721 no quadro: http://127.0.0.1:{porta}/ (Ctrl+C para apagar)")
    servidor.serve_forever()
