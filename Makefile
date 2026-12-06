.PHONY: up down test verify lint

up:
	docker compose up -d --build --wait

down:
	docker compose down -v

test:
	cd services/api-python && PYTHONPATH=. pytest -v

verify:
	curl -fsS http://127.0.0.1:$${EDGE_PORT:-8080}/healthz && echo ""
	curl -fsS http://127.0.0.1:$${EDGE_PORT:-8080}/api/v1/info && echo ""

lint:
	docker compose config --quiet
