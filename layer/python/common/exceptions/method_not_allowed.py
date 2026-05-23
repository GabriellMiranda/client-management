"""MethodNotAllowed exception (HTTP 405)."""
from http import HTTPStatus

from .http_exception import HTTPException


class MethodNotAllowed(HTTPException):
    """HTTP 405 Method Not Allowed exception."""

    def __init__(self, detail: str = "Method not allowed.") -> None:
        super().__init__(HTTPStatus.METHOD_NOT_ALLOWED, detail=detail)
