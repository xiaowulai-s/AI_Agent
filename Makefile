.PHONY: dev install test lint format type run clean

PY ?= python

install:
	$(PY) -m pip install -e ".[dev]"

dev:
	$(PY) -m pip install -e ".[dev]"

test:
	$(PY) -m pytest -v

lint:
	$(PY) -m ruff check src tests

format:
	$(PY) -m ruff check --fix src tests
	$(PY) -m black src tests

type:
	$(PY) -m mypy src

run:
	$(PY) -m ias

clean:
	rm -rf build dist *.egg-info .pytest_cache .ruff_cache .mypy_cache
	find . -type d -name __pycache__ -exec rm -rf {} +
