# D036 Docker 原理与容器

## 容器启动命令
- open -a OrbStack 启动 OrbStack（或者用 `open /Applications/OrbStack.app`）
- 若无法启动，依次检查
`ls -d ls -d /Applications/OrbStack.app` → /Applications/OrbStack.app = 有输出，装了 OrbStack  
`pgrep -x OrbStack` → 有输出 = 正在跑
`docker context ls` →  * 号一行是当前上下文，如果显示 orbstack，说明 CLI 配置正确

## 一条命令的形状
docker <动词> <选项> <镜像> [容器里跑的命令]
- 容器 = 镜像 + 前台跑着的一条命令，命令结束容器结束
- 所以 nginx 必须 daemon off

| 词 | 是什么 | 类比 |
| --- | --- | --- |
| 镜像 | 只读模板，分层 | 类 |
| 容器 | 镜像 + 可写层 + 一个进程 | 对象 |
| 仓库 | 存镜像的地方 | GitHub |

## 六条命令
ps / ps -a / logs -f / stop / start / rm / rmi / exec -it

## 端口映射
-p 宿主端口:容器端口     
本机 3306 被 Homebrew MySQL 占 → 容器用 3307      
本机 6379 被 Redis 占 → 容器用 6380

## 今天的两个容器
libdb    → 127.0.0.1:3307，root/book1234，库 library_service        
libcache → 127.0.0.1:6380

## 踩过的坑
1. 没设 MYSQL_ROOT_PASSWORD，容器直接 Exited(1)。docker ps 里看不到，得 docker ps -a + docker logs 才查到原因——报错原文把三个可选变量全列出来了
2. -p 3306:3306 不报端口冲突，却连错了实例：127.0.0.1:3306 是 Homebrew MySQL 26.10.0，192.168.10.114:3306 才是容器的 8.4.13。最具体绑定优先，所以不冲突。教材用 3307 就是为了消除这个歧义
3. docker rmi nginx:alpine 报 conflict：容器 2b937200ea3a 还在引用这个镜像。先 docker rm -f 掉那个容器再 rmi；rmi -f 只删 tag，两码事

## 必须记住的一句
容器一删，可写层就没了。要留数据，必须挂卷。