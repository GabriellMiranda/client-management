"""
Base HTTP exception classes.

Classes base de exceções HTTP.
"""
from http import HTTPStatus
from typing import Optional, Union


class HTTPException(Exception):
    """
    Base exception for HTTP errors.
    
    Exceção base para erros HTTP.
    """
    
    def __init__(
        self,
        status_code: Union[HTTPStatus, int],
        detail: Optional[str] = None,
    ) -> None:
        """
        Initialize HTTPException.
        
        Args:
            status_code: HTTP status code (HTTPStatus or int)
            detail: Optional error detail message
        """
        self._status_code = status_code
        self._detail = detail
        super().__init__(detail)

    def __str__(self) -> str:
        """String representation."""
        class_name = self.__class__.__name__
        return (
            f"{class_name}(status_code={self.status_code}, detail={self._detail!r})"
        )

    @property
    def status_code(self) -> int:
        """Get HTTP status code as integer."""
        if isinstance(self._status_code, HTTPStatus):
            return self._status_code.value
        return self._status_code

    @property
    def detail(self) -> Optional[str]:
        """Get error detail message."""
        return self._detail