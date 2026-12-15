.PHONY: install run test dbt
install:
	pip install -e ".[dev]"
run:
	python -m santa_portfolio.pipeline
test:
	pytest -q
dbt:
	cd dbt && dbt --profiles-dir . seed --full-refresh && dbt --profiles-dir . run && dbt --profiles-dir . test
