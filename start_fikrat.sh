#!/data/data/com.termux/files/usr/bin/bash
cd ~/fikrat_v2 || exit 1

pkill -f "fikrat_v2/server.py" 2>/dev/null
pkill -f "cloudflared tunnel" 2>/dev/null
sleep 1

nohup python3 -u ~/fikrat_v2/server.py > ~/fikrat_v2/data/server.log 2>&1 &
sleep 2

nohup cloudflared tunnel --url http://127.0.0.1:8080 --no-autoupdate > ~/fikrat_v2/data/tunnel.log 2>&1 &

TUNNEL_URL=""
for i in $(seq 1 20); do
    TUNNEL_URL=$(grep -oE 'https://[a-zA-Z0-9-]+\.trycloudflare\.com' ~/fikrat_v2/data/tunnel.log | head -n 1)
    if [ -n "$TUNNEL_URL" ]; then
        break
    fi
    sleep 1
done

echo "$TUNNEL_URL" > ~/fikrat_v2/data/tunnel_url.txt
echo "========================================"
echo "SERVER_PING: $(curl -s http://127.0.0.1:8080/api/ping)"
echo "TUNNEL_4G_URL: $TUNNEL_URL"
echo "DEV_BOOTSTRAP: $(cat ~/fikrat_v2/data/dev_bootstrap.json 2>/dev/null)"
echo "========================================"

# تحديث رابط النفق التلقائي للتطبيق
if [ -f ~/fikrat_v2/data/tunnel_url.txt ]; then
    cp ~/fikrat_v2/data/tunnel_url.txt ~/fikrat_v2/server_url.txt
    cd ~/fikrat_v2 && git add server_url.txt && git commit -m "Update active tunnel URL" >/dev/null 2>&1 && git push origin main >/dev/null 2>&1 &
fi
