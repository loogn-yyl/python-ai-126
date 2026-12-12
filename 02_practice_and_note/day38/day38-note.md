# D038 docker-compose

## 三层结构
services / volumes / networks
不要写 version（V2 已废弃）

## 五条命令
up -d / ps / logs -f / stop / down
down -v 会删卷（数据不可恢复）
改了代码要 up -d --build

## 三种地址
127.0.0.1            容器自己（连宿主是错的）
host.docker.internal 连宿主上的服务
db（服务名）          连另一个容器，首选

## 端口
ports 只服务于「宿主访问」，容器互访不需要
容器之间用容器内部端口（3306 / 6379），不是 3307 / 6380

## depends_on 不够
depends_on: [db] 只等「启动」，不等「就绪」
要配 healthcheck + condition: service_healthy

## 踩过的坑
1. cache 写了 condition: service_healthy 但 redis 没有 healthcheck → dependency failed to start
2. healthcheck 的 mysqladmin 命令里还留着明文密码 → grep book1234 抓到
3. 项目是 CLI 不是常驻服务 → 需要 app_boot.py 常驻 + 处理 SIGTERM（否则 stop 等 10s）
4. 改代码忘 --build → 容器里还是旧内容
