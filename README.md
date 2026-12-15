# ARA 721 — Lint Personalizado

![demo](assets/demo.gif)

<img src="assets/logo.svg" width="96" alt="logo: quadro de giz com as regras da oficina">

**Regra do time, escrita a giz, conferida no código.** Um motor de lint
pequeno e determinístico em Python (só stdlib), onde as regras são dados
— um JSON que a equipe escreve — e não um pacote de regras alheias.
Roda 100% na sua máquina: nada sai, sem nuvem, sem dependências.

## O que faz

- Confere linha a linha: **linha longa** (limite configurável),
  **espaços no fim**, **tabs**, **função em snake_case**, **classe em
  PascalCase**, **linhas vazias seguidas** e **padrões proibidos**
  (regex suas, com mensagem e severidade: `erro`/`aviso`/`info`).
- As regras do time entram por JSON e são mescladas sobre o padrão —
  mude só o que a sua oficina combinou (veja `exemplo/regras.json`,
  que aperta o limite de linha para 72).
- Cada violação vem com linha, coluna, severidade e mensagem; o placar
  fecha com **nota de 0 a 100** (erro −10, aviso −4, info −1).
- Interface web-objeto: um **quadro de regras de oficina pintado à mão,
  com giz** — cole o código, clique em "Conferir com giz" e veja as
  violações riscadas no quadro, com a nota circulada.

## Demo (valores conferidos)

`./bin/ara721 demo` analisa o código de exemplo com limite de 72:

```
nota 73/100 · 6 violações em 10 linhas
  linha 1:7 [aviso] nome_classe — classe 'caixa_de_ferramentas' fora do PascalCase
  linha 2:9 [aviso] nome_funcao — função 'AbrirTampa' fora do snake_case
  linha 3:9 [aviso] proibido — print() de depuração esquecido
  linha 3:73 [aviso] linha_longa — linha com 81 caracteres (limite 72)
  linha 4:16 [erro] proibido — eval() proibido pela oficina
  linha 8:7 [info] proibido — pendência TODO/FIXME sem dono
por regra: {"linha_longa": 1, "nome_classe": 1, "nome_funcao": 1, "proibido": 3}
por severidade: {"aviso": 4, "erro": 1, "info": 1}
```

![print da interface](assets/print.png)

![gráfico de violações por regra](assets/grafico.svg)

## Como rodar

```sh
./bin/ara721 demo                                  # demo determinística offline
./bin/ara721 analisar exemplo/codigo.py --regras exemplo/regras.json
./bin/ara721 analisar meu_codigo.py                # com as regras padrão
./bin/ara721 regras                                # regras padrão em JSON
./bin/ara721 grafico assets/grafico.svg            # gráfico gerado pelo próprio código
./bin/ara721 serve                                 # http://127.0.0.1:7210/
./bin/ara721 --version
```

Suas regras, num `regras.json` ao lado do código:

```json
{"linha_longa": {"limite": 100},
 "proibidos": [{"padrao": "\\bsenha\\s*=", "mensagem": "senha no código", "severidade": "erro"}]}
```

## Interface web e API JSON

`serve` sobe só em `127.0.0.1:7210`:

- `GET /` — o quadro de giz
- `GET /api/health` — `{"ok": true, "agente": "ara721", ...}`
- `GET /api/demo` — análise da demo em JSON
- `POST /api/analisar` — `{"codigo": "...", "regras": {...}}` → violações + nota

## Testes

```sh
make test    # unittest: núcleo, regras personalizadas, gráfico e servidor
make check   # testes + gráfico byte a byte + demo
```

## Privacidade

Local e privado por desenho: sem rede externa, sem CDN, sem telemetria.
O código que você cola no quadro nunca sai da máquina.

## Licença

MIT — Copyright (c) 2026 allyxzs. Veja [LICENSE](LICENSE).
