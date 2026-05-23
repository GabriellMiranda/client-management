from typing import Any

from .exceptions import HTTPException, InternalServerError, MethodNotAllowed
from .utils.response import build_response


class BaseResource:
  """
  Resource base para Lambdas com API Gateway HTTP API.

  Lê requestContext.http.method e delega para get(), post(), put(), patch() ou delete().
  """

  def __init__(self, event: dict[str, Any], context: Any):
    self.event = event
    self.context = context

  def serve(self) -> dict[str, Any]:
    method = self.get_http_method().lower()
    handler = getattr(self, method, None)

    if handler is None or not callable(handler):
      return self.http_exception_response(
        MethodNotAllowed(detail=f"Método {method.upper()} não suportado")
      )

    try:
      return handler()
    except HTTPException as error:
      return self.http_exception_response(error)
    except Exception:
      return self.http_exception_response(InternalServerError())

  def get_http_method(self) -> str:
    request_context = self.event.get("requestContext") or {}
    http = request_context.get("http") or {}
    method = http.get("method")

    if method:
      return method.upper()

    legacy_method = self.event.get("httpMethod")
    if legacy_method:
      return legacy_method.upper()

    return "GET"

  def http_exception_response(self, error: HTTPException) -> dict[str, Any]:
    return self.json_response(
      {"message": error.detail},
      status_code=error.status_code,
    )

  def json_response(
    self,
    body: Any = None,
    status_code: int = 200,
    headers: dict[str, str] | None = None,
  ) -> dict[str, Any]:
    return build_response(body=body, status_code=status_code, headers=headers)

  def get_body(self) -> dict[str, Any]:
    import json

    raw_body = self.event.get("body") or "{}"
    if self.event.get("isBase64Encoded"):
      import base64

      raw_body = base64.b64decode(raw_body).decode("utf-8")
    return json.loads(raw_body)
