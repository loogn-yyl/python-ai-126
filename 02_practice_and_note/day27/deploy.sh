#!/bin/bash
set -euo pipefail
HOST="${1:-dev@orb}"
SITE="${2:-$HOME/site}"
HERE="$(cd "$(dirname "$0")" && pwd)"
SCRIPT="$HERE/deploy-check.sh"

echo "== 同步文件 =="
rsync -avz --delete "$SITE/" "$HOST":~/site/

echo "== 上线 =="
ssh "$HOST" "sudo cp -r ~/site/. /var/www/html/ && \
             sudo chown -R www-data:www-data /var/www/html && \
             sudo nginx -t && sudo systemctl reload nginx"

echo "== 自检 =="
ssh "$HOST" "bash -s" < "$SCRIPT"
