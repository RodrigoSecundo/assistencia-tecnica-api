from fastapi import status


class AppException(Exception):
    def __init__(self, status_code: int, detail: str, errors: list[dict] | None = None) -> None:
        self.status_code = status_code
        self.detail = detail
        self.errors = errors or []
        super().__init__(detail)


class NotFoundException(AppException):
    def __init__(self, detail: str = "Recurso não encontrado") -> None:
        super().__init__(status.HTTP_404_NOT_FOUND, detail)


class ForbiddenException(AppException):
    def __init__(self, detail: str = "Acesso negado") -> None:
        super().__init__(status.HTTP_403_FORBIDDEN, detail)


class UnauthorizedException(AppException):
    def __init__(self, detail: str = "Não autenticado") -> None:
        super().__init__(status.HTTP_401_UNAUTHORIZED, detail)


class BadRequestException(AppException):
    def __init__(self, detail: str = "Requisição inválida") -> None:
        super().__init__(status.HTTP_400_BAD_REQUEST, detail)
