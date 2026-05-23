import json
from datetime import date, datetime
from decimal import Decimal
from enum import Enum
from typing import Any
from uuid import UUID

from pydantic import BaseModel


class CustomJSONEncoder(json.JSONEncoder):
  """Serializa tipos comuns de APIs (Pydantic, UUID, datas)."""

  def default(self, obj: Any) -> Any:
    if isinstance(obj, BaseModel):
      return obj.model_dump(mode="json")
    if isinstance(obj, UUID):
      return str(obj)
    if isinstance(obj, (datetime, date)):
      return obj.isoformat()
    if isinstance(obj, Decimal):
      return float(obj)
    if isinstance(obj, Enum):
      return obj.value
    return super().default(obj)


def serialize_body(body: Any) -> str:
  if body is None:
    return ""
  return json.dumps(body, cls=CustomJSONEncoder)


def build_response(
  body: Any = None,
  status_code: int = 200,
  headers: dict[str, str] | None = None,
) -> dict[str, Any]:
  response_headers = {"Content-Type": "application/json"}
  if headers:
    response_headers.update(headers)

  return {
    "statusCode": status_code,
    "headers": response_headers,
    "body": serialize_body(body),
  }
