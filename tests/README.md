# Testes Automatizados

Este diretório contém os testes automatizados para o sistema de gestão de clientes.

## Estrutura dos Testes

- `conftest.py`: Configuração do pytest com fixtures para banco SQLite em memória
- `test_client_creation.py`: Testes para criação de clientes
- `test_webhook_card_updated.py`: Testes para webhook de atualização de card

## Testes Implementados

### 1. Criação de Cliente (`test_client_creation.py`)

- `test_create_cliente_with_valid_payload`: Testa criação de cliente com payload válido e salvamento no banco
- `test_create_cliente_with_high_patrimonio`: Testa criação de cliente com patrimônio alto

### 2. Webhook de Atualização de Card (`test_webhook_card_updated.py`)

- `test_process_webhook_with_high_patrimonio`: Testa processamento com patrimônio ≥ 200.000 (prioridade_alta)
- `test_process_webhook_with_low_patrimonio`: Testa processamento com patrimônio < 200.000 (prioridade_normal)
- `test_block_duplicate_event_id`: Testa bloqueio de processamento para event_id duplicado
- `test_process_webhook_boundary_case`: Testa caso de borda com patrimônio exatamente 200.000

## Como Executar

### Pré-requisitos

```bash
pip install -r requirements.txt
```

### Executar todos os testes

```bash
pytest tests/
```

### Executar testes específicos

```bash
# Apenas testes de criação de cliente
pytest tests/test_client_creation.py

# Apenas testes de webhook
pytest tests/test_webhook_card_updated.py

# Teste específico
pytest tests/test_webhook_card_updated.py::TestWebhookCardUpdated::test_process_webhook_with_high_patrimonio
```

### Executar com verbosidade

```bash
pytest tests/ -v
```

### Executar com coverage

```bash
pytest tests/ --cov=.
```

## Banco de Dados de Teste

Os testes usam **SQLite em memória** para isolamento e velocidade. O arquivo `conftest.py`:

1. Cria um banco SQLite em memória para cada teste
2. Executa automaticamente as migrations do PostgreSQL adaptadas para SQLite
3. Limpa o banco após cada teste

As adaptações de PostgreSQL para SQLite incluem:
- `serial4` → `INTEGER`
- `timestamp(6)` → `TIMESTAMP`
- Remoção de `USING btree` em índices
