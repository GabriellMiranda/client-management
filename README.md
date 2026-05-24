# Client Management

Sistema interno para o Mundo Invest que gerencia clientes, patrimônios investidos e simula o mapeamento para o Pipefy.

## 1. Estrutura do projeto

A estrutura das Lambdas no projeto é:

```text
lambdas/
  client/
    src/
      app.py
      post.py
      models/
      repository/
      service/t
```

### Diretórios principais

- `lambdas/`: funções serverless que implementam os endpoints
- `layer/python/common/`: código compartilhado entre as Lambdas
- `db/migrations/`: scripts SQL para criar o schema e rodar seeds
- `iac/`: infraestrutura AWS SAM local e configuração de ambiente
- `docker/`: compose do container PostgreSQL local
- `tests/`: testes automatizados com `pytest`

## 1.1 Banco de dados e tabelas

O projeto usa PostgreSQL local com migrações SQL em `db/migrations/`, incluindo as tabelas principais:

- `person` / `person_type` / `person_status` / `person_status_type`
- `contact` / `contact_type`
- `webhook_event` para controle de idempotência
- `priority` armazenada em `person` para sinalizar `prioridade_alta` ou `prioridade_normal`

Essas tabelas suportam o fluxo de criação de cliente, a associação de contatos e o registro de eventos de webhook.

## 2. Execução local

### 2.1 Requisitos

- Docker
- Docker Compose
- AWS SAM CLI
- Python 3.12+ (para instalar dependências e rodar testes)

### 2.2 Variáveis de ambiente para o Postgres local

Esta stack usa as variáveis de ambiente do Docker Compose para configurar o Postgres.

Basta adicionar estas mesmas variáveis antes de subir o container; elas correspondem aos valores usados no `DATABASE_URL` em `iac/env.local.json`:

```bash
export POSTGRES_USER=client_management
export POSTGRES_PASSWORD=senha
export POSTGRES_DB=client_management
```

### 2.3 Subir a stack local

No root do repositório você pode subir o Postgres local usando o compose:

```bash
docker compose -f docker/docker-compose.yml up -d
```

Mas, como o `Makefile` já orquestra essa etapa junto com o SAM local, a forma recomendada é:

```bash
cd iac
make dev
```

O comando `make dev` executa:

- `sam build -t template.yaml`
- `docker compose -f ../docker/docker-compose.yml up -d`
- `sam local start-api` na rede Docker compartilhada

Essa configuração simula localmente a arquitetura AWS Serverless (API Gateway + Lambda + banco de dados) usando SAM e Docker.

A API ficará disponível em:

- `http://127.0.0.1:3000`

## 3. Testes

### 3.1 Instalar dependências

No root do projeto:

```bash
python -m pip install -r requirements.txt
```

### 3.2 Executar testes

Para rodar os testes:

```bash
pytest
```

> O `pytest.ini` já configura `lambdas/client/src` e `layer/python` no `PYTHONPATH`.

### 3.3 Testes de integração local

Se você quiser validar a integração com o banco local, primeiro inicie a stack:

```bash
cd iac
make dev
```

Em seguida, execute `pytest` em outro terminal.

> O projeto já possui configuração em `pytest.ini` para incluir `lambdas/client/src` e `layer/python` no `PYTHONPATH`.

## 4. Endpoints e exemplos de requisição

### 4.1 Criar cliente

Endpoint:

- `POST http://127.0.0.1:3000/clientes`

Exemplo de `curl`:

```bash
curl -X POST http://127.0.0.1:3000/clientes \
  -H "Content-Type: application/json" \
  -d '{
    "cliente_nome": "João Silva",
    "cliente_email": "joao.silva@example.com",
    "tipo_solicitacao": "Atualização cadastral",
    "valor_patrimonio": 250000
  }'
```

### 4.2 Processar webhook de card Pipefy

Endpoint:

- `POST http://127.0.0.1:3000/weebhook/pipefy/card`

Exemplo de `curl`:

```bash
curl -X POST http://127.0.0.1:3000/weebhook/pipefy/card \
  -H "Content-Type: application/json" \
  -d '{
    "event_id": "evt_123",
    "card_id": "card_456",
    "cliente_email": "joao.silva@example.com",
    "timestamp": "2026-05-18T12:00:00Z"
  }'
```

## 5. Fluxos esperados

### 5.1 Fluxo de criação de cliente

1. Validação dos campos obrigatórios e do e-mail.
2. Persistência no banco local com status inicial `Aguardando Análise`.
3. Simulação do mapeamento para Pipefy usando a mutation GraphQL real de `createCard`.

### 5.2 Fluxo de webhook de atualização de card

1. Verificação de idempotência pelo `event_id` para não processar o mesmo evento duas vezes.
2. Busca do cliente pelo `cliente_email` no banco local.
3. Definição de prioridade:
   - `prioridade_alta` quando `valor_patrimonio >= 200000`
   - `prioridade_normal` quando `valor_patrimonio < 200000`
4. Simulação do update do card Pipefy com a mutation GraphQL de atualização de campo.
5. Atualização do cliente no banco local para status `Processado` e persistência da prioridade.

## 6. Visão de produção (AWS)

No mundo real, essa aplicação faria sentido em uma arquitetura serverless leve e escalável.

- `API Gateway` receberia as chamadas HTTP de clientes e entregaria as requisições para as funções corretas.
- `AWS Lambda` executaria cada fluxo: criação de cliente em uma função e processamento do webhook em outra.
- A `Layer` compartilhada manteria utilitários comuns, evitando duplicação entre as duas Lambdas.

Para o banco, o caminho natural é `Amazon RDS (PostgreSQL)`, porque o modelo do projeto é relacional. O RDS seria responsável por armazenar:

- clientes e seus dados
- status de análise e processamento
- prioridade calculada
- eventos de webhook processados para idempotência

Se quiser uma alternativa mais orientada a acesso rápido e menos esquema fixo, parte do controle de idempotência ou as atualizações de webhook poderiam ser feitas em `Amazon DynamoDB`; mas a lógica de cliente/patrimônio se encaixa melhor em um banco relacional como RDS.

No geral, a aplicação pode escalar porque:

- cada requisição de API é tratada por uma Lambda isolada;
- Lambda cresce automaticamente conforme mais chamadas chegam;
- API Gateway faz o roteamento, controla tráfego e abre a porta para monitoramento e segurança;
- RDS pode ser dimensionado com réplicas de leitura, backups e alta disponibilidade;
- a camada comum deixa o código mais limpo e reutilizável.

Com essa base, a solução se comportaria como um serviço moderno: pequenas funções, banco confiável e o webhook sendo consumido de forma idempotente e segura.

## 7. Observações importantes

- O endpoint do webhook no template é `POST /weebhook/pipefy/card`.
- A stack local conecta o Postgres ao SAM usando a mesma rede Docker definida em `docker/docker-compose.yml`.
- Para rodar localmente, use `make dev` a partir de `iac/`.

## 8. Nota final

Vou deixar as variáveis de `env.local.json` e do ambiente abertas para facilitar o acesso durante o desenvolvimento local. Para evoluir o projeto, vale melhorar a classe de banco de dados tornando as queries mais genéricas, criar mais tabelas para normalizar os valores e remover variáveis hardcoded do código.
