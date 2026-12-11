PYTHON ?= python3

.PHONY: install run test lint clean

install:
	$(PYTHON) -m pip install -r requirements.txt

run:
	$(PYTHON) src/main.py --output build/web_server.json \
		< examples/web_server.conf

test:
	$(PYTHON) -m pytest -v

lint:
	$(PYTHON) -m flake8 src tests

clean:
	rm -rf build .pytest_cache
	find . -name __pycache__ -type d -exec rm -rf {} +
