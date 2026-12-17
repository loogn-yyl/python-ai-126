## 1. 镜像、容器、仓库，三个词的关系是什么？
   - 镜像像「类」， 是只读的模板，一个镜像可以起 100 个容器
   - 容器像「对象」，是镜像的一个运行实例，带可写层
   - 仓库像「GitHub」，是存镜像的地方

## 2. docker run 之后容器立刻退出（Exited (0)），为什么？
   主进程结束容器就结束

## 3. -p 3308:3306，哪边是宿主端口？
   左边是宿主端口，右边是容器端口

## 4. Dockerfile 里的 EXPOSE 8000 有什么用？
   - 只是文档，不负责映射端口
   - 代表当 `docker run -P` 时，docker 会按 EXPOSE 声明自动映射到随机宿主端口

## 5. 容器里访问 127.0.0.1:3306，连的是谁？想连宿主的 MySQL 写什么？
   - 127.0.0.1 是回环地址，在容器里指容器自己
   - 连宿主用 `host.docker.internal`

## 6. CMD 的 exec 形式和 shell 形式，docker stop 时有区别吗？
   有区别
   - exec 形式 —— `CMD ["uvicorn", "main:app"]`：uvicorn 直接是 PID 1，收到 SIGTERM 会优雅退出，docker stop 一两秒完成
   - shell 形式 —— `CMD uvicorn main:app`：实际是 `/bin/sh -c "uvicorn main:app"`，PID 1 是 sh，不转发信号，uvicorn 收不到 SIGTERM，10 秒后被 SIGKILL 硬杀

## 7. 为什么 COPY requirements.txt 要单独一行、放在 COPY app/ 之前？
   为了吃到分层缓存，每条 RUN / COPY 一层，从而保证改源码时 COPY app/ 那层失效，而依赖层依然原样复用
## 8. .dockerignore 漏了 .venv/ 会怎样？
   镜像大小激增，且跑起来报错

## 9. 数据卷 volume 和 bind mount 的区别？docker compose down -v 干了什么？
   - volume：由 docker 管理，适合放数据
   - bind mount：挂载本地目录，适合放配置文件和要改的文件
   - `docker compose down -v`：删容器、网络、卷，不可恢复；不加 -v 时不删卷

## 10. 既然有 depends_on，为什么还要 healthcheck？
   因为 depends_on 只保证容器启动了，不保证服务能用了

## 11. compose 里 app 连 db，host 和 port 分别写什么？为什么不是 3308？
   host 写服务名，port 写容器内部端口 3306；3308 是宿主端口，容器之间通信不经过宿主

## 12. APIRouter(prefix="/todos") 的根路径该写 "" 还是 "/"？
   写 `""`

## 13. 中间件为什么必须写 async def，而路由函数写 def 反而没事？
   因为中间件在事件循环里被直接 await，FastAPI 无法 await 一个普通函数，会报错；路由函数会被自动丢进线程池

## 14. 洋葱模型：后注册的中间件在里层还是外层？
   在外层

## 15. 一个请求里两处 Depends(get_db)，get_db 执行几次？
   一次，FastAPI 在同一请求内对同一依赖函数做缓存，第二次直接复用

## 16. PBKDF2 为什么要 26 万轮？为什么存「盐$哈希」而不是只存哈希？
   - 26 万轮：防库内暴力破解
   - 加盐：防彩虹表和批量撞库

## 17. JWT 三段里哪段是「加密」的？sub 为什么必须是字符串？
   三段都没有加密；    
   sub 被定义为 StringOrURI

## 18. 「用户不存在」和「密码错误」，为什么必须返回同一句话？
   为了防止用户枚举

## 19. 为什么 user_id 从 token 取，而不是从请求体取？
   因为请求体是客户端说了算，而 token 是提前签发的

## 20. allow_origins=["*"] 配 allow_credentials=True 会怎样？
   浏览器拒绝把响应交给前端 / 预检直接失败