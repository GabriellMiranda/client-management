"""Conflict exception (HTTP 409)."""
from http import HTTPStatus

from .http_exception import HTTPException


class Conflict(HTTPException):
    """HTTP 409 Conflict exception."""

    def __init__(self, detail: str = "Conflict.") -> None:
        super().__init__(HTTPStatus.CONFLICT, detail=detail)
