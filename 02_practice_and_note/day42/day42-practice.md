## 1. GET /todos/stats：返回 {"total": 8, "done": 3, "todo": 5}。要求用一条 SQL 算出来（sum(case when done then 1 else 0 end) 或 group by done），不要查三次 count。想一下为什么——三次查询之间数据可能变，你会返回 total=8 但 done=4、todo=5。
```
TOKEN=$(curl -s -X POST localhost:8000/auth/login -H "Content-Type: application/json" \
  -d '{"username":"alice","password":"alice12345"}' \
  | python3 -c 'import json,sys; print(json.load(sys.stdin)["access_token"])')

curl -s localhost:8000/todos/stats -H "Authorization: Bearer $TOKEN"

{"total":1,"done":0,"todo":1}
```
- 三次 count 之间别人可能插入数据，会得到 total=8 但 done=4/todo=5；一条 SQL 在同一个快照里算完才自洽。

## 2. 加一个 PUT /todos/{id}：全量替换，TodoPatch 换成 TodoIn。然后回答：同一个请求体，PUT 和 PATCH 的结果差别在哪？为什么 PUT 必须是幂等的、PATCH 不必？
```
TOKEN=$(curl -s -X POST localhost:8000/auth/login -H "Content-Type: application/json" \
  -d '{"username":"alice","password":"alice12345"}' \
  | python3 -c 'import json,sys; print(json.load(sys.stdin)["access_token"])')

curl -s -X PUT localhost:8000/todos/3 -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"title":"全量替换后","priority":3}'

curl -s -X PUT localhost:8000/todos/3 -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"title":"全量替换后","priority":3}'

curl -s -X PATCH localhost:8000/todos/3 -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"title":"只改标题"}'

{"id":3,"title":"全量替换后","done":false,"priority":3,"created_at":"2026-12-17T09:05:30"}
{"id":3,"title":"全量替换后","done":false,"priority":3,"created_at":"2026-12-17T09:05:30"}
{"id":3,"title":"只改标题","done":false,"priority":3,"created_at":"2026-12-17T09:05:30"}
```
- 同一个请求体，PUT 和 PATCH 差别在哪？      
  PUT 是「整体替换」：TodoIn 要求 title、priority 都给，缺了 422；PATCH 用 TodoPatch，只改传了的字段（exclude_unset），没传的保持原值。你上面第三条 PATCH 只给 title，priority 仍是 3，就是证据。

- 为什么 PUT 必须幂等，PATCH 不必？      
  PUT 的语义是「把资源变成我给的这个样子」，重复执行结果不变——网络重试安全。PATCH 是「打一个补丁」，补丁本身可以不是幂等的：比如 {"stock": stock + 1} 这种「增量修改」重复执行就会多加。幂等不是方法名自带的，是你要按语义实现。

## 3. 给列表加 q 关键字搜索：WHERE title LIKE %q%。然后 EXPLAIN 一下这条查询，看 type 是不是 ALL。为什么 idx_user_done_created 对这个查询没用？这一道在复现 D032 那个「索引失效」的经典场景。
```
((.venv) ) loogn@192 todo-api % 
TOKEN=$(curl -s -X POST localhost:8000/auth/login -H "Content-Type: application/json" \
  -d '{"username":"alice","password":"alice12345"}' \
  | python3 -c 'import json,sys; print(json.load(sys.stdin)["access_token"])')

curl -s -G --data-urlencode "q=标题" localhost:8000/todos -H "Authorization: Bearer $TOKEN" 

{"items":[{"id":3,"title":"只改标题","done":false,"priority":3,"created_at":"2026-12-17T09:05:30"}],"total":1,"limit":20,"offset":0}
```
```
docker compose exec -T db \
  mysql -uroot -p"$(grep '^MYSQL_ROOT_PASSWORD=' .env | cut -d= -f2)" \
  --default-character-set=utf8mb4 -e "
EXPLAIN SELECT id, title FROM todo_service.todos 
WHERE user_id = 1 AND title LIKE '%标题%'\G"

*************************** 1. row ***************************
           id: 1
  select_type: SIMPLE
        table: todos
   partitions: NULL
         type: ref
possible_keys: idx_user_done_created
          key: idx_user_done_created
      key_len: 4
          ref: const
         rows: 1
     filtered: 50.00
        Extra: Using where
```

- B+ 树按「前缀」有序，'%标题%' 左边是通配符，没有可定位的前缀，只能全扫；复合索引只能帮到 user_id 这一层。 数据量一大（比如 5000 条），rows 就会变成 5000，type 可能退化成 ALL。要真正加速得上 FULLTEXT 或外部搜索引擎

## 4. 给 stats 加 Redis 缓存：compose 里加一个 cache 服务（redis:7-alpine，宿主端口 6381）。规则和 D035 一样：先提交数据库，再删缓存。写完后自己检查一遍：建待办之后，stats 是不是变了？没变就是缓存没删对。
```
TOKEN=$(curl -s -X POST localhost:8000/auth/login -H "Content-Type: application/json" \
  -d '{"username":"alice","password":"alice12345"}' \                 
  | python3 -c 'import json,sys; print(json.load(sys.stdin)["access_token"])')

curl -s localhost:8000/todos/stats -H "Authorization: Bearer $TOKEN"  
curl -s localhost:8000/todos/stats -H "Authorization: Bearer $TOKEN" 

curl -s -X POST localhost:8000/todos -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"title":"缓存测试","priority":2}'
curl -s localhost:8000/todos/stats -H "Authorization: Bearer $TOKEN"

{"total":1,"done":0,"todo":1}
{"total":1,"done":0,"todo":1}
{"id":4,"title":"缓存测试","done":false,"priority":2,"created_at":"2026-12-17T12:06:18"}
{"total":2,"done":0,"todo":2}
```

## 5. 写三个 pytest：用 TestClient + 一个测试专用库（test_todo_service），覆盖：① 注册 → 登录 → 建待办全流程；② 用户 B 拿 A 的待办 id 去 PATCH / DELETE，全部 404（这个项目没有单条 GET /todos/{id}）；③ 不带 token 访问 /todos 返回 401。第二个测试是这套代码里唯一能防住越权的自动化保险，以后改路由千万别删它。
```
# 一次性准备：建测试库、给 todo 授权、按同一份 schema 建表
docker compose exec -T db sh -c 'mysql -uroot -p"$MYSQL_ROOT_PASSWORD" -e "CREATE DATABASE IF NOT EXISTS test_todo_service DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci; GRANT ALL ON test_todo_service.* TO \"todo\"@\"%\";"'
sed 's/todo_service/test_todo_service/g' sql/01_schema.sql | docker compose exec -T db sh -c 'mysql -uroot -p"$MYSQL_ROOT_PASSWORD"'

# 跑测试：DB_NAME 必须指向测试库，不能写 todo_service
DB_HOST=127.0.0.1 DB_PORT=3308 DB_USER=todo DB_PASSWORD=book1234 DB_NAME=test_todo_service \
JWT_SECRET=$(python -c "import secrets;print(secrets.token_hex(32))") \
python -m pytest -q
...                                                                                                              [100%]
=================================================== warnings summary ===================================================
../../../.venv/lib/python3.12/site-packages/fastapi/testclient.py:1
  /Users/loogn/python-learn/.venv/lib/python3.12/site-packages/fastapi/testclient.py:1: StarletteDeprecationWarning: Using `httpx` with `starlette.testclient` is deprecated; install `httpx2` instead.
    from starlette.testclient import TestClient as TestClient  # noqa

-- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
3 passed, 1 warning in 0.52s
```

## 6. 给 app 加 --workers 2，然后连续请求 10 次 /health，观察 docker compose logs app 里的请求 id 和进程。要回答的问题：如果第 4 道练习你用的是进程内 dict 做缓存，改成 2 个 worker 会怎样？这正是「为什么缓存必须放 Redis 而不是放内存」的实证。
```
docker ps -l

CONTAINER ID   IMAGE          COMMAND                   CREATED         STATUS         PORTS                                         NAMES
775e357716c0   todo-api-app   "uvicorn main:app --…"   3 minutes ago   Up 3 minutes   0.0.0.0:8001->8000/tcp, [::]:8001->8000/tcp   todo-api-app-run-6365ed1d99a8

docker top $(docker ps -lq)

PID                 USER                TIME                COMMAND
55042               root                0:00                {uvicorn} /usr/local/bin/python3.12 /usr/local/bin/uvicorn main:app --host 0.0.0.0 --port 8000 --workers 2
55072               root                0:00                /usr/local/bin/python3.12 -B -c from multiprocessing.resource_tracker import main;main(6)
55073               root                0:01                /usr/local/bin/python3.12 -B -c from multiprocessing.spawn import spawn_main; spawn_main(tracker_fd=7, pipe_handle=9) --multiprocessing-fork
55074               root                0:01                /usr/local/bin/python3.12 -B -c from multiprocessing.spawn import spawn_main; spawn_main(tracker_fd=7, pipe_handle=13) --multiprocessing-fork               
```

## 7. 加 PUT /todos/{id}/done（不带 body，直接把 done 设成 true）。回答：为什么这个接口天然幂等，而 POST /todos 不是？手机网络不好时，把 POST 重试三次会变成三条待办，把 PUT 重试三次还是一条——这就是「幂等」这两个字在真实世界的价值。
```
for i in 1 2 3; do                                            
  curl -s -X PUT localhost:8000/todos/3/done -H "Authorization: Bearer $TOKEN"
  echo
done

{"id":3,"title":"只改标题","done":true,"priority":3,"created_at":"2026-12-17T09:05:30"}
{"id":3,"title":"只改标题","done":true,"priority":3,"created_at":"2026-12-17T09:05:30"}
{"id":3,"title":"只改标题","done":true,"priority":3,"created_at":"2026-12-17T09:05:30"}
```

## 8. 把 limit/offset 换成一个 page 参数，再准备 5000 条假数据，比较 page=1 和 page=200 的响应时间。然后回答：翻到第 200 页慢，是数据库慢还是网络慢？如果要求「第 200 页也要 10ms」，该怎么设计接口？（提示：游标，即上一页最后一条的 id。）
```
docker compose exec -T db mysql -utodo -pbook1234 todo_service <<'SQL'
INSERT INTO todos (user_id, title, done, priority)
SELECT 1, CONCAT('bulk-', ROW_NUMBER() OVER ()), 0, 2
FROM information_schema.columns a, information_schema.columns b
LIMIT 5000;
SELECT COUNT(*) AS total FROM todos WHERE user_id = 1;
SQL

total
5003
```
```
TOKEN=$(curl -s -X POST localhost:8000/auth/login -H "Content-Type: application/json" \ 
  -d '{"username":"alice","password":"alice12345"}' \ 
  | python3 -c 'import json,sys;print(json.load(sys.stdin)["access_token"])')

for p in 1 200; do
  curl -s -o /dev/null -w "page=$p  %{time_total}s\n" \
    "localhost:8000/todos?page=$p&limit=20" \
    -H "Authorization: Bearer $TOKEN"
done

page=1  0.005334s
page=200  0.004752s
```
```
docker compose exec -T db mysql -utodo -pbook1234 todo_service -e "
EXPLAIN ANALYZE
SELECT * FROM todos WHERE user_id=1 ORDER BY created_at DESC, id DESC LIMIT 20 OFFSET 0;

EXPLAIN ANALYZE
SELECT * FROM todos WHERE user_id=1 ORDER BY created_at DESC, id DESC LIMIT 20 OFFSET 3980;"
mysql: [Warning] Using a password on the command line interface can be insecure.
EXPLAIN

-> Limit: 20 row(s)  (cost=515 rows=20) (actual time=8.83..8.84 rows=20 loops=1)
    -> Sort: todos.created_at DESC, todos.id DESC, limit input to 20 row(s) per chunk  (cost=515 rows=5004) (actual time=8.8..8.8 rows=20 loops=1)
        -> Index lookup on todos using idx_user_done_created (user_id=1)  (cost=515 rows=5004) (actual time=0.161..7.41 rows=10003 loops=1)
EXPLAIN
-> Limit/Offset: 20/3980 row(s)  (cost=515 rows=20) (actual time=7.58..7.58 rows=20 loops=1)
    -> Sort: todos.created_at DESC, todos.id DESC, limit input to 4000 row(s) per chunk  (cost=515 rows=5004) (actual time=7.04..7.17 rows=4000 loops=1)
        -> Index lookup on todos using idx_user_done_created (user_id=1)  (cost=515 rows=5004) (actual time=0.0907..5.65 rows=10003 loops=1)
```