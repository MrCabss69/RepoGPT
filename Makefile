.PHONY: test lint type cov

lint:
	uv run ruff check src tests --fix
	uv run ruff format . 

type:
	uv run mypy src tests

# cov:
# 	pytest --cov=src/repogpt --cov-report=html \
# 	       --cov-report=xml:coverage.xml
# 	@echo "Open htmlcov/index.html"

ci: test lint type

test:
	uv run pytest tests/ -v

clean:
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type d -name .pytest_cache -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete

repogpt:
	uv run python -m repogpt.app.cli:main