.PHONY: install css check fast run

# Thin wrappers: scripts/check.py is the real entry point and also runs without make.
install:
	uv sync
	npm ci
	uv run pre-commit install

css:
	npm run build:css

check:
	uv run python scripts/check.py

fast:
	uv run python scripts/check.py --fast

run:
	uv run python manage.py runserver
