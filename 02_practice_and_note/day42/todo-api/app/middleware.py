# middleware.py
import logging
import time
import uuid

from fastapi import Request

logger = logging.getLogger("todo")


async def request_log(request: Request, call_next):
    rid = request.headers.get("X-Request-ID") or uuid.uuid4().hex[:8]
    start = time.perf_counter()
    response = await call_next(request)          # 路由在这里执行
    cost = (time.perf_counter() - start) * 1000
    response.headers["X-Request-ID"] = rid
    logger.info("%s %s -> %d  %.1fms  rid=%s",
                request.method, request.url.path,
                response.status_code, cost, rid)
    return response