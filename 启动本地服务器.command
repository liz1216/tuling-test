#!/bin/bash
cd "$(dirname "$0")"

echo "=============================="
echo "  逆向图灵认证协议"
echo "  HTTPS 服务器启动中..."
echo "=============================="
echo ""

# Kill any process already using port 8443
lsof -ti:8443 | xargs kill -9 2>/dev/null; sleep 0.3

# Start HTTPS server (auto-generates certs if needed)
python3 server.py &
SERVER_PID=$!

# Wait for server to start, then open browser
sleep 1
echo "  Opening browser..."
echo ""
open "https://localhost:8443/index.html"

echo "  访问地址："
echo "  https://localhost:8443/index.html"
echo ""
echo "  首次访问时浏览器会提示证书不安全"
echo "  点击「高级」→「继续前往」即可"
echo "  此后摄像头/麦克风权限将被记住"
echo ""
echo "  关闭此窗口即可停止服务器"
echo "=============================="

# Wait for server process
wait $SERVER_PID
