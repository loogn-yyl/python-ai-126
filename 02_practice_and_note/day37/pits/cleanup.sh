# 1) 容器（pit2 的还在跑，pit5 的是已退出，一条 rm -f 都能收）
docker rm -f pit2-local pit2-all pit5-exec pit5-shell 2>/dev/null || true

# 2) 实验镜像
docker rmi \
  d037/pit1-bad:v1 d037/pit1-good:v1 \
  d037/pit3-leak:v1 d037/pit3-leak:v2 \
  d037/pit4-app:1 d037/pit4-app:2 \
  d037/pit5-exec d037/pit5-shell 2>/dev/null || true

# 3) 验证：实验痕迹清零，正式项目毫发无损
docker ps -a --format '{{.Names}}' | grep pit || echo "no pit containers"
docker images --format '{{.Repository}}:{{.Tag}}' | grep 'd037/pit' || echo "no pit images"
docker images library-service          # 0.1 / 0.4 / multi 应该原样
docker ps --filter name=libdb          # libdb 应该还在跑（如果之前没停）