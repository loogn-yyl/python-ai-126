# 坑三：.dockerignore 写漏，把密码打进镜像
```
# .env 里是 DB_PASS=book1234
COPY . .
```
镜像里就有这个文件了。任何人拿到镜像都能 docker save 出来解开看。

```
docker run --rm library-service:0.4 cat .env
```
这条命令能打出内容，就说明漏了。自查：构建完跑一遍，能打出密码就是错的。

# 运行验证脚本
`bash pit3.sh`

| 步骤 | 结果 | 判定 |
| --- | --- | --- |
| A cat /app/.env（v1） | DB_PASS=book1234 | 密码进了镜像，坑三复现 |
| B ls -a /app（v2，加了 .dockerignore） | .dockerignore Dockerfile app.py pit3.sh——没有 .env | .dockerignore 生效 |
| C cat /app/.env（v2） | No such file or directory，exit 1 | 干净了 |

```
[+] Building 0.2s (8/8) FINISHED                                                                        docker:orbstack
...
pit3-leak:v1                                                                    0.0s

===== A. v1 镜像里能直接打出 .env，泄露证据 =====
DB_PASS=book1234

===== B. 补 .dockerignore 后重建 v2 =====
[+] Building 0.2s (8/8) FINISHED                                                                        docker:orbstack
...
pit3-leak:v2                                                                    0.0s
.
..
.dockerignore
Dockerfile
app.py
pit3.sh

===== C. v2 再 cat .env，预期失败 =====
cat: /app/.env: No such file or directory
cat exit=1
```
