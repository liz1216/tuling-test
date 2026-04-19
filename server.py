#!/usr/bin/env python3
"""图灵测试 — Local HTTPS Server
HTTPS lets Chrome remember camera/mic permissions so it won't keep prompting.
"""
import os, ssl
from http.server import HTTPServer, SimpleHTTPRequestHandler

PORT = 8443
DIR = os.path.dirname(os.path.abspath(__file__))

class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=DIR, **kwargs)

def ensure_certs():
    cert = os.path.join(DIR, 'cert.pem')
    key  = os.path.join(DIR, 'key.pem')
    if not os.path.exists(cert) or not os.path.exists(key):
        print("[*] Generating self-signed certificate...")
        os.system(
            f'openssl req -x509 -newkey rsa:2048 -keyout "{key}" -out "{cert}" '
            f'-days 365 -nodes -subj "/CN=localhost" 2>/dev/null'
        )
        print("[*] Certificate generated.")
    return cert, key

if __name__ == '__main__':
    cert, key = ensure_certs()
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    ctx.load_cert_chain(cert, key)

    server = HTTPServer(('0.0.0.0', PORT), Handler)
    server.socket = ctx.wrap_socket(server.socket, server_side=True)

    print("=" * 40)
    print("  逆向图灵认证 — Local HTTPS Server")
    print(f"  https://localhost:{PORT}/index.html")
    print()
    print("  摄像头/麦克风权限将被浏览器记住")
    print("  关闭此窗口即可停止服务器")
    print("=" * 40)

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n[*] Server stopped.")
