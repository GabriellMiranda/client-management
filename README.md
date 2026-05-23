Client-Management

cd ~/Documents/github/client-management/iac
sam build -t template.yaml
make dev

curl -X POST http://127.0.0.1:3000/clientes \
  -H "Content-Type: application/json" \
  -d '{
    "cliente_nome": "João Silva",
    "cliente_email": "joao.silva@example.com",
    "tipo_solicitacao": "Atualização cadastral",
    "valor_patrimonio": 250000
  }'
