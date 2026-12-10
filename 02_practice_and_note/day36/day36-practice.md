1. 用一条命令列出「所有已退出的容器」，只要名字和状态两列
`docker ps -a --filter status=exited --format "table {{.Names}}\t{{.Status}}"`
```
NAMES     STATUS
libdb2    Exited (1) 8 minutes ago
```

2. 起一个 nginx 容器，把容器里的 80 映射到宿主 8090，并验证能访问
- `docker run -d --name web2 -p 8090:80 nginx:alpine` →     
  返回 13ddf0e066c9cc73e037445316161de7206450de02aaff35c3a4c7b6b201f606
- `curl -I http://localhost:8090`
```
HTTP/1.1 200 OK
Server: nginx/1.31.10
Date: Thu, 10 Dec 2026 12:06:32 GMT
Content-Type: text/html
Content-Length: 896
Last-Modified: Thu, 19 Nov 2026 19:39:05 GMT
Connection: keep-alive
ETag: "6aff5059-380"
Accept-Ranges: bytes
```

3. 让 web2 的首页换成你自己写的内容，不许删容器重建
`docker exec -it web2 sh -c 'echo "<h1>改了</h1>" > /usr/share/nginx/html/index.html'` → 空输出    
`curl http://localhost:8090` → `<h1>改了</h1>`

4. 停掉 web2，确认它还在；再启动，确认页面还在
- `docker stop web2` → web2
- `docker ps -a --filter name=web2` → 
```
CONTAINER ID   IMAGE          COMMAND                   CREATED         STATUS                      PORTS     NAMES
13ddf0e066c9   nginx:alpine   "/docker-entrypoint.…"   8 minutes ago   Exited (0) 53 seconds ago             web2
```
- `docker start web2` → web2
- `curl http://localhost:8090` → `<h1>改了</h1>`

5. 删掉 web2 和它的镜像，然后统计磁盘上还剩几个镜像
```
docker rm -f web2
docker rmi nginx:alpine
docker images | wc -l
```
```
web2

Untagged: nginx:alpine
Deleted: sha256:7fc0fb4af7bf006aeb31aea88069976060f8f0a0a86b667126742cc17f4e31ae

       3
```

6. 查 libdb 的端口映射，用 inspect 而不是 ps
`docker inspect --format "{{.NetworkSettings.Ports}}" libdb` →    
`map[3306/tcp:[{0.0.0.0 3307} {:: 3307}] 33060/tcp:[]]`

7. 起一个 MySQL 容器，故意不设密码，用 logs 找出原因
```
docker run -d --name broken -p 3309:3306 mysql:8.4
docker ps -a --fiter name= broken
docker logs broken
```
```
25d2617e3d2c5d980fd44500719bee28b7e0a03c4e35b328ab9b35c3a898d231

CONTAINER ID   IMAGE       COMMAND                   CREATED          STATUS                      PORTS     NAMES
25d2617e3d2c   mysql:8.4   "docker-entrypoint.s…"   21 seconds ago   Exited (1) 20 seconds ago             broken

2026-12-10 12:23:56+00:00 [Note] [Entrypoint]: Entrypoint script for MySQL Server 8.4.13.1-1.el9 started.
2026-12-10 12:23:56+00:00 [Note] [Entrypoint]: Switching to dedicated user 'mysql'
2026-12-10 12:23:56+00:00 [Note] [Entrypoint]: Entrypoint script for MySQL Server 8.4.13.1-1.el9 started.
2026-12-10 12:23:56+00:00 [ERROR] [Entrypoint]: Database is uninitialized and password option is not specified
    You need to specify one of the following as an environment variable:
    - MYSQL_ROOT_PASSWORD
    - MYSQL_ALLOW_EMPTY_PASSWORD
    - MYSQL_RANDOM_ROOT_PASSWORD
```

8. 把 D035 的服务连到容器，跑一次完整的五个命令
```
cd ~/python-learn/02_practice_and_note/day35/database-service
source .venv/bin/activate
DB_HOST=127.0.0.1 DB_PORT=3307 DB_PASS=book1234 python main.py seed
DB_HOST=127.0.0.1 DB_PORT=3307 DB_PASS=book1234 python main.py borrow 3 1
DB_HOST=127.0.0.1 DB_PORT=3307 DB_PASS=book1234 python main.py hot
```
```
重建完成：6 家出版社 / 12 本书 / 8 位读者

[缓存失效] 已删除 book:1
借阅成功：loan_id=1  《三体》 剩余库存 3

usage: main.py [-h] {seed,show,borrow,return,top} ...
main.py: error: argument cmd: invalid choice: 'hot' (choose from seed, show, borrow, return, top)
```
