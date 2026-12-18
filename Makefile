.PHONY: test demo grafico serve assets check clean
test:
	python3 -m unittest discover -s tests -v
demo:
	./bin/ara1854 demo
grafico:
	./bin/ara1854 grafico assets/grafico.svg
serve:
	./bin/ara1854 serve
assets:
	python3 tools/make_assets.py
check: test
	./bin/ara1854 grafico /tmp/ara1854-grafico-check.svg
	diff assets/grafico.svg /tmp/ara1854-grafico-check.svg
	./bin/ara1854 demo > /dev/null
	./bin/ara1854 route exemplo/stops.json > /dev/null
clean:
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
