from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from exceptions import (
    AuthenticationError,
    EmailTakenError,
    InvalidCredentials,
    TaskError,
    TaskNotFoundError,
    TooManyAttemptsError,
)


async def task_error(request: Request, exc: TaskError):
    return JSONResponse(status_code=400, content={"detail": str(exc)})


async def task_not_found(request: Request, exc: TaskNotFoundError) -> JSONResponse:
    return JSONResponse(status_code=404, content={"detail": str(exc)})


async def validation_error(request: Request, exc: RequestValidationError):
    first = exc.errors()[0]
    field = ".".join(str(p) for p in first["loc"] if p not in ("body", "query"))
    return JSONResponse(status_code=422, content={"detail": f"{field}: {first['msg']}"})


async def authentication_error(
    request: Request, exc: AuthenticationError
) -> JSONResponse:
    return JSONResponse(status_code=400, content={"detail": str(exc)})


async def duplicate_email(request: Request, exc: EmailTakenError) -> JSONResponse:
    return JSONResponse(status_code=409, content={"detail": str(exc)})


async def invalid_credentials(
    request: Request, exc: InvalidCredentials
) -> JSONResponse:
    return JSONResponse(status_code=401, content={"detail": str(exc)})


async def too_many_attempts(
    request: Request, exc: TooManyAttemptsError
) -> JSONResponse:
    return JSONResponse(status_code=429, content={"detail": str(exc)})


def register_handlers(app: FastAPI) -> None:
    app.add_exception_handler(TaskNotFoundError, task_not_found)
    app.add_exception_handler(TaskError, task_error)
    app.add_exception_handler(RequestValidationError, validation_error)
    app.add_exception_handler(AuthenticationError, authentication_error)
    app.add_exception_handler(EmailTakenError, duplicate_email)
    app.add_exception_handler(InvalidCredentials, invalid_credentials)
    app.add_exception_handler(TooManyAttemptsError, too_many_attempts)
