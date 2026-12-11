# 坑四：改了代码，镜像没变
最常见的原因不是缓存，是忘了重新 build，或者 build 了但 run 的是旧标签：
```
docker build -t library-service:0.4 .
docker run --rm library-service:0.3 show   # ← 用的 0.3
```
习惯是：每次 build 都换标签，run 的时候写清楚版本。一直用 latest 最容易搞混。

# 运行验证脚本
`bash pit4.sh`

| 步骤 | 输出 | 判定 |
| --- | --- | --- |
| A run :1（app.py=v1）| v1 | 正常 |
| B 改文件不 build，run :1 | v1 | 坑四本体：镜像不会自己重建 |
| C build :2 后 | v2 再 v1 | 新 tag 指向新快照，老 tag 永久停在旧快照 |
| D 清单 | d037/pit4-app 两行，ID 分别是 2a1d9f5779bf / 12f50570f448 | 同一仓库两个不可变快照

```
[+] Building 0.3s (8/8) FINISHED                                                                        docker:orbstack
...
pit4-app:1                                                                      0.0s

===== A. 跑 v1，预期 v1 =====
v1

===== B. 改了代码但没 build，还跑就标签，预期仍 v1 → 坑四 =====
v1

===== C. build 新标签 v2 =====
[+] Building 0.3s (8/8) FINISHED                                                                        docker:orbstack
...
pit4-app:2                                                                      0.0s
v2
v1

===== D. 镜像清单 =====
REPOSITORY      TAG       IMAGE ID       SIZE
d037/pit4-app   2         2a1d9f5779bf   201MB
d037/pit4-app   1         12f50570f448   201MB
```
