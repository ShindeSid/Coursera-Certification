BIN ?= .venv/bin/

.PHONY: help lint tests run db

help:
	@echo "Targets: lint tests run db"

lint:
	$(BIN)flake8 service tests --count --select=E9,F63,F7,F82 --show-source --statistics
	$(BIN)flake8 service tests --count --max-complexity=10 --max-line-length=127 --statistics

tests:
	$(BIN)nosetests

run:
	$(BIN)flask run

db:
	docker start postgres 2>/dev/null || docker run -d --name postgres -p 5432:5432 \
		-e POSTGRES_PASSWORD=postgres -v postgres:/var/lib/postgresql postgres:alpine
