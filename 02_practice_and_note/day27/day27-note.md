# D027 部署笔记

## 一、我的路线
- 选了：A（OrbStack 容器 → Linux 虚拟机 dev）
- 访问地址：http://localhost（本地域名 dev.orb.local）
- 第一段的三个限制：没有 systemd / 没有 sshd / 进程一退容器就停
- 踩到的第一个问题：heredoc 被终端粘成一行。`mkdir -p ~/site` 和 `cat > ~/site/index.html <<'XEOF'` 挤在同一行后，`>` 先把文件截成 0 字节，`cat` 变成一个多余的目录名，整段 HTML 成了 `mkdir` 的标准输入被丢掉。更坑的是 nginx 照样返回 200——**空文件也是文件，HTTP 200 不代表有内容**，`wc -c` 才算数。

## 二、nginx 五个关键位置
- 配置：/etc/nginx/sites-available/ + sites-enabled/ 软链接
- 网站根：/var/www/html
- 访问日志：/var/log/nginx/access.log
- 错误日志：/var/log/nginx/error.log
- 属主：www-data:www-data，权限 755

## 三、排错顺序（背下来）
- orb list → systemctl status nginx → nc -vz localhost 80 → tail error.log → ls -l /var/www/html
- 先在机器里 curl -I http://127.0.0.1，能拿到 200 就说明问题在外面
- 注意「服务」在「端口」前面：端口不通最常见的原因就是服务没起来
- 或者执行脚本 `bash trouble.sh`

## 四、错误码对照
- 403 → 权限没 r / index 的候选名一个都不在
- 404 → root 路径对不上
- 超时 → 机器没起来 / 服务没监听
- Connection refused → nginx 没跑

## 五、容器和虚拟机到底差在哪
1. PID 1 不一样。容器里 PID 1 就是 nginx 本身，没有 systemd，`systemctl` 这个命令根本不存在；虚拟机里有 systemd，`systemctl status nginx` 能用。
2. 生命周期不一样。容器没有 sshd，进程一退容器就停；虚拟机是常驻的，`orb stop dev` / `orb start dev` 才控制它的开停。
3. 文件是「一份」还是「两份」。容器要把 Mac 的目录挂进去（`-v`），改了立刻生效；虚拟机是两份文件，改完必须 `rsync` 再 `cp` 过去。

## 六、今天犯的错
1. 以为 `server_name _;` 是通配符。它是永不匹配的占位串，兜底靠的是 `listen 80 default_server`。判断「哪个站点被选中」只能看 `X-Site` 头，不看页面能不能打开。
2. 以为 `nginx -t` 通过就是站点被加载了。它只读 `sites-enabled/*`，文件躺在 `sites-available/` 没建软链接时，语法错一个字都不报。要看 `nginx -T`。
3. 只写 `listen 80;` 就以为端口全开了。IPv4 和 IPv6 是两条独立的 socket（`ss` 里是两个不同的 fd），IPv6 那条根本没建，请求全落到 default，实测 IPv4 207 / IPv6 219。
4. 用 `tail error.log | grep error` 当自检判据。15:27 那条旧 error 让它稳定报 FAIL，跟本次部署毫无关系。改成「记 `wc -l` 基线 → 发一次请求 → 只看新增行」。
5. 用 `ssh "$HOST" "bash ~/x.sh"` 跑自检。双引号里的 `~` 不展开，送到远端按远端 HOME 解析成 `/home/loogn/...`，文件其实在 Mac 的 `/Users/loogn/...`。
6. `[[ $fail -eq 0]]` 少一个空格。报 `syntax error` 的行号指着 `if`，错其实在 `0]]` 上，`[[ ]]` 里每个词之间都要空格。

## 七、还没弄明白的
1. OrbStack 把 Mac 的 `/Users/loogn` 挂进机器，挂的还是 `/Users/loogn` 这个路径；机器自己的家目录是 `/home/loogn`。这两个目录的边界到底怎么划的，为什么 `orb -m dev bash ~/x.sh` 里的 `~` 会在 Mac 端展开？
2. `ssh.socket` 常驻时，`ss` 里显示持 fd 的是 `systemd`（pid=1）；真有连接进来后 fd 怎么移交给刚拉起来的 sshd？`systemctl status ssh` 在空闲时显示 `inactive (dead)`，这个状态和「服务坏了」怎么一眼分开？
