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

UPDATE_CARD_FIELD_MUTATION = """
mutation UpdateFieldsValues($input: UpdateFieldsValuesInput!) {
  updateFieldsValues(input: $input) {
    success
    userErrors {
      field
      message
    }
    updatedNode {
      ... on Card {
        id
        fields {
          name
          value
        }
      }
    }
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


def build_update_card_field_variables(
    node_id: str,
    field_status: str,
    field_priority: str,
    status_value: str,
    priority_value: str,
) -> dict:
    variables: dict = {
        "input": {
            "nodeId": node_id,
            "values": [
                {
                    "fieldId": field_status,
                    "value": status_value,
                },
                {
                    "fieldId": field_priority,
                    "value": priority_value,
                },
            ],
        }
    }
    return variables
