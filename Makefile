# ARA 721 — Lint Personalizado
.PHONY: test demo grafico serve assets check clean

test:
	python3 -m unittest discover -s tests -v

demo:
	./bin/ara721 demo

grafico:
	./bin/ara721 grafico assets/grafico.svg

serve:
	./bin/ara721 serve

assets:
	python3 tools/make_assets.py

check: test
	./bin/ara721 grafico /tmp/ara721-grafico-check.svg
	diff assets/grafico.svg /tmp/ara721-grafico-check.svg
	./bin/ara721 demo > /dev/null

clean:
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
