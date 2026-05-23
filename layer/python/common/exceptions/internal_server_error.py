"""InternalServerError exception (HTTP 500)."""
from http import HTTPStatus
from .http_exception import HTTPException


class InternalServerError(HTTPException):
    """HTTP 500 Internal Server Error exception."""
    
    def __init__(self, detail: str = "Internal server error.") -> None:
        super().__init__(HTTPStatus.INTERNAL_SERVER_ERROR, detail=detail)