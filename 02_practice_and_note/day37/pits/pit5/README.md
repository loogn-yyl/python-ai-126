# 坑五：docker stop 要等 10 秒，因为信号没传到
这就是 CMD 写 shell 形式的后果。验证方法：  
`time docker stop apitest`   
应该看到：   
```
apitest

real	0m10.213s
```
整 10 秒 = 超时后被 kill -9。改成 exec 形式后：    
```
apitest

real	0m0.412s
```
零点几秒就停了，说明 uvicorn 正常收到了 SIGTERM 并退出。

# 运行验证脚本
`bash pit5.sh`

| 步骤 | 结果 | 说明 |
| --- | --- | --- |
| A CMD 配置 | [python app.py] vs [/bin/sh -c python app.py] | 两种形式的本质区别 |
| A2 /proc/1/comm | python vs sh | 信号到底发给谁，一眼看穿 |
| B exec stop | 0.114s，日志 running + got SIGTERM | 进程接住信号，干净退出 |
| C shell stop | 10.174s，日志只有 running | 信号没传到 python，宽限期满被 SIGKILL |
| D 退出码 | Exited (0) vs Exited (137) | 137 = 128 + 9（SIGKILL）；143 = 128 + 15（SIGTERM），所以 137 恰好证明是"超时被杀" |

```
[+] Building 0.3s (8/8) FINISHED                                                                        docker:orbstack
 => [internal] load build definition from exec.Dockerfile                                                          0.0s
 => => transferring dockerfile: 116B                                                                               0.0s
 => [internal] load metadata for docker.io/library/python:3.12-slim                                                0.0s
 => [internal] load .dockerignore                                                                                  0.0s
 => => transferring context: 2B                                                                                    0.0s
 => [1/3] FROM docker.io/library/python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba  0.0s
 => => resolve docker.io/library/python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba  0.0s
 => [internal] load build context                                                                                  0.0s
 => => transferring context: 239B                                                                                  0.0s
 => CACHED [2/3] WORKDIR /app                                                                                      0.0s
 => [3/3] COPY app.py .                                                                                            0.0s
 => exporting to image                                                                                             0.1s
 => => exporting layers                                                                                            0.0s
 => => exporting manifest sha256:7cf632136ba7c20865a48c71950a21f0afb95fcb77190fa24ba956883ddc1106                  0.0s
 => => exporting config sha256:a3b6d96ca8252c68e807e71926f29631337c2fbf97b8f59f5acddd4be28a7bf0                    0.0s
 => => exporting attestation manifest sha256:e477ac8ee2d882dba2e5b95472e683f8666af4ed8208e01d35f31f24208f7f94      0.0s
 => => exporting manifest list sha256:cb2236bb61fa4e4e8c0cd4200a24ec7651daf2ccf44b0abc75c658be26d90f97             0.0s
 => => naming to docker.io/d037/pit5-exec:latest                                                                   0.0s
 => => unpacking to docker.io/d037/pit5-exec:latest                                                                0.0s
[+] Building 0.2s (8/8) FINISHED                                                                        docker:orbstack
...
pit5-shell:latest                                                               0.0s

 1 warning found (use docker --debug to expand):
 - JSONArgsRecommended: JSON arguments recommended for CMD to prevent unintended behavior related to OS signals (line 4)

===== A. 两种 CMD 的配置 =====
exec : Cmd=[python app.py]
shell: Cmd=[/bin/sh -c python app.py]
1de671fe14549fd0ab0299bfb2da3cd96059fc2a4d4137bb17bafa691ecbbb50
8ffedc911904ea0e23c72509a968fb8f09c3d1cc206e7818e0d1f099bc3c3fb8

===== A2. 容器里 PID 1 到底是谁 =====
python
sh

===== B. exec 形式 stop，预期秒级，退出码 0，日志有 got SIGTERM =====
pit5-exec

real	0m0.114s
user	0m0.014s
sys	0m0.008s
running
got SIGTERM, exit gracefully

===== C. shell 形式 stop，预期约 10 秒，退出码 137，日志无 got SIGTERM =====
pit5-shell

real	0m10.174s
user	0m0.014s
sys	0m0.009s
running

===== D. 退出码对照 =====
NAMES        STATUS
pit5-shell   Exited (137) Less than a second ago
pit5-exec    Exited (0) 10 seconds ago
```
