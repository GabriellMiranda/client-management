"""NotFound exception (HTTP 404)."""
from http import HTTPStatus

from .http_exception import HTTPException


class NotFound(HTTPException):
    """HTTP 404 Not Found exception."""

    def __init__(self, detail: str = "Not Found.") -> None:
        super().__init__(HTTPStatus.NOT_FOUND, detail=detail)
