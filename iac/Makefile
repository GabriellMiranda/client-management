SAM ?= sam
TEMPLATE := template.yaml
BUILT_TEMPLATE := .aws-sam/build/template.yaml
DOCKER_NETWORK := client-management
COMPOSE_FILE := ../docker/docker-compose.yml
ENV_LOCAL := env.local.json

.PHONY: build validate deploy local invoke logs delete db-up db-down dev

build:
	$(SAM) build -t $(TEMPLATE)
	@test -d .aws-sam/build/CommonLayer/python/common || (echo "ERRO: layer common não foi gerada. Rode sam build novamente." && exit 1)

validate: build
	$(SAM) validate -t $(TEMPLATE) --lint

deploy: build
	$(SAM) deploy

db-up:
	docker compose -f $(COMPOSE_FILE) up -d
	@echo "Aguardando Postgres..."
	@docker compose -f $(COMPOSE_FILE) ps

db-down:
	docker compose -f $(COMPOSE_FILE) down

# API Gateway + Lambda (SAM) na mesma rede Docker do Postgres
# Usa o template buildado (.aws-sam/build) para incluir pydantic/psycopg no pacote
local: build db-up
	$(SAM) local start-api -t $(BUILT_TEMPLATE) \
		--docker-network $(DOCKER_NETWORK) \
		--env-vars $(ENV_LOCAL) \
		--warm-containers EAGER

# Sobe Postgres + API local (curl em http://127.0.0.1:3000)
dev: local

invoke: build db-up
	$(SAM) local invoke ClientFunction \
		-t $(BUILT_TEMPLATE) \
		-e events/create-cliente.json \
		--docker-network $(DOCKER_NETWORK) \
		--env-vars $(ENV_LOCAL)

logs:
	$(SAM) logs -n ClientFunction --stack-name client-management-dev --tail

delete:
	$(SAM) delete --stack-name client-management-dev
