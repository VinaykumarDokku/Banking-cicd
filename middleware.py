import time
import uuid

from fastapi import Request

from logging_config import logger


async def request_logging_middleware(request: Request, call_next):
    request_id = str(uuid.uuid4())
    start_time = time.perf_counter()

    request.state.request_id = request_id

    try:
        response = await call_next(request)
    except Exception:
        logger.error(
            "Request failed",
            extra={
                "request_id": request_id,
                "method": request.method,
                "status_code": 500,
                "duration_ms": round((time.perf_counter() - start_time) * 1000, 2),
            },
        )
        raise

    duration_ms = round((time.perf_counter() - start_time) * 1000, 2)

    route = request.scope.get("route")

    logger.info(
        "Request completed",
        extra={
            "request_id": request_id,
            "method": request.method,
            "path": getattr(route, "path", "unmatched"),
            "status_code": response.status_code,
            "duration_ms": duration_ms,
        },
    )

    response.headers["X-Request-ID"] = request_id
    response.headers["X-Process-Time"] = str(duration_ms)

    return response
