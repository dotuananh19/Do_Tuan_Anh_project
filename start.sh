#!/bin/bash
# Script khởi động lại Odoo + Telegram Bot
# Chạy: bash start.sh

set -e
TOKEN="8776081631:AAGP9mjAqUymKHWaC00ytaLHg1r66cZf6O8"
WEBHOOK_PATH="/quan_ly_phong_hop/telegram/webhook"

echo "🚀 Khởi động Odoo 15..."
cd "$(dirname "$0")"
docker rm -f odoo15_app 2>/dev/null || true
docker-compose -f docker-compose.dev.yml up -d
echo "✅ Odoo đang chạy tại http://localhost:8070"

echo ""
echo "🌐 Khởi động Cloudflare Tunnel..."
pkill -f "cloudflared tunnel" 2>/dev/null || true
sleep 2
nohup cloudflared tunnel --url http://localhost:8070 > /tmp/cloudflared.log 2>&1 &

echo "⏳ Chờ tunnel khởi động..."
sleep 8

PUBLIC_URL=$(grep -m1 "trycloudflare.com" /tmp/cloudflared.log | grep -oE 'https://[a-z0-9-]+\.trycloudflare\.com')

if [ -z "$PUBLIC_URL" ]; then
  echo "❌ Không lấy được URL tunnel. Kiểm tra /tmp/cloudflared.log"
  exit 1
fi

echo "🔗 Tunnel URL: $PUBLIC_URL"

echo ""
echo "📲 Đăng ký Telegram Webhook..."
RESULT=$(curl -s "https://api.telegram.org/bot${TOKEN}/setWebhook" \
  -d "url=${PUBLIC_URL}${WEBHOOK_PATH}")

OK=$(echo "$RESULT" | python3 -c "import json,sys; print(json.load(sys.stdin).get('ok',''))" 2>/dev/null)

if [ "$OK" = "True" ]; then
  echo "✅ Webhook đã đăng ký: ${PUBLIC_URL}${WEBHOOK_PATH}"
else
  echo "❌ Đăng ký webhook thất bại: $RESULT"
fi

echo ""
echo "============================================"
echo " Hệ thống đã sẵn sàng!"
echo "  🌐 Odoo:  http://localhost:8070"
echo "  🤖 Bot:   @qlphbot"
echo "  📋 Log:   /tmp/cloudflared.log"
echo "============================================"
