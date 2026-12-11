# 坑二：容器里监听 127.0.0.1，外面连不上
`CMD ["uvicorn", "api:app", "--host", "127.0.0.1", "--port", "8000"]`   
- 容器里 127.0.0.1 只指容器自己的 loopback，宿主映射过来的流量进不去，表现是 curl 一直 Connection refused。

- 容器里一律 --host 0.0.0.0，意思是「监听所有网卡」。这不是安全问题——真正的边界是端口映射（不加 -p 外面就进不来）。

# 运行验证脚本
`bash pit2.sh`

| 检查 | 结果 | 说明 |
| --- | --- | --- |
| A：宿主 → 18080（绑 127.0.0.1） | (56) Connection reset，http_code=000 | 连不上（Mac 上代理层 reset，等价 Linux 的 refused） |
| B：宿主 → 18081（绑 0.0.0.0） | 200 | 映射和容器网络完全正常 |
| C：容器内 → 自己的 127.0.0.1:8000 | inside status: 200 | 服务活着，问题只在监听地址 |

A 失败、B 成功、C 成功 → 唯一解释就是「进程只监听回环」。坑二结论成立

```
9cc0bd8a8899ef2a8cfbfda109dc18250bb46111d85ab48ca8951925c6cc2ec6
cc40c85fb8d8a6ba132eccbf1f98d4414202e9068c36645b31106b718b7ee85c
NAMES        PORTS
pit2-all     0.0.0.0:18081->8000/tcp, [::]:18081->8000/tcp
pit2-local   0.0.0.0:18080->8000/tcp, [::]:18080->8000/tcp

===== A. 宿主 curl 18080 复现坑二，预期失败 =====
curl: (56) Recv failure: Connection reset by peer
http_code=000
curl exit=56

===== B. 宿主 curl 18081 预期 200 =====
http_code=200

===== C. 容器内部访问自己的 127.0.0.1:8000，预期 200， 服务没挂 =====
inside status: 200
```
