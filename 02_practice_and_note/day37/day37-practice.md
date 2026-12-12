## 1. 给 D035 的项目写一个最小的 Dockerfile，只装依赖、不复制源码
- Dockerfile.deps 的内容：
```
FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
```
- 验证：
```
time docker build -f Dockerfile.deps -t deps-only:1 .
docker images deps-only --format 'table {{.Repository}}\t{{.Tag}}\t{{.ID}}\t{{.Size}}'
docker image history deps-only:1
docker run --rm deps-only:1 python -c "import pymysql, sqlalchemy, cryptography, redis; print('deps ok');"
```
- 结果：
依赖装的上
```
[+] Building 12.7s (9/9) FINISHED
...
 => [4/4] RUN pip install --no-cache-dir -r requirements.txt                                                      11.2s
...
docker build -f Dockerfile.deps -t deps-only:1 .  0.11s user 0.12s system 1% cpu 13.126 total
```
镜像大小 286 MB
```
REPOSITORY   TAG       IMAGE ID       SIZE
deps-only    1         5a93e04c3152   286MB
```
依赖大小 65 MB
```
IMAGE          CREATED          CREATED BY                                       SIZE      COMMENT
5a93e04c3152   31 seconds ago   RUN /bin/sh -c pip install --no-cache-dir -r…   65MB      buildkit.dockerfile.v0
```
import 自检，四个依赖都可导入
```
deps ok
```

## 2. 构建它，看体积；再加上 .dockerignore 前后各比一次
- 先确认现状：
```
ls -la
cat .dockerignore 2>/dev/null || echo "（当前没有 .dockerignore）"
```
结果：（当前没有 .dockerignore）
- 基线 → 加 .dockerignore → 再测
```
# ① 基线（当前无 .dockerignore）：记录 context
docker build --progress=plain -f Dockerfile.deps -t deps-only:1 . 2>&1 | grep -E "transferring context|FINISHED"
docker images deps-only --format 'table {{.Repository}}\t{{.Tag}}\t{{.Size}}'

# ② 建 .dockerignore
cat > .dockerignore <<'EOF'
__pycache__/
*.pyc
.env
*.db
.venv/
.DS_Store
EOF

# ③ 再 build，对比 context
docker build --progress=plain -f Dockerfile.deps -t deps-only:2 . 2>&1 | grep -E "transferring context|FINISHED"
docker images deps-only --format 'table {{.Repository}}\t{{.Tag}}\t{{.Size}}'
```
- 对比 `COPY . . ` 的镜像
```
# 真正的对比实验：COPY . . 的临时镜像
cat > Dockerfile.ctx <<'EOF'
FROM python:3.12-slim
WORKDIR /app
COPY . .
EOF

# ① 无 .dockerignore 的版本
mv .dockerignore .dockerignore.bak
docker build --progress=plain -f Dockerfile.ctx -t ctx-test:before . 2>&1 | grep -E "transferring context|FINISHED"
docker run --rm ctx-test:before sh -c 'du -sh /app; ls -a /app'
mv .dockerignore.bak .dockerignore  

# ② 有 .dockerignore 的版本
docker build --progress=plain -f Dockerfile.ctx -t ctx-test:after . 2>&1 | grep -E "transferring context|FINISHED"
docker run --rm ctx-test:after sh -c 'du -sh /app; ls -a /app'

docker images ctx-test --format 'table {{.Repository}}\t{{.Tag}}\t{{.Size}}'
```
- 结果：
| 对比项 | 无 .dockerignore | 有 .dockerignore |
| --- | --- | --- |
| deps-only 镜像 | 286MB | 286MB（不变） |
| ctx-test 镜像 | 201MB | 201MB（差异 < 1MB 显示不出） |
| COPY . . 后 /app | 112K，含 .venv/.DS_Store/__pycache__/.dockerignore.bak | 48K，只剩源码 |
| transferring context | 62.08kB | 385B |
- 收尾清理：
```
docker rmi ctx-test:before ctx-test:after
rm -f Dockerfile.ctx
```

## 3. 改一行 service.py，连续 build 两次，比较第二次的耗时与 CACHED 数
本练习在 D037 进行
```
# 第一次：记录耗时 + CACHED 数
time docker build --progress=plain -t t:1 . 2>&1 | tee /tmp/ex3-1.log | tail -6
grep -c CACHED /tmp/ex3-1.log

# 改一行源码（加注释）
echo "# exercise 3 $(date)" >> service.py

# 第二次
time docker build --progress=plain -t t:2 . 2>&1 | tee /tmp/ex3-2.log | tail -6
grep -c CACHED /tmp/ex3-2.log
```
```
docker build --progress=plain -t t:1 . 2>&1  0.08s user 0.09s system 23% cpu 0.733 total
tee /tmp/ex3-1.log  0.00s user 0.00s system 0% cpu 0.731 total
tail -6  0.00s user 0.00s system 0% cpu 0.730 total
3

docker build --progress=plain -t t:2 . 2>&1  0.08s user 0.09s system 24% cpu 0.696 total
tee /tmp/ex3-2.log  0.00s user 0.00s system 0% cpu 0.695 total
tail -6  0.00s user 0.00s system 0% cpu 0.694 total
3
```
结论：Dockerfile 顺序决定缓存粒度——把「变的少的东西」（依赖清单）放上层、把「变得多的东西」（源码）放下层，改一行代码只废掉 COPY . . 之后的层，pip 那 20 秒永远不会重跑。

## 4. 用 exec 形式写 CMD，验证 docker stop 是秒级     
见 pit5   

| 形式 | PID1 | docker stop 耗时 | 退出码 | 日志 |
| --- | --- | --- | --- | --- |
| exec CMD ["python","app.py"] | python | 0.114s | 0 | 有 got SIGTERM |
| shell CMD python app.py | sh | 10.174s | 137 | 只有 running |

## 5. 起一个挂命名卷的 MySQL，验证删容器后数据还在
```
# 1) 建表 + 写一条带时间的数据
docker exec libdb mysql -uroot -pbook1234 -e "
USE library_service;
ALTER TABLE t_demo MODIFY note VARCHAR(200);
INSERT INTO t_demo(id, note) VALUES (2, CONCAT('before rm', NOW()));
SELECT * FROM t_demo;"

# 2) 删掉容器
docker rm -f libdb
docker volume ls | grep libdb_data
docker ps -a --filter name=libdb

# 3) 用完全相同的参数重建
docker run -d --name libdb -p 3307:3306 \
  -e MYSQL_ROOT_PASSWORD=book1234 \
  -v libdb_data:/var/lib/mysql \
  mysql:8.4

# 4) 等就绪
until docker exec libdb mysqladmin ping -uroot -pbook1234 --silent 2>/dev/null; do
  echo "waiting..."; sleep 2
done
echo "mysql is up"

# 5) 验证数据还在
docker exec libdb mysql -uroot -pbook1234 -e "USE library_service; SELECT * FROM t_demo;"
```
```
# 1)
id	note
1	survive
2	before rm2026-12-11 16:31:05
# 2)
libdb
local     libdb_data
CONTAINER ID   IMAGE     COMMAND   CREATED   STATUS    PORTS     NAMES
# 3)
76dd042b07dd2589c1193a50d971288e7db1a060d80adf45227f02d602186815
# 4)
mysqld is alive
mysql is up
# 5)
id	note
1	survive
2	before rm2026-12-11 16:31:05
```

## 6. 用绑定挂载把本地的 config.py 塞进容器，改一次看生效
```
# A. 镜像内原配置（不挂载）
docker run --rm --entrypoint python library-service:0.4 \
  -c "import config; print('DB_PORT=', config.DB_PORT, 'DB_HOST=', config.DB_HOST, 'DB_PASS=', config.DB_PASS)"
  
# B. 挂载同一个 config.py（内容相同，结果应和 A 完全一样）
docker run --rm --entrypoint python -v $(pwd)/config.py:/app/config.py:ro library-service:0.4 \
  -c "import config; print('DB_PORT=', config.DB_PORT, 'DB_HOST=', config.DB_HOST, 'DB_PASS=', config.DB_PASS)"

# C. 挂载 + -e DB_PORT=1（看谁赢）
docker run --rm --entrypoint python -v $(pwd)/config.py:/app/config.py:ro -e DB_PORT=1 library-service:0.4 \
  -c "import config; print('DB_PORT=', config.DB_PORT)"

# 改文件立即生效
cp config.py config_demo.py
echo 'DB_PORT = 9999' >> config_demo.py

docker run --rm --entrypoint python -v $(pwd)/config_demo.py:/app/config.py:ro \
  library-service:0.4 -c "import config; print(config.DB_PORT)"

rm config_demo.py
```
```
DB_PORT= 3306 DB_HOST= 127.0.0.1 DB_PASS= 你的密码
DB_PORT= 3306 DB_HOST= 127.0.0.1 DB_PASS= 你的密码
DB_PORT= 1
9999
```

## 7. 验证 .env 没有被复制进镜像
```
printf 'DB_PASS=secret123\n' > .env

docker build -t library-service:0.5 .
docker run --rm --entrypoint ls library-service:0.5 -a /app
docker run --rm --entrypoint cat library-service:0.5 /app/.env

rm .env
```
```
[+] Building 0.2s (10/10) FINISHED                                                                      docker:orbstack
...
.
..
.dockerignore
Dockerfile
Dockerfile.multi
cache.py
config.py
db.py
main.py
models.py
requirements.txt
service.py
cat: /app/.env: No such file or directory
```

## 8. 把整个 D035 项目打成镜像，用 host.docker.internal 连宿主 MySQL 跑通 show
（本节所有 `3306` 都是宿主 Homebrew MySQL，库是本节那条 CREATE DATABASE 手建的；练习 5 的 libdb 占宿主 `3307`，里面也有一份 `library_service`——两套实例，看端口认人）
- 确认宿主服务在跑：
```
mysqladmin ping -h 127.0.0.1 -P 3306 -uroot -p
redis-cli ping
```
```
mysqld is alive
PONG
```

- 看宿主有哪些库：
`mysql -h 127.0.0.1 -P 3306 -uroot -p -e "SHOW DATABASES;"`
```
+--------------------+
| Database           |
+--------------------+
| bookloop           |
| information_schema |
| mysql              |
| performance_schema |
| sys                |
+--------------------+
```

- 建 library_service 再 seed:
```
mysql -h 127.0.0.1 -P 3306 -uroot -p \
  -e "CREATE DATABASE IF NOT EXISTS library_service CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;"

docker run --rm \
  -e DB_HOST=host.docker.internal -e DB_PORT=3306 \
  -e DB_PASS='本机 MySQL 密码' -e DB_NAME=library_service \
  -e REDIS_URL=redis://host.docker.internal:6379/0 \
  library-service:1.0 seed

docker run --rm \
  -e DB_HOST=host.docker.internal -e DB_PORT=3306 \
  -e DB_PASS='本机 MySQL 密码' -e DB_NAME=library_service \
  -e REDIS_URL=redis://host.docker.internal:6379/0 \
  library-service:1.0 show 1
```
重建完成：6 家出版社 / 12 本书 / 8 位读者
[缓存未命中] 从数据库读 book:1，写入 TTL=348s
《三体》 刘慈欣  库存 4  定价 23.00  出版社 重庆出版社
