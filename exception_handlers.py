from datetime import datetime, timezone

from fastapi import Request
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError


async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError
):
    return JSONResponse(
        status_code=422,
        content={
            "statusCode": 422,
            "message": "Validation error",
            "data": None,
            "error": exc.errors(),
            "timestamp": datetime.now(
                timezone.utc
            ).isoformat(),
            "path": request.url.path
        }
    )


async def general_exception_handler(
    request: Request,
    exc: Exception
):
    return JSONResponse(
        status_code=500,
        content={
            "statusCode": 500,
            "message": "Internal server error",
            "data": None,
            "error": str(exc),
            "timestamp": datetime.now(
                timezone.utc
            ).isoformat(),
            "path": request.url.path
        }
    )