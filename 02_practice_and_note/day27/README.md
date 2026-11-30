# 1. troubleshoot.sh 在 Mac 终端运行
- 在 Mac 终端运行 `bash ~/python-learn/day27/troubleshoot.sh`  
  要判断成败 `bash ~/python-learn/day27/troubleshoot.sh > log 2>&1; echo $?`
- 用于检查「网页打不开」，「网页打不开」有五个完全不同的断点，从外往内一层层查，不要跳。跳过任何一层，你都会在错误的地方浪费半小时。   
  ① 机器在不在跑        orb status / orb list / orb logs dev   
  ② 端口通不通          nc -vz localhost 80（没有 nc 就用 curl -v）    
  ③ nginx 在不在跑      systemctl status nginx   
  ④ nginx 有没有报错    tail /var/log/nginx/error.log   
  ⑤ 文件在不在、权限对不对  ls -l /var/www/html 
- 结果排查表
| 现象 | 断点 | 动作 |
| --- | --- | --- |
| 浏览器转圈到超时 | ① 或 ② | 机器没起来（orb list 看状态）；或 nginx 没监听 80 |
| 连接被拒绝（Connection refused） | ③ | nginx 没跑，systemctl status nginx 看原因 |
| 403 Forbidden | ⑤ | 权限里没有 r，或 index.html 不在 |
| 404 Not Found | ⑤ | 路径对不上：root 指的目录里没有这个文件 |
| 502 Bad Gateway | — | nginx 在，但后面的程序挂了（今天没有后端，不会遇到） |
| 还是旧页面 | — | 浏览器缓存；或者 reload 失败用了旧配置 |
| Mac 上通、手机打不开 | ② | OrbStack 设置里「Expose ports to LAN」被关了，或手机没连同一个 Wi-Fi |

# 2. deploy-check.sh 在 Mac 终端运行
- 在 Mac 终端运行 `orb -m dev bash ~/python-learn/day27/deploy-check.sh`
- 检查踩过的坑