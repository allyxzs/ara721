"""CLI do ARA 721 — Lint Personalizado."""
import json
import os
import sys

from .core import PORTA, REGRAS_PADRAO, VERSAO, analisar, grafico_svg
from .server import demo, servir

AJUDA = """ARA 721 — Lint Personalizado (regras do time virando código)
Uso: ara721 <comando>
  demo                       demo determinística offline
  analisar <arquivo> [--regras regras.json]
  regras                     mostra as regras padrão em JSON
  grafico [arquivo.svg]      gráfico das violações da demo
  serve                      interface web em http://127.0.0.1:7210/
  --version | --help
"""


def _imprimir(r):
    print(f"nota {r['nota']}/100 · {r['total']} violações em {r['linhas']} linhas")
    for v in r["violacoes"]:
        print(f"  linha {v['linha']}:{v['coluna']} [{v['severidade']}] {v['regra']} — {v['mensagem']}")
    print("por regra:", json.dumps(r["por_regra"], ensure_ascii=False))
    print("por severidade:", json.dumps(r["por_severidade"], ensure_ascii=False))


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    if not args or args[0] in ("--help", "-h", "ajuda"):
        print(AJUDA)
        return 0
    cmd = args[0]
    if cmd == "--version":
        print(f"ara721 {VERSAO}")
    elif cmd == "demo":
        print("Demo do quadro de giz (exemplo/codigo.py, limite de 72):")
        _imprimir(demo())
    elif cmd == "regras":
        print(json.dumps(REGRAS_PADRAO, ensure_ascii=False, indent=2))
    elif cmd == "analisar":
        if len(args) < 2:
            print("uso: ara721 analisar <arquivo> [--regras regras.json]", file=sys.stderr)
            return 2
        regras = None
        if "--regras" in args:
            with open(args[args.index("--regras") + 1], encoding="utf-8") as f:
                regras = json.load(f)
        with open(args[1], encoding="utf-8", errors="replace") as f:
            _imprimir(analisar(f.read(), regras))
    elif cmd == "grafico":
        destino = args[1] if len(args) > 1 else os.path.join("assets", "grafico.svg")
        os.makedirs(os.path.dirname(destino) or ".", exist_ok=True)
        with open(destino, "w", encoding="utf-8", newline="\n") as f:
            f.write(grafico_svg(demo()))
        print(f"grafico escrito em {destino}")
    elif cmd == "serve":
        servir(PORTA)
    else:
        print(f"comando desconhecido: {cmd}\n{AJUDA}", file=sys.stderr)
        return 2
    return 0
