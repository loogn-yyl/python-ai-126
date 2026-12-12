## 1. 给 GET /books 加一个可选查询参数 author，只返回该作者的书
   `curl -s "http://localhost:8000/books?author=刘慈欣"` → Invalid HTTP request received.      
   `curl -s -G --data-urlencode "author=刘慈欣" http://localhost:8000/books` → [{"id":1,"title":"三体","author":"刘慈欣","stock":4}]

## 2. 把 stock 的限制改成 0~99，验证 100 会被拒
   ```
   curl -s -o /dev/null -w "%{http_code}\n" -X POST http://localhost:8000/books \
      -H "Content-Type: application/json" \
      -d '{"title":"测试100","author":"某人","stock":100}'
   ```
   - 100 → 422
   ```
   curl -s -X POST http://localhost:8000/books \
      -H "Content-Type: application/json" \
      -d '{"title":"测试99","author":"某人","stock":99}'
   ```
   - 99 → 201，{"id":4,"title":"测试99","author":"某人","stock":99}
   ```
   curl -s -o /dev/null -w "%{http_code}\n" -X POST http://localhost:8000/books \
      -H "Content-Type: application/json" \
      -d '{"title":"测试-1","author":"某人","stock":-1}'
   ```
   - -1 → 422

## 3. 新增一个 PATCH /books/{id}，只改库存，其他字段不动
   1 号书库存 4 → 7，以及不存在的书
   ```
   curl -s http://localhost:8000/books/1

   curl -s -X PATCH http://localhost:8000/books/1 \
      -H "Content-Type: application/json" \
      -d '{"stock":7}'
    
   curl -s http://localhost:8000/books/1

   curl -s -o /dev/null -w "%{http_code}\n" -X PATCH http://localhost:8000/books/999 \
      -H "Content-Type: application/json" \
      -d '{"stock":1}'
   ```
   结果：
   ```
   {"id":1,"title":"三体","author":"刘慈欣","stock":4}
   {"id":1,"title":"三体","author":"刘慈欣","stock":7}
   {"id":1,"title":"三体","author":"刘慈欣","stock":7}
   404
   ```

## 4. 让 DELETE 返回被删掉的那本书，而不是 204
   ```
   curl -s -w "\n%{http_code}\n" -X DELETE http://localhost:8000/books/4
   curl -s -o /dev/null -w "%{http_code}\n" http://localhost:8000/books/4
   ```
   ```
   {"id":4,"title":"测试99","author":"某人","stock":99}
   200
   404
   ```

## 5. 故意让 BookOut 少一个字段，看响应里少了什么
   ```
   class BookOut(BaseModel):
     id: int
     title: str
     # author: str
     # stock: int
   ```
   `curl -s http://localhost:8000/books/1` → {"id":1,"title":"三体"}

## 6. 用 /docs 调一次 POST，把生成的 curl 复制出来
```
curl -X 'POST' \
  'http://127.0.0.1:8000/books' \
  -H 'accept: */*' \
  -H 'Content-Type: application/json' \
  -d '{
  "title": "测试书",
  "author": "某人",
  "stock": 2
}'
```
```
201
{
  "id": 5,
  "title": "测试书",
  "author": "某人",
  "stock": 2
}
```

## 7. 把数据从字典换成列表，看哪些地方要改
   - 见 api_list.py
   - 验证：
   `curl -s http://localhost:8000/books` → [{"id":1,"title":"三体","author":"刘慈欣","stock":4},{"id":2,"title":"活着","author":"余华","stock":5},{"id":3,"title":"算法导论","author":"科尔曼","stock":2}]     
   `curl -s http://localhost:8000/books/hot` → [{"id":2,"title":"活着","author":"余华","stock":5},{"id":1,"title":"三体","author":"刘慈欣","stock":4}]     
   ```
   curl -s -X POST http://localhost:8000/books \
     -H "Content-Type: application/json" \
     -d '{"title":"列表版","author":"某人","stock":1}'
   ``` → {"id":4,"title":"列表版","author":"某人","stock":1}      
   `curl -s -X DELETE http://localhost:8000/books/4` → {"id":4,"title":"列表版","author":"某人","stock":1}

## 8. 让服务「假装」有延迟，观察并发时的表现
   `time (curl -s localhost:8000/slow & curl -s localhost:8000/slow & curl -s localhost:8000/slow & wait)`   
   - def slow:        
   → {"ok":true}{"ok":true}{"ok":true}( curl -s localhost:8000/slow & curl -s localhost:8000/slow & curl -s  & wait)  0.02s user 0.02s system 2% cpu 2.046 total
   - async def slow:     
   → {"ok":true}{"ok":true}{"ok":true}( curl -s localhost:8000/slow & curl -s localhost:8000/slow & curl -s  & wait)  0.01s user 0.02s system 0% cpu 6.041 total
   - 结论：  
   def slow：2.046s —— 三个请求并发，说明普通 def 被 FastAPI 丢进线程池；    
   async def slow：6.041s —— time.sleep 阻塞了事件循环，三个请求只能排队
