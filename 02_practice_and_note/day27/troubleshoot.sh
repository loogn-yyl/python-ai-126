#!/bin/bash
set -u

M=dev

ondev() { orb -m "$M" bash -c "$1" >/dev/null 2>&1; }
onecho() { orb -m "$M" bash -c "$1" 2>/dev/null; }
say() { printf '%s %-12s %-5s %s\n' "$1" "$2" "$3" "$4"; }
stop() { echo "  下一步："; for c in "$@"; do echo "     $c"; done; exit 1; }

# 日志是累积的：一条历史 error 会让「tail 里有没有 error」永远为真。
# 所以只统计「发一次正常请求之后新增的行」。
no_new_error() {
  local b a
  b=$(onecho "sudo wc -l /var/log/nginx/error.log" | awk '{print $1}')
  curl -m 3 -s -o /dev/null -H "Host: mysite.local" http://localhost/
  a=$(onecho "sudo wc -l /var/log/nginx/error.log" | awk '{print $1}')
  [ -n "$b" ] && [ -n "$a" ] || return 1
  [ "$a" -gt "$b" ] || return 0
  ! onecho "sudo tail -n +$((b + 1)) /var/log/nginx/error.log" | grep -qF '[error]'
}

echo "五层排查：$M"
echo

if ondev true; then
  say ① 机器状态 OK "能执行命令"
else
  say ① 机器状态 FAIL "机器没起来"
  stop "orb list" "orb start $M"
fi

if ondev 'systemctl is-active --quiet nginx'; then
  say ② 服务进程 OK "active"
else
  say ② 服务进程 FAIL "nginx 没在跑"
  stop "orb -m $M sudo systemctl status nginx" "orb -m $M sudo journalctl -u nginx -n 20"
fi

if nc -z -w 2 localhost 80 2>/dev/null; then
  say ③ 端口连通 OK "localhost:80 可连"
else
  say ③ 端口连通 FAIL "80 没通"
  stop "orb -m $M ss -lnt | grep ':80'" "没监听 -> orb -m $M sudo nginx -T | grep listen" "有监听 -> OrbStack 端口转发没开"
fi

if no_new_error; then
  say ④ 错误日志 OK "本次请求无新 error"
else
  say ④ 错误日志 FAIL "本次请求产生了 error"
  stop "orb -m $M sudo tail -n 30 /var/log/nginx/error.log"
fi

code=$(curl -m 3 -s -o /dev/null -w '%{http_code}' http://localhost)
if [ "$code" = "200" ] && ondev 'test -f /var/www/html/index.html'; then
  say ⑤ 文件响应 OK "HTTP 200"
else
  say ⑤ 文件响应 FAIL "HTTP $code"
  stop "orb -m $M ls -l /var/www/html" "orb -m $M sudo -u www-data test -r /var/www/html/index.html && echo 可读"
fi

echo
echo "五层全通：问题不在这台机器上"
echo "  往外查：浏览器缓存 / 手机没连同一个 Wi-Fi / Host 头不对"
