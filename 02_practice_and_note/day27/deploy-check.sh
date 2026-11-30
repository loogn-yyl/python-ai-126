#!/bin/bash
set -uo pipefail    # 不加 -e：要跑完所有检查再汇总

fail=0

check() {
  local name="$1"; shift
  if "$@" >/dev/null 2>&1; then
    printf '  OK    %s\n' "$name"
  else
    printf '  FAIL  %s\n' "$name"; fail=1
  fi
}

no_new_error() {
  local b a
  b=$(onecho "sudo wc -l /var/log/nginx/error.log" | awk '{print $1}')
  curl -4 -fsS -o /dev/null -H "Host: mysite.local" http://localhost/ 2>/dev/null || true /
  a=$(onecho "sudo wc -l /var/log/nginx/error.log" | awk '{print $1}')
  [ -n "$b" ] && [ -n "$a" ] || return 0
  [ "$a" -gt "$b" ] || return 0
  ! onecho "sudo tail -n +$((b + 1)) /var/log/nginx/error.log" | grep -q '$$error$$'
}

# 同一个 Host、两个协议栈各测一次
v4=$(curl -4 -s -o /dev/null -w '%{size_download}' -H "Host: mysite.local" http://localhost)
v6=$(curl -6 -s -o /dev/null -w '%{size_download}' -H "Host: mysite.local" http://localhost)

echo "检查目标：本机 nginx"
check "nginx 服务在跑"                    systemctl is-active --quiet nginx
check "配置语法正确"                      sudo nginx -t
check "80 在监听 IPv4"                    bash -c "ss -lnt | grep -q ':80 '"
check "80 在监听 IPv6"                    bash -c "ss -lnt | grep -q '\[::\]:80'"
check "站点根目录存在"                    test -d /var/www/html
check "首页文件存在"                      test -f /var/www/html/index.html
check "首页可被 www-data 读"              sudo -u www-data test -r /var/www/html/index.html
check "第二站点页面存在"                  test -f /var/www/mysite/index.html
check "本级 HTTP 200（IPv4）"             bash -c "curl -4 -fsS -o /dev/null http://127.0.0.1"
check "IPv4/IPv6 命中同一个（$v4 / $v6）" test -n "$v4" -a "$v4" = "$v6"
check "错误日志近 10 行无 error"          bash -c "! sudo tail -n 10 /var/log/nginx/error.log | grep -qi '\[error\]'"
check "本次请求未产生新 error"            no_new_error

if [[ $fail -eq 0 ]]; then
  echo "全部通过"
else
  echo "有检查未通过，按第7节的顺序往下查"
  exit
fi
