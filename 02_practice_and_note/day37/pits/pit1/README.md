# 坑一：COPY . . 放在依赖之前，每次构建重装依赖

## 自查方法：
`docker build -t test:1 . 2>&1 | grep -c CACHED`    
改一行源码后再 build，如果 CACHED 数量没变多，说明缓存白搭了。正常情况改源码时应该有 4 个以上 CACHED。

## 运行验证脚本
`bash pit1.sh`

| 输出 | 构建 | 判读 |
| --- | --- | --- |
| `1` | bad 首次 | 只有 FROM 命中本地镜像，其余新建 |
| `1` | good 首次 | 同上，正常 |
| `1` + `2.729s` | bad 改码后二次 | ✅ COPY . . 变了 → RUN（装依赖层）被迫重跑 2 秒 |
| `3` + `0.468s` | good 改码后二次 | ✅ 只有 COPY app.py 重跑，RUN 命中缓存 → 0.47 秒 |

```
1
1
1

real	0m2.729s
user	0m0.084s
sys	0m0.064s
3

real	0m0.468s
user	0m0.079s
sys	0m0.059s
```
