1. 写出只有 db 和 cache 的 compose.yaml，up 起来，确认两个容器在同一网络
   `docker network inspect database-service_default | grep -A3 libdb`
   输出：
   ```
                "Name": "libdb",
                "EndpointID": "061fb1cc601b34446d7df193943190daebe13b91f5c5e0ad5fea615fed1b908f",
                "MacAddress": "6e:d3:94:9c:6b:7e",
                "IPv4Address": "192.168.97.2/24",
    ```

2. 进 db 容器，ping 一下 cache 这个主机名
   `docker compose exec db bash -c "getent hosts cache"`
   输出：192.168.97.3    cache

3. 加上 app 服务（build: .），但先不写 depends_on，看它报什么错
   - 先复制：`cp compose.yaml compose.yaml.bak`     
     手动注释掉 depends_on
   - 重建：
   ```
   docker compose down
   docker compose up -d
   docker compose logs app | tail -5
   docker compose ps -a
   ```
   报错：libapp  | [boot] db connected failed: (2003, "Can't connect to MySQL server on 'db' ([Errno 111] Connection refused)")
   ```
   NAME       IMAGE                  COMMAND                   SERVICE   CREATED              STATUS                          PORTS
   libapp     database-service-app   "python app_boot.py"      app       About a minute ago   Exited (1) About a minute ago
   ```
   - 恢复：
   ```
   mv compose.yaml.bak compose.yaml
   docker compose down
   docker compose up -d --build app
   docker compose logs app --tail 3
   docker compose ps
   ```
   libapp  | [boot] connecting to db:3306/library_service ...   
   libapp  | [boot] db connected, app ready

4. 补上 healthcheck 和 condition: service_healthy，验证顺序正确
   ```
   docker compose down
   docker compose up -d
   docker compose logs --timestamps db app | grep -E "ready for connections|\[boot\]"
   docker compose logs --timestamps app | head -3
   ```
   结果：
   ```
   libdb  | 2026-12-12T08:26:57.573645530Z 2026-12-12T08:26:57.573595Z 0 [System] [MY-011323] [Server] X Plugin ready for connections. Bind-address: '::' port: 33060, socket: /var/run/mysqld/mysqlx.sock
   libdb  | 2026-12-12T08:26:57.573804113Z 2026-12-12T08:26:57.573627Z 0 [System] [MY-010931] [Server] /usr/sbin/mysqld: ready for connections. Version: '8.4.13'  socket: '/var/run/mysqld/mysqld.sock'  port: 3306  MySQL Community Server - GPL.

   libapp  | 2026-12-12T08:27:02.837308577Z [boot] connecting to db:3306/library_service ...
   libapp  | 2026-12-12T08:27:02.846149060Z [boot] db connected, app ready
   ```
   app 08:27:02.84 比 db 08:26:57.57 晚 5.3 秒

5. 把密码挪到 .env，确认 compose 里不再有明文
   ```
   cat .env
   grep -n "book1234" compose.yaml
   grep -n "PASSWORD" compose.yaml
   docker compose config --quiet
   ```
   ```
   MYSQL_ROOT_PASSWORD=book1234
   DB_PASSWORD=book1234
   9:      MYSQL_ROOT_PASSWORD: ${DB_PASSWORD:?必须在 .env 里设置 DB_PASSWORD}
   14:      test: ["CMD", "mysqladmin", "ping", "-h", "127.0.0.1", "-uroot", "-p${DB_PASSWORD:?必须在 .env 里设置 DB_PASSWORD}"]
   33:      DB_PASS: ${DB_PASSWORD:?必须在 .env 里设置 DB_PASSWORD}
   ```

6. 用 docker compose exec 在 app 里跑一次 show，不重新起容器
   `docker compose exec app python main.py seed`      
   重建完成：6 家出版社 / 12 本书 / 8 位读者       
   `docker compose exec app python main.py show 1`       
   [缓存未命中] 从数据库读 book:1，写入 TTL=348s      
   《三体》 刘慈欣  库存 4  定价 23.00  出版社 重庆出版社

7. 删掉 db 的 ports 映射，证明容器之间照样能连
   - 手动注释：
   先复制 `cp compose.yaml compose.yaml.bak`     
   再手动注释 db 下 ports: 和 - "3307:3306" 两行
   - 重建：
   ```
   docker compose up -d
   docker compose ps
   docker compose exec app python main.py show 1
   ```
   - 恢复：
   ```
   mv compose.yaml.bak compose.yaml
   docker compose up -d
   ```
   - 输出：
   ```
   [+] up 3/3
    ✔ Container libcache Running                                                                                       0.0s
    ✔ Container libapp   Running                                                                                       0.0s
    ✔ Container libdb    Healthy                                                                                       7.3s
      
    NAME       IMAGE                  COMMAND                   SERVICE   CREATED          STATUS                    PORTS
    libapp     database-service-app   "python app_boot.py"      app       10 minutes ago   Up 9 minutes              0.0.0.0:8000->8000/tcp, [::]:8000->8000/tcp
    libcache   redis:7-alpine         "docker-entrypoint.s…"   cache     10 minutes ago   Up 10 minutes             0.0.0.0:6380->6379/tcp, [::]:6380->6379/tcp
    libdb      mysql:8.4              "docker-entrypoint.s…"   db        16 seconds ago   Up 14 seconds (healthy)   3306/tcp, 33060/tcp
      
    [缓存未命中] 从数据库读 book:1，写入 TTL=322s
    《三体》 刘慈欣  库存 4  定价 23.00  出版社 重庆出版社

    [+] up 3/3
     ✔ Container libcache Running                                                                                       0.0s
     ✔ Container libapp   Running                                                                                       0.0s
     ✔ Container libdb    Healthy                                                                                       6.7s
   ```
   - 结论：
   libdb 的 PORTS 只剩 3306/tcp, 33060/tcp（没有 0.0.0.0:3307->3306 宿主映射）；    
   docker compose exec app python main.py show 1 照样输出《三体》——容器互访走内部网络，不依赖端口映射。

8. 完整走一遍「改代码 → 重建 → 重启」的循环
   - 改代码：`echo "# v2" >> service.py`
   - 重建（加--build）：`docker compose up -d --build app`       
   验证：
   ```
   docker compose exec app grep -n "v2" service.py 
   docker compose logs --tail 5 app
   ```
   ```
   158:# v2
   libapp  | [boot] connecting to db:3306/library_service ...
   libapp  | [boot] db connected, app ready
   ```
   - 清理：
   看看现在有几行
   ```
   grep -n "v2" service.py        
   sed -i '' '/^# v2$/d' service.py
   grep -n "v2" service.py || echo "source clean ✓"
   ```
   - 重建（不加--build）：
   ```
   docker compose up -d
   docker compose exec app grep -n "v2" service.py   # 容器里应该还残留旧内容
   ```
   输出：158:# v2，源码已经干净，但容器里仍然有 v2       
   验证：
   `docker compose exec app grep -n "v2" service.py` 宿主源码无输出
   - 再 --build，镜像才跟上
   ```
   docker compose up -d --build app
   docker compose exec app grep -n "v2" service.py || echo "image clean ✓"
   ```
   输出：image clean ✓
