# D041 鉴权、CORS 与写接口

## 1. 密码为什么不能存明文
- PBKDF2-SHA256，260000 轮，随机盐；同一密码两次哈希不同
- 存 `salt$hash`，校验用 hmac.compare_digest

## 2. 注册 / 登录流程
- register：查重 → hash → 入库（响应不含任何密码字段）
- login：按手机号查人 → verify_password → 签发 JWT；失败统一「手机号或密码不对」

## 3. JWT 三段
- header.payload.signature；`sub=reader_id`、`exp=...`
- 服务端只信 `Authorization: Bearer`，绝不信 body 里的 reader_id（练习 8：传 4 仍是 1）

## 4. 并发
- 同步 def 路由 → anyio 线程池（默认 40 个线程），超了排队
- async def 里直接跑同步 Session 会堵事件循环，比同步还糟
- 真异步三件套：aiomysql + async_sessionmaker + await db.execute

## 5. 401 vs 403
- 401：没登录 / token 无效 / 过期
- 403：登录了但无权（如查别人借阅记录）

## 6. CORS
- 预检 OPTIONS；白名单 + allow_credentials 不能配 "*"
- 练习 7：非白名单 Origin 的预检被拒（无 allow-origin 头）

## 7. 八道练习结论
| 题 | 结果 |
| --- | --- |
| 1 初始密码 | 9 条读者 hash 化，13800001111/123456 可登录 |
| 2 注册 | 201，响应无密码字段 |
| 3 重复注册 | 409 |
| 4 payload | {"sub":"1","exp":...} |
| 5 篡改 token | 401 |
| 6 过期 | TOKEN_HOURS=0 → 401 |
| 7 CORS 白名单 | 无 allow-origin |
| 8 越权 | body 的 reader_id 被忽略，落库为 1 |

## 8. 踩坑
- 同一路由重复定义，旧函数先注册
- curl 中文/换行导致 400/405
