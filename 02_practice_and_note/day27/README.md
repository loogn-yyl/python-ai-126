# day27 · 服务器入门与部署

三个脚本，分工不同，别混着用。

| 脚本 | 在哪跑 | 作用 | 行数 |
| --- | --- | --- | --- |
| `troubleshoot.sh` | Mac 终端 | 五层排查，**遇错即停**并打印下一步该敲的命令 | 64 |
| `deploy-check.sh` | 机器内部 | 11 项交付前体检，**跑完再汇总** | 50 |
| `deploy.sh` | Mac 终端 | 一条命令做完「同步 → 上线 → 自检」 | 17 |

前两个思路刚好相反，不能互相替代：**排错脚本要停在第一个坏掉的地方，体检脚本要把所有问题一次列完。**

## 1. troubleshoot.sh —— 网页打不开时先跑这个

在 Mac 终端运行：
```
bash ~/python-learn/02_practice_and_note/day27/troubleshoot.sh
```

要判断成败，别接管道（接 `| tee` 拿到的是 `tee` 的退出码，永远 0）：
```
bash ~/python-learn/02_practice_and_note/day27/troubleshoot.sh > log 2>&1; echo $?
```

「网页打不开」有五个完全不同的断点，从外往内一层层查，**不要跳**。跳过任何一层，都会在错误的地方浪费半小时。

| 层 | 查什么 | 手工命令 |
| --- | --- | --- |
| ① | 机器在不在跑 | `orb list` |
| ② | nginx 在不在跑 | `systemctl status nginx` |
| ③ | 端口通不通 | `nc -vz localhost 80`（没有 `nc` 就用 `curl -v`） |
| ④ | 有没有**新**报错 | `sudo tail -n 30 /var/log/nginx/error.log` |
| ⑤ | 文件在不在、权限对不对 | `ls -l /var/www/html` |

**② 和 ③ 的顺序跟直觉相反。**&#8203; 端口不通最常见的原因就是服务没起来，先查端口只会得到一条没信息量的「80 没通」，还得回头再查一遍。**顺序按因果排，不按直觉排。**&#8203;

### 现象对照表

| 现象 | 断点 | 动作 |
| --- | --- | --- |
| 浏览器转圈到超时 | ① 或 ② | 机器没起来（`orb list` 看状态）；或 nginx 没监听 80 |
| 连接被拒绝（Connection refused） | ② | nginx 没跑，`systemctl status nginx` 看原因 |
| 403 Forbidden | ⑤ | 权限里没有 `r`；或者 `index` 的候选名一个都不在 |
| 404 Not Found | ⑤ | `root` 指的目录里没有这个文件，路径对不上 |
| 502 Bad Gateway | — | nginx 在，后面的程序挂了（今天没有后端，不会遇到） |
| 还是旧页面 | — | 浏览器缓存；或者 reload 失败还在用旧配置 |
| Mac 上通、手机打不开 | ③ | OrbStack 设置里「Expose ports to LAN」被关了，或手机没连同一个 Wi-Fi |

## 2. deploy-check.sh——交作业前跑这个

**在机器里跑**，不在 Mac：
```
orb -m dev bash ~/python-learn/02_practice_and_note/day27/deploy-check.sh
```

11 项：服务在跑 / 语法正确 / 80 在听 IPv4 / 80 在听 IPv6 / 根目录存在 / 首页存在 / 首页可被 `www-data` 读 / 第二站点页面存在 / 本级 IPv4 返回 200 / IPv4 与 IPv6 命中同一个页面 / 本次请求未产生新 error。  
`deploy.sh` 会自动带上这一步，平时不用单独跑。

## 3. deploy.sh——一条命令上线
```
~/python-learn/02_practice_and_note/day27/deploy.sh dev@orb
```

三件事：

1. `rsync -avz --delete` 把 `~/site/` 同步到机器的 `~/site/`
2. `ssh` 远程执行「搬到 `/var/www/html` → 改属主 → `nginx -t` → reload」
3. `ssh "$HOST" "bash -s" < "$SCRIPT"` 把 `deploy-check.sh` 送进机器跑

**第三行不能写成 `ssh "$HOST" "bash ~/xxx.sh"`。** 双引号里的 `~` 不展开，会原样送到远端再按**远端的 HOME** 解析——Mac 是 `/Users/loogn`，机器里是 `/home/loogn`，两个不同的目录，结果就是 `No such file or directory`。`bash -s` 从标准输入读脚本，远端有没有这个文件都无所谓，换成云服务器也照样通。

`$SCRIPT` 不写死路径，取的是脚本自己所在的目录：
```
HERE="$(cd "$(dirname "$0")" && pwd)"
SCRIPT="$HERE/deploy-check.sh"
```

所以整个 `day27/` 目录搬家、改名都不用动它。**写死绝对路径也能跑，但下次挪目录就又炸一次。**&#8203;

## 4. 一条共同的判据

**日志项算的是「本次」，不是「历史」。**&#8203; 一条一个多小时前的旧 error 会让「`tail` 里有没有 error」永远为真，检查就永远红。所以两个脚本的日志项都改成：

    记 wc -l 基线 → 发一次正常请求 → 只看基线之后新增的行

同一个道理：判断配置有没有生效要看**生效值**（`nginx -T`、`sshd -T`、`ssh -G`），而不是看文件里怎么写。