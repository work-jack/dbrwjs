from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse


class NotFoundException(Exception):
    def __init__(self, message: str = "리소스를 찾을 수 없습니다."):
        self.message = message


class ForbiddenException(Exception):
    def __init__(self, message: str = "접근 권한이 없습니다."):
        self.message = message


class ConflictException(Exception):
    def __init__(self, message: str = "이미 존재하는 리소스입니다."):
        self.message = message


class BadRequestException(Exception):
    def __init__(self, message: str = "잘못된 요청입니다."):
        self.message = message


def _error_response(status_code: int, code: str, message: str) -> JSONResponse:
    return JSONResponse(
        status_code=status_code,
        content={
            "success": False,
            "error": {
                "code": code,
                "message": message,
            },
        },
    )


def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(NotFoundException)
    async def not_found_handler(_request: Request, exc: NotFoundException) -> JSONResponse:
        return _error_response(404, "NOT_FOUND", exc.message)

    @app.exception_handler(ForbiddenException)
    async def forbidden_handler(_request: Request, exc: ForbiddenException) -> JSONResponse:
        return _error_response(403, "FORBIDDEN", exc.message)

    @app.exception_handler(ConflictException)
    async def conflict_handler(_request: Request, exc: ConflictException) -> JSONResponse:
        return _error_response(409, "CONFLICT", exc.message)

    @app.exception_handler(BadRequestException)
    async def bad_request_handler(_request: Request, exc: BadRequestException) -> JSONResponse:
        return _error_response(400, "BAD_REQUEST", exc.message)
