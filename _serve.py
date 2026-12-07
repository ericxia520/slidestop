# -*- coding: utf-8 -*-
"""把游戏打包成可直接访问的 web 目录并在局域网起一个服务，手机同 WiFi 即可打开。"""
import http.server, json, os, shutil, socket, socketserver, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(ROOT, "play")
WEB = os.path.join(ROOT, "web")
PORT = 8080

os.makedirs(WEB, exist_ok=True)
shutil.copy2(os.path.join(SRC, "index.html"), os.path.join(WEB, "index.html"))
for f in ("icon-180.png", "icon-512.png"):
    p = os.path.join(SRC, f)
    if os.path.exists(p):
        shutil.copy2(p, os.path.join(WEB, f))

manifest = {
    "name": "滑到停", "short_name": "滑到停",
    "description": "手绘风格冰面滑行解谜：一路滑到停，点亮所有火盆才能开门。",
    "start_url": "./index.html", "display": "standalone", "orientation": "portrait",
    "background_color": "#f6f0e3", "theme_color": "#f6f0e3",
    "icons": [
        {"src": "icon-180.png", "sizes": "180x180", "type": "image/png"},
        {"src": "icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any maskable"},
    ],
}
with open(os.path.join(WEB, "manifest.json"), "w", encoding="utf-8") as f:
    json.dump(manifest, f, ensure_ascii=False, indent=2)

def lan_ips():
    ips = []
    try:
        for info in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET):
            ip = info[4][0]
            if not ip.startswith("127.") and ip not in ips:
                ips.append(ip)
    except Exception:
        pass
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        if ip not in ips:
            ips.insert(0, ip)
    except Exception:
        pass
    return ips

os.chdir(WEB)
handler = http.server.SimpleHTTPRequestHandler

print()
print("  滑到停 · 手机试玩服务已启动")
print("  手机和电脑连同一个 WiFi，然后在手机浏览器打开：")
for ip in lan_ips():
    print("      http://%s:%d/" % (ip, PORT))
print("  打开后浏览器菜单里选“添加到主屏幕”，就是一个满屏的小游戏。")
print("  按 Ctrl+C 结束。")
print()

class Server(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True

with Server(("0.0.0.0", PORT), handler) as httpd:
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n  已停止。")