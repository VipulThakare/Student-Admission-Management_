import logging

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError

logger = logging.getLogger(__name__)


class StudentNotFoundError(Exception):
    def __init__(self, student_id: int) -> None:
        self.student_id = student_id
        super().__init__(f"Student with id {student_id} was not found.")


class DuplicateEmailError(Exception):
    def __init__(self, email: str) -> None:
        self.email = email
        super().__init__(f"A student with email '{email}' already exists.")


def _error_response(
    status_code: int,
    error: str,
    message: str,
    details: object = None,
) -> JSONResponse:
    return JSONResponse(
        status_code=status_code,
        content={
            "error": error,
            "message": message,
            "details": details,
        },
    )


async def student_not_found_handler(
    _request: Request,
    exc: StudentNotFoundError,
) -> JSONResponse:
    return _error_response(
        status_code=status.HTTP_404_NOT_FOUND,
        error="not_found",
        message=str(exc),
    )


async def duplicate_email_handler(
    _request: Request,
    exc: DuplicateEmailError,
) -> JSONResponse:
    return _error_response(
        status_code=status.HTTP_409_CONFLICT,
        error="duplicate_email",
        message=str(exc),
    )


async def integrity_error_handler(
    _request: Request,
    exc: IntegrityError,
) -> JSONResponse:
    logger.warning("Database integrity error encountered: %s", exc)
    return _error_response(
        status_code=status.HTTP_409_CONFLICT,
        error="database_conflict",
        message="The request conflicts with an existing database constraint.",
    )


async def validation_error_handler(
    _request: Request,
    exc: RequestValidationError,
) -> JSONResponse:
    formatted_errors = [
        {
            "field": ".".join(str(part) for part in err["loc"] if part != "body"),
            "message": err["msg"],
        }
        for err in exc.errors()
    ]
    return _error_response(
        status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
        error="validation_error",
        message="Request validation failed.",
        details=formatted_errors,
    )


async def unhandled_exception_handler(
    _request: Request,
    exc: Exception,
) -> JSONResponse:
    logger.exception("Unhandled server error: %s", exc)
    return _error_response(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        error="internal_server_error",
        message="An unexpected internal error occurred.",
    )


def register_exception_handlers(app: FastAPI) -> None:
    app.add_exception_handler(StudentNotFoundError, student_not_found_handler)
    app.add_exception_handler(DuplicateEmailError, duplicate_email_handler)
    app.add_exception_handler(IntegrityError, integrity_error_handler)
    app.add_exception_handler(RequestValidationError, validation_error_handler)
    app.add_exception_handler(Exception, unhandled_exception_handler)