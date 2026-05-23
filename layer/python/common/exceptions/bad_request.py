"""BadRequest exception (HTTP 400)."""
from http import HTTPStatus

from .http_exception import HTTPException


class BadRequest(HTTPException):
    """HTTP 400 Bad Request exception."""

    def __init__(self, detail: str = "Bad request.") -> None:
        super().__init__(HTTPStatus.BAD_REQUEST, detail=detail)
