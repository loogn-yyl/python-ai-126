# D037 Dockerfile 与数据卷

## 八条指令
FROM / WORKDIR / COPY / RUN / ENV / EXPOSE / CMD / ENTRYPOINT
- RUN 构建时执行；CMD 容器启动时执行
- EXPOSE 只是文档，映射靠 -p
- 顺序：FROM → ENV → WORKDIR → COPY requirements.txt → RUN pip install → COPY . . → CMD/ENTRYPOINT

## CMD 两种写法
- exec 形式 `CMD ["python", "app.py"]`：PID 1 = python，SIGTERM 能收到，`docker stop` 0.114s，exit 0
- shell 形式 `CMD python app.py`：PID 1 = /bin/sh -c，信号不转发，stop 等 10.174s 后被 SIGKILL，exit 137（128+9）
- 修法：用 exec；必须 shell 时写 `CMD ["sh", "-c", "exec python app.py"]`

## COPY 顺序 / 缓存
- 变得越少的越往上放；改 service.py 后二次 build 0.696s，WORKDIR / COPY requirements / RUN pip 全 CACHED
- 只有 `COPY . .` 重建（DONE 0.0s）
- `docker build --no-cache` 仅排查用

## .dockerignore ≠ .gitignore
- .gitignore 管「不进 Git」，.dockerignore 管「不进构建上下文」
- 本项目排除：.venv/ __pycache__/ *.pyc *.pyo .git/ .gitignore *.db *.sqlite3 .env .DS_Store README.md
- 实测：transferring context 62.08kB → 385B；/app 112K（含 .venv/__pycache__）→ 48K
- .env 实验：目录里有 .env 时 `COPY . .` 仍 CACHED；`ls -a /app` 无 .env；`cat /app/.env` 报 No such file
- `deps-only` 镜像 201MB 不变（它不 COPY 源码，.dockerignore 只影响上下文）

## 数据卷
- 命名卷：`-v libdb_data:/var/lib/mysql`（数据库用）
- 绑定挂载：`-v $(pwd)/config.py:/app/config.py:ro`（配置用，必须绝对路径，:ro 只读）
- 删容器重建后 `t_demo` 两行（1 survive / 2 before rm）都在 → 数据活过删容器
- `docker volume rm` 不可恢复；D038 的 `compose down -v` 连卷删，执行前想三秒

## 容器里连宿主
- `host.docker.internal:端口`；容器里的 127.0.0.1 指容器自己
- 实测：MySQL `-e DB_HOST=host.docker.internal -e DB_PORT=3306`；Redis `-e REDIS_URL=redis://host.docker.internal:6379/0`
- 报错对照：`Unknown database` = 连上了但库不存在；`Connection refused` = 服务/端口不通（Redis 忘传 REDIS_URL 就是 111）

## pits 总结
| # | 坑 | 复现出的证据 | 根因 | 修法 |
| --- | --- | --- | --- | --- |
| 1 | COPY . . 在依赖前 | bad 改一行→2.729s；good →0.468s | 上下文变了，后面所有层（含装依赖）全失效 | 依赖清单先 COPY，源码最后 COPY |
| 2 | 容器里监听 127.0.0.1 | 宿主 56/reset、0.0.0.0→200、容器内 200 | 127.0.0.1 指容器自己，-p 转的是容器 IP | --host 0.0.0.0 |
| 3 | .dockerignore 漏 .env | v1 cat 出密码；v2 无 | 构建上下文是 .gitignore 之外的另一个视野 | 构建前排除 + 重建 + 交付前 ls -a /app 自查 |
| 4 | 没 rebuild / 旧标签 | 改码后仍 v1；老 tag 永远是旧快照 | 镜像不可变，tag 只是指针 | 新 tag 递增，run 写清 tag |
| 5 | shell 形式 CMD | 0.114s/0 vs 10.174s/137 | PID1 是 sh，信号收不到也转不了 | exec 形式，或 sh -c "exec ..." | 

## 踩过的坑
1. ENTRYPOINT 镜像是「固定前缀」：`docker run 镜像 python -c ...` 会拼成 `python main.py python -c ...`，调试用 `--entrypoint python`
2. `CREATE TABLE IF NOT EXISTS` 不改旧表结构；旧 t_demo 的 note varchar(20) → `ERROR 1406 Data too long`
3. 宿主没有 library_service 库（只有 bookloop），练习 8 建库 + seed 后跑通

## 验收结果
- [x] docker images library-service：0.1 / 0.4 / 0.5 / 1.0 / multi 均 273MB（基础 204MB，只大 69MB）
- [x] 改源码二次 build：0.3s 构建 / 0.641s 总耗时，多行 CACHED
- [x] /app 无 .env、无 .venv
- [x] 删容器重建后 t_demo 仍在
- [x] 笔记写清 exec/shell 区别 + 数据库必须挂卷的原因

## 踩坑总结
| # | 坑 | 复现出的证据 | 根因 | 修法 |
| --- | --- | --- | --- | --- |
| 1 | COPY . . 在依赖前 | bad 改一行→2.729s；good →0.468s | 上下文变了，后面所有层（含装依赖）全失效 | 依赖清单先 COPY，源码最后 COPY |
| 2 | 容器里监听 127.0.0.1 | 宿主 56/reset、0.0.0.0→200、容器内 200 | 127.0.0.1 指容器自己，-p 转的是容器 IP | --host 0.0.0.0 |
| 3 | .dockerignore 漏 .env | v1 cat 出密码；v2 无 | 构建上下文是 .gitignore 之外的另一个视野 | 构建前排除 + 重建 + 交付前 ls -a /app 自查 |
| 4 | 没 rebuild / 旧标签 | 改码后仍 v1；老 tag 永远是旧快照 | 镜像不可变，tag 只是指针 | 新 tag 递增，run 写清 tag |
| 5 | shell 形式 CMD | 0.114s/0 vs 10.174s/137 | PID1 是 sh，信号收不到也转不了 | exec 形式，或 sh -c "exec ..." | 