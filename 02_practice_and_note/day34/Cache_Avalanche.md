# ③ 雪崩：一大批 key 同时失效，或者 Redis 整个挂了
## 错误做法：项目启动时批量预热，全部设 24 小时
```
for book_id in all_books:
    r.set(f"book:{book_id}", json.dumps(...), ex=86400)
```
## 24 小时后，这几十万个 key 在同一秒集体过期