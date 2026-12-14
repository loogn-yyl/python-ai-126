# D040 依赖注入与分层

## 依赖注入一句话
参数不由自己造，由调用方给 ——     
db: Session = Depends(get_db)

## get_db 三段
准备（SessionLocal）→ yield 交给路由 → finally close     
用 yield 不用 return，因为要「用完还能回来」

## 依赖缓存
同一请求内同一依赖只执行一次 → 一个请求一个 session    
（日志里只有一对 [session] open/close）

## 分层
api.py 只组装 / routers 路由 / service 业务 / schemas 模型 / deps 依赖 / middleware 横切 / errors 异常映射     
prefix 不带尾斜杠，根路径写 ""；tags 让 /docs 分组

## 中间件
@app.middleware("http") 必须 async def     
call_next 前进入、后返回；后注册的最外层     
用途：日志、耗时、请求 ID、CORS    
必须 return response；异常处理完要 raise    

## 中间件 vs 依赖
每个请求都要做 → 中间件；声明了才用 → 依赖     
Depends 管「这个接口需要什么」；中间件管「所有请求统一做什么」

## 踩过的坑
1. 依赖里的参数名必须和路径占位符一字不差 → 名字对不上就退化成 query 参数，     
   /readers/1/loans 报 422 query.reader_id Field required；只加 Path(...) 不改名仍 422（loc 变 path.rid）→ 名字对齐之后，Path(..., ge=1) 才用来加约束
2. get_db 忘 finally → 连接泄漏，异常请求攒够会耗尽连接池
3. 中间件误写 request.status_code → AttributeError；漏 return response → TypeError
4. 中文直接拼 URL → uvicorn 400 Invalid HTTP request received；用 curl -G --data-urlencode
5. 真实 book 表 author/price/category/publisher_id NOT NULL，
   第一版 POST 只有 title/stock → IntegrityError 1048
6. 依赖参数不写类型注解 → 能跑但 IDE 不补全
7. logging 写文件终端看不到；容器里日志要打 stdout
