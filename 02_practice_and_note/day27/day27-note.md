# D027 部署笔记

## 一、我的路线
选了：A（OrbStack 容器 → Linux 虚拟机 dev）
访问地址：http://localhost（本地域名 dev.orb.local）
第一段的三个限制：没有 systemd / 没有 sshd / 进程一退容器就停
踩到的第一个问题：

## 二、nginx 五个关键位置
- 配置：/etc/nginx/sites-available/ + sites-enabled/ 软链接
- 网站根：/var/www/html
- 访问日志：/var/log/nginx/access.log
- 错误日志：/var/log/nginx/error.log
- 属主：www-data:www-data，权限 755

## 三、排错顺序（背下来）
orb list → nc -vz localhost 80 → systemctl status nginx
→ tail error.log → ls -l /var/www/html
先在机器里 curl -I http://127.0.0.1，能拿到 200 就说明问题在外面

## 四、错误码对照
403 → 权限没 r / 首页文件不在
404 → root 路径对不上
超时 → 机器没起来 / 服务没监听
Connection refused → nginx 没跑

## 五、容器和虚拟机到底差在哪
1.
2.

## 六、今天犯的错
1.

## 七、还没弄明白的
1.