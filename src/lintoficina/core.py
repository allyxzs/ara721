"""Núcleo do ARA 721 — Lint Personalizado.

Regras do time virando código: um motor de lint pequeno, determinístico e
só com a stdlib. As regras são dados (dict/JSON), não código escondido:
cada oficina escreve as suas no quadro e o motor confere linha a linha.
Nada sai da máquina.
"""
import re

VERSAO = "1.0.0"
PORTA = 7210

REGRAS_PADRAO = {
    "linha_longa": {"limite": 88, "severidade": "aviso"},
    "espacos_no_fim": {"severidade": "aviso"},
    "tabs": {"severidade": "erro"},
    "nome_funcao": {"severidade": "aviso"},  # snake_case
    "nome_classe": {"severidade": "aviso"},  # PascalCase
    "linhas_vazias_seguidas": {"limite": 2, "severidade": "aviso"},
    "proibidos": [
        {"padrao": r"\beval\s*\(", "mensagem": "eval() proibido pela oficina", "severidade": "erro"},
        {"padrao": r"\bexec\s*\(", "mensagem": "exec() proibido pela oficina", "severidade": "erro"},
        {"padrao": r"\bprint\s*\(", "mensagem": "print() de depuração esquecido", "severidade": "aviso"},
        {"padrao": r"TODO|FIXME", "mensagem": "pendência TODO/FIXME sem dono", "severidade": "info"},
    ],
}

PESO = {"erro": 10, "aviso": 4, "info": 1}
_SNAKE = re.compile(r"^_?[a-z][a-z0-9_]*$")
_PASCAL = re.compile(r"^[A-Z][A-Za-z0-9]*$")
_DEF = re.compile(r"^\s*(?:async\s+)?def\s+([A-Za-z_]\w*)")
_CLASS = re.compile(r"^\s*class\s+([A-Za-z_]\w*)")


def mesclar_regras(base, extras):
    """Mescla regras do time sobre o padrão (extras vencem, por chave)."""
    saida = dict(base)
    for chave, valor in (extras or {}).items():
        if isinstance(valor, dict) and isinstance(saida.get(chave), dict):
            saida[chave] = {**saida[chave], **valor}
        else:
            saida[chave] = valor
    return saida


def _v(regra, linha, coluna, severidade, mensagem, trecho):
    return {"regra": regra, "linha": linha, "coluna": coluna,
            "severidade": severidade, "mensagem": mensagem,
            "trecho": trecho.strip()[:80]}


def analisar(texto, regras=None):
    """Analisa texto-fonte e devolve violações ordenadas + placar."""
    regras = mesclar_regras(REGRAS_PADRAO, regras)
    linhas = texto.split("\n")
    violacoes = []
    vazias = 0
    for i, linha in enumerate(linhas, 1):
        cfg = regras.get("linha_longa")
        if cfg and len(linha) > cfg.get("limite", 88):
            violacoes.append(_v("linha_longa", i, cfg.get("limite", 88) + 1,
                                cfg.get("severidade", "aviso"),
                                f"linha com {len(linha)} caracteres (limite {cfg.get('limite', 88)})", linha))
        cfg = regras.get("espacos_no_fim")
        if cfg and linha != linha.rstrip():
            violacoes.append(_v("espacos_no_fim", i, len(linha.rstrip()) + 1,
                                cfg.get("severidade", "aviso"), "espaços sobrando no fim da linha", linha))
        cfg = regras.get("tabs")
        if cfg and "\t" in linha:
            violacoes.append(_v("tabs", i, linha.index("\t") + 1,
                                cfg.get("severidade", "erro"), "tab no lugar de espaços", linha))
        cfg = regras.get("nome_funcao")
        m = _DEF.match(linha)
        if cfg and m and not _SNAKE.match(m.group(1)):
            violacoes.append(_v("nome_funcao", i, m.start(1) + 1,
                                cfg.get("severidade", "aviso"),
                                f"função '{m.group(1)}' fora do snake_case", linha))
        cfg = regras.get("nome_classe")
        m = _CLASS.match(linha)
        if cfg and m and not _PASCAL.match(m.group(1)):
            violacoes.append(_v("nome_classe", i, m.start(1) + 1,
                                cfg.get("severidade", "aviso"),
                                f"classe '{m.group(1)}' fora do PascalCase", linha))
        if linha.strip() == "":
            vazias += 1
            cfg = regras.get("linhas_vazias_seguidas")
            if cfg and vazias > cfg.get("limite", 2):
                violacoes.append(_v("linhas_vazias_seguidas", i, 1,
                                    cfg.get("severidade", "aviso"),
                                    f"{vazias} linhas vazias seguidas", ""))
        else:
            vazias = 0
        for proibido in regras.get("proibidos", []):
            m = re.search(proibido["padrao"], linha)
            if m:
                violacoes.append(_v("proibido", i, m.start() + 1,
                                    proibido.get("severidade", "aviso"),
                                    proibido.get("mensagem", "padrão proibido"), linha))
    violacoes.sort(key=lambda v: (v["linha"], v["coluna"], v["regra"]))
    por_regra, por_severidade = {}, {}
    for v in violacoes:
        por_regra[v["regra"]] = por_regra.get(v["regra"], 0) + 1
        por_severidade[v["severidade"]] = por_severidade.get(v["severidade"], 0) + 1
    desconto = sum(PESO.get(v["severidade"], 1) for v in violacoes)
    return {
        "linhas": len(linhas),
        "violacoes": violacoes,
        "total": len(violacoes),
        "por_regra": dict(sorted(por_regra.items())),
        "por_severidade": dict(sorted(por_severidade.items())),
        "nota": max(0, 100 - desconto),
    }


def grafico_svg(resultado):
    """Barras de violações por regra, determinístico byte a byte."""
    itens = sorted(resultado["por_regra"].items(), key=lambda kv: (-kv[1], kv[0]))
    largura, altura = 820, 460
    maximo = max([n for _, n in itens], default=1)
    partes = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{largura}" height="{altura}" viewBox="0 0 {largura} {altura}">',
        '<rect width="820" height="460" fill="#22392e"/>',
        '<rect x="14" y="14" width="792" height="432" fill="none" stroke="#8a5a33" stroke-width="10"/>',
        '<text x="48" y="62" font-family="cursive" font-size="30" fill="#f4f1e4">Quadro de regras — violações por regra</text>',
        f'<text x="48" y="92" font-family="monospace" font-size="16" fill="#cfd8c9">total {resultado["total"]} · nota {resultado["nota"]}/100 · {resultado["linhas"]} linhas conferidas</text>',
    ]
    y = 130
    for regra, n in itens:
        w = int(430 * n / maximo)
        partes.append(f'<text x="48" y="{y + 18}" font-family="monospace" font-size="15" fill="#f4f1e4">{regra}</text>')
        partes.append(f'<rect x="300" y="{y}" width="{w}" height="24" fill="#f2d16b"/>')
        partes.append(f'<text x="{308 + w}" y="{y + 18}" font-family="monospace" font-size="15" fill="#f4f1e4">{n}</text>')
        y += 42
    if not itens:
        partes.append('<text x="48" y="160" font-family="cursive" font-size="24" fill="#f4f1e4">nenhuma violação — quadro limpo!</text>')
    partes.append("</svg>")
    return "\n".join(partes) + "\n"
