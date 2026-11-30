#!/bin/bash
set -u

M=dev

ondev() { orb -m "$M" bash -c "$1" >/dev/null 2>&1; }
onecho() { orb -m "$M" bash -c "$1" 2>/dev/null; }
say() { printf '%s %-12s %-5s %s\n' "$1" "$2" "$3" "$4"; }
stop() { echo "  下一步："; for c in "$@"; do echo "     $c"; done; exit 1; }

echo "五层排查：$M"
echo

if ondev true; then 
  say no.1 机器状态 OK "能执行命令"
else 
  say no.1 机器状态 FAIL "机器没起来"
  stop "orb list" "orb start $M"
fi

if ondev 'systemctl is-active --quiet nginx'; then
  say no.2 服务进程 OK "active"
else
  say no.2 服务进程 FAIL "nginx 没在跑"
  stop "orb -m $M sudo systemctl status nginx" "orb -m $M sudo journalctl -u nginx -n 20"
fi

if nc -z -w 2 localhost 80 2>/dev/null; then
  say no.3 端口连通 OK "localhost:80 可连"
else
  say no.3 端口连通 FAIL "80 没通"
  stop "orb -m $M ss -lnt | grep ':80'" "没监听 -> orb -m $M sudo nginx -T | grep listen" "有监听 -> Orbstack 端口转发没开"
fi

n=$(onecho "sudo tail -n 30 /var/log/nginx/error.log" | grep -cF '[error]')
if [ "$n" -eq 0 ]; then
  say no.4 错误日志 OK "近 30 行无 error"
else
  say no.4 错误日志 FAIL "有 $n 行 error"
  stop "orb -m $M sudo tail -n 30 /var/log/nginx/error.log"
fi

code=$(curl -m 3 -s -o /dev/null -w '%{http_code}' http://localhost)
if [ "$code" = "200" ] && ondev 'test -f /var/www/html/index.html'; then
  say no.5 文件响应 OK "HTTP 200"
else
  say no.5 文件响应 FAIL "HTTP $code"
  stop "orb -m $M ls -l /var/www/html" "orb -m $M sudo -u www-data test -r /var/www/html/index.html && echo 可读"
fi

echo
echo "五层全通：问题不在这台机器上"
echo "  往外查：浏览器缓存 / 手机没连同一个 Wi-Fi / Host 头不对"