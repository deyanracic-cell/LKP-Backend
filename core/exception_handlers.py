from typing import List

from fastapi import FastAPI
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from starlette import status
from starlette.exceptions import HTTPException
from starlette.requests import Request
from starlette.responses import JSONResponse

from core.base.schemas.responses import ErrorResponseData

# обработчики для не отловленных исключений приложения

REQUEST_VALIDATION_ERROR_MSG_TEMPLATE = "{msg}"
REQUEST_VALIDATION_ERROR_LOC_MSG_TEMPLATE = "{loc}: {msg}"


async def request_validation_error_handler(request: Request, exc: RequestValidationError):
    messages: List[str] = []
    for error in exc.errors():
        if "loc" in error and "msg" in error:
            if isinstance(error["loc"], (list, tuple)):
                loc = ".".join(map(str, error["loc"]))
            else:
                loc = error["loc"]

            messages.append(REQUEST_VALIDATION_ERROR_LOC_MSG_TEMPLATE.format(loc=loc, msg=error["msg"]))
        elif "msg" in error:
            messages.append(REQUEST_VALIDATION_ERROR_MSG_TEMPLATE.format(msg=error["msg"]))
        else:
            messages.append(str(error))

    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content=jsonable_encoder(ErrorResponseData(result_сode=1, messages=messages)),
    )


async def value_error_handler(request: Request, exc: ValueError):
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content=jsonable_encoder(ErrorResponseData(result_сode=1, messages=[f"{exc}"])),
    )


async def http_exception_handler(request: Request, exc: HTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content=jsonable_encoder(ErrorResponseData(result_сode=1, messages=[exc.detail])),
    )


EXCEPTION_HANDLERS = [
    dict(exc_class_or_status_code=RequestValidationError, handler=request_validation_error_handler),
    dict(exc_class_or_status_code=ValueError, handler=value_error_handler),
    dict(exc_class_or_status_code=HTTPException, handler=http_exception_handler),
]


def add_all_exception_handlers(
        app: FastAPI,
) -> None:
    """Добавить все обработчики исключений в приложение"""
    for exception_handler_params in EXCEPTION_HANDLERS:
        app.add_exception_handler(**exception_handler_params)
