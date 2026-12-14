# middleware.py
import logging
import time
import uuid
from fastapi import FastAPI, Request

# 打 stdout，容器里 docker logs 能收走；不再写 access.log 文件
logging.basicConfig(level=logging.INFO, 
                    format="%(asctime)s %(levelname)s %(message)s")

# @app.middleware("http")
# async def log_requests(request: Request, call_next):
#     t0 = time.perf_counter()
#     response = await call_next(request)
#     cost = (time.perf_counter() - t0) * 1000
#     print(f"{request.method:6} {request.url.path:24} "
#           f"{response.status_code}  {cost:6.1f} ms")
#     return response

async def add_request_id(request: Request, call_next):
    rid = request.headers.get("X-Request-ID") or uuid.uuid4().hex[:8]
    t0 = time.perf_counter()
    response = await call_next(request)
    response.headers["X-Request-ID"] = rid
    cost = (time.perf_counter() - t0) * 1000
    # print(f"[{rid}] {request.method} {request.url.path} "
    #       f"{response.status_code} {cost:.1f} ms")
    logging.info("[%s] %s %s %s %.1fms", rid, request.method,
                 request.url.path, response.status_code, cost)
    return response

async def safe_log(request: Request, call_next):
    try:
        response = await call_next(request)
    except Exception as e:
        logging.error("[500] %s: %s", request.url.path, e)
        raise
    return response

def setup_middlewares(app: FastAPI):
    app.middleware("http")(add_request_id)
    app.middleware("http")(safe_log)
