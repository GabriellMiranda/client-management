CREATE_CARD_MUTATION = """
mutation CreateCard($input: CreateCardInput!) {
  createCard(input: $input) {
    card {
      id
      title
    }
    clientMutationId
  }
}
"""


def build_create_card_variables(
    pipe_id: int,
    cliente_nome: str,
    cliente_email: str,
    valor_patrimonio: int,
    field_cliente_nome: str,
    field_cliente_email: str,
    field_valor_patrimonio: str,
    client_mutation_id: str | None = None,
) -> dict:
    variables: dict = {
        "input": {
            "pipe_id": pipe_id,
            "title": cliente_nome,
            "fields_attributes": [
                {
                    "field_id": field_cliente_nome,
                    "field_value": cliente_nome,
                },
                {
                    "field_id": field_cliente_email,
                    "field_value": cliente_email,
                },
                {
                    "field_id": field_valor_patrimonio,
                    "field_value": str(valor_patrimonio),
                },
            ],
        }
    }
    if client_mutation_id:
        variables["input"]["clientMutationId"] = client_mutation_id
    return variables
