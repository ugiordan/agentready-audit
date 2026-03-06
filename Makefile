.PHONY: install test lint typecheck check

install:
	pip install -e ".[dev]"

test:
	pytest

lint:
	black --check . && isort --check . && flake8 . && ruff check .

typecheck:
	mypy src/

check: lint typecheck test
