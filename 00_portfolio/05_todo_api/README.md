# 待办事项 API（D042 阶段项目）

一条命令起全栈：docker compose up -d --build
接口文档：http://localhost:8000/docs（截图见 docs/）

## 一次 POST /todos 穿过的十站
curl → uvicorn → request_log 中间件(request-id/计时) → 路由匹配
→ get_current_user(HTTPBearer→decode→查用户) → get_db(Session)
→ Pydantic 校验 TodoIn → 路由函数 → SQLAlchemy INSERT
→ response_model=TodoOut 裁剪(user_id 不出接口) → JSON

## 验证记录
- 注册 201 / 重复 409 / 登录 200
- 建待办 201（无 user_id）/ 无 token 401
- PATCH 200 / DELETE 204
- alice 改 bob 的待办 → 404（不暴露存在性）
- password_hash 为 盐$哈希，len=97，无明文

## 项目结构
config / db / models / schemas / security / deps / middleware / routers
每个文件只干一件事 —— 写代码前先想「这段属于哪个文件」

## 配置
密码不进代码：环境变量 + .env（不进 git）+ .env.example（进 git）
缺配置启动时 raise：JWT_SECRET 为空/短于 32 字符直接炸

## 认证
注册：直接 insert，撞 1062 → 409（不先 select 再 insert）
登录：用户不存在与密码错同一句 401（防枚举）
鉴权：HTTPBearer → decode_token → 查 user；401 三种（没带/无效/过期）

## 越权防护（今天最值钱的三行）
user_id 从 token 取，不从 body 取
所有单条操作都过 _get_own_todo()
越权返回 404，不返回 403（不暴露存在性）

## 打包
COPY requirements.txt 单独一行（分层缓存 40s → 1.8s）
CMD exec 形式、--host 0.0.0.0、不带 --reload
.dockerignore 必须有 .venv/ 和 .env

## compose
app 连 db：host=db，port=3306（不是 3308）
depends_on + condition: service_healthy
docker-entrypoint-initdb.d 只在空数据目录跑一次；down -v 删卷

## 三个地址
Mac 客户端 → 127.0.0.1:3308
app 容器 → db:3306
app 容器连 Mac → host.docker.internal:3307

## 踩坑 
- **pytest 报 `ModuleNotFoundError: No module named 'main'`**     
  原因：测试在 `tests/` 下，`main.py` 在 `app/` 下。      
  修：`PYTHONPATH=app pytest tests/ -v`（或测试文件里 `sys.path.insert`）。

- **page=200 和 page=1 耗时几乎一样**      
  现象：5000 行时 4.8ms vs 5.3ms，看不出深分页问题。      
  原因：数据全在 buffer pool，OFFSET 只多跳 3980 行；`EXPLAIN ANALYZE` 里能看到 `Sort ... limit input to 4000`。      
  结论：页数深时不要 `LIMIT/OFFSET`，用 keyset：`WHERE (created_at,id) < (上一页最后一条)`。