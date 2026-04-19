#!/bin/bash
cd "$(dirname "$0")"

echo "=============================="
echo "  逆向图灵认证协议 · 讯飞版"
echo "  HTTPS 服务器启动中..."
echo "=============================="
echo ""

# Kill any process already using port 8443
lsof -ti:8443 | xargs kill -9 2>/dev/null; sleep 0.3

# Start HTTPS server
python3 server.py &
SERVER_PID=$!

# Wait for server to start, then open browser
sleep 1
echo "  Opening browser (讯飞 ASR)..."
echo ""
open "https://localhost:8443/index_xunfei.html"

echo "  访问地址："
echo "  https://localhost:8443/index_xunfei.html"
echo ""
echo "  首次访问时浏览器会提示证书不安全"
echo "  点击「高级」→「继续前往」即可"
echo ""
echo "  ⚠  使用前请在 index_xunfei.html 顶部填入："
echo "     XF_APPID  = 你的讯飞 APPID"
echo "     XF_APIKEY = 你的讯飞 APIKey"
echo "  （讯飞开放平台 > 实时语音转写）"
echo ""
echo "  关闭此窗口即可停止服务器"
echo "=============================="

wait $SERVER_PID
